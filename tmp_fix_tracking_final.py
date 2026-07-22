# -*- coding: utf-8 -*-
"""
Fix Coupang Wing tracking numbers via:
  배송지시 tab -> checkbox -> edit icon -> input -> 선택 송장수정
Match by recipient name + address (for duplicate names).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import openpyxl
from playwright.sync_api import Page, sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
LOG = Path(__file__).parent / "tmp_fix_tracking_final.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
STATUSES = ("배송지시", "배송중")


def norm_addr(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def addr_score(a: str, b: str) -> float:
    a, b = norm_addr(a), norm_addr(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.9
    aw, bw = set(a.split()), set(b.split())
    if not aw or not bw:
        return 0.0
    return len(aw & bw) / max(len(aw), len(bw))


def load_excel_entries() -> list[dict]:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    entries = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME_COL])
        addr_raw = str(row[ADDR_COL] or "")
        tr = row[TRACK_COL]
        tracking = str(int(tr)) if tr else ""
        if not name or not tracking:
            continue
        entries.append({
            "name": name,
            "addr_raw": addr_raw,
            "addr_norm": norm_addr(addr_raw),
            "tracking": tracking,
        })
    wb.close()
    # dedupe: keep last tracking per name+addr (reprint overwrites)
    dedup: dict[str, dict] = {}
    for e in entries:
        dedup[f"{e['name']}|{e['addr_norm']}"] = e
    return list(dedup.values())


def dismiss_modals(page: Page) -> None:
    page.evaluate(
        "() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }"
    )
    time.sleep(0.2)


def click_btn(page: Page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def setup_filter(page: Page, status: str) -> None:
    dismiss_modals(page)
    if "delivery/management" not in page.url:
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
    click_btn(page, "초기화")
    time.sleep(0.8)
    dismiss_modals(page)
    click_btn(page, "지난 30일")
    time.sleep(0.3)
    page.evaluate(
        "(s) => { const r = document.querySelector('#radio-status-' + s); if(r) r.click(); }",
        status,
    )
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(4)
    dismiss_modals(page)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass


def parse_dom_rows(page: Page) -> list[dict]:
    return page.evaluate(
        """() => [...document.querySelectorAll('table tbody tr')].map(tr=>{
          const tds=[...tr.querySelectorAll('td')];
          if(tds.length<12) return null;
          const oid=(tds[1]?.innerText||'').trim();
          if(!/\\d{10,}/.test(oid)) return null;
          const span=tds[4]?.querySelector('.inline-field-value');
          const tracking=span?span.innerText.replace(/\\D/g,''):(tds[4]?.innerText||'').replace(/\\D/g,'');
          return {
            orderId: oid,
            recipient: (tds[7]?.innerText||'').split('\\n')[0].trim(),
            address: (tds[8]?.innerText||'').trim(),
            tracking,
            status: (tds[9]?.innerText||'').trim(),
          };
        }).filter(Boolean)"""
    )


def fetch_all_via_api(page: Page, status: str) -> list[dict]:
    setup_filter(page, status)
    captured: list[dict] = []

    def on_response(resp):
        if "/delivery/management/dashboard/search" not in resp.url:
            return
        try:
            data = resp.json()
            for item in data.get("content", data.get("data", [])) or []:
                if isinstance(item, dict):
                    captured.append(item)
            # sometimes nested
            if isinstance(data, dict) and "result" in data:
                for item in data["result"] or []:
                    if isinstance(item, dict):
                        captured.append(item)
        except Exception:
            pass

    page.on("response", on_response)

    seen_orders: set[str] = set()
    all_orders: list[dict] = []

    def ingest():
        nonlocal captured
        for item in captured:
            oid = str(item.get("orderId", ""))
            if not oid or oid in seen_orders:
                continue
            seen_orders.add(oid)
            inv = re.sub(r"\D", "", str(item.get("invoiceNumber", "") or ""))
            all_orders.append({
                "orderId": oid,
                "recipient": item.get("memberName") or item.get("receiverName") or "",
                "address": item.get("receiverAddress") or item.get("address") or "",
                "tracking": inv,
                "status": status,
                "shipmentBoxId": str(item.get("shipmentBoxId", "")),
            })
        captured = []

    ingest()

    no_growth = 0
    for _ in range(50):
        prev = len(all_orders)
        dismiss_modals(page)
        page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled); if(b){b.scrollIntoView();b.click();} }"
        )
        time.sleep(2.5)
        ingest()
        if len(all_orders) == prev:
            no_growth += 1
            if no_growth >= 2:
                break
        else:
            no_growth = 0

    page.remove_listener("response", on_response)

    if len(all_orders) < 5:
        # fallback DOM
        dom = parse_dom_rows(page)
        for d in dom:
            if d["orderId"] not in seen_orders:
                d["status"] = status
                all_orders.append(d)
    return all_orders


def find_excel_match(wing: dict, excel_entries: list[dict]) -> dict | None:
    wname = norm_name(wing["recipient"])
    candidates = [e for e in excel_entries if e["name"] == wname]
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    best, best_score = None, 0.0
    for e in candidates:
        sc = addr_score(wing["address"], e["addr_raw"])
        if sc > best_score:
            best_score, best = sc, e
    return best if best_score >= 0.35 else None


def fix_one(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)
    page.evaluate(
        """(oid) => {
        const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        if(row) row.scrollIntoView({block:'center'});
    }""",
        order_id,
    )
    time.sleep(0.3)

    if not page.evaluate(
        """(oid) => !! [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return {"orderId": order_id, "error": "row not on page"}

    page.evaluate(
        "() => { [...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();}); }"
    )
    time.sleep(0.2)

    page.evaluate(
        """(oid) => {
        const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        const cb=row.querySelector('input[type=checkbox]');
        if(!cb.checked) cb.click();
    }""",
        order_id,
    )
    time.sleep(0.3)

    page.evaluate(
        """(oid) => {
        const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        const icon=[...row.querySelectorAll('td')][4]?.querySelector('i.wing-web-component');
        if(icon) icon.click();
    }""",
        order_id,
    )
    time.sleep(0.8)

    row = page.locator("table tbody tr").filter(has_text=order_id).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    if inp.count() == 0:
        return {"orderId": order_id, "error": "no tracking input"}

    inp.click()
    inp.fill("")
    inp.fill(new_tracking)
    inp.press("Tab")
    time.sleep(0.5)

    if not click_btn(page, "선택 송장수정"):
        return {"orderId": order_id, "error": "선택 송장수정 unavailable"}

    time.sleep(3)
    dismiss_modals(page)

    current = page.evaluate(
        """(oid) => {
        const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        const span=row?.querySelector('.inline-field-value');
        return span?span.innerText.replace(/\\D/g,''):null;
    }""",
        order_id,
    )
    return {"orderId": order_id, "expected": new_tracking, "currentAfter": current, "ok": current == new_tracking}


def ensure_row_visible(page: Page, order_id: str, status: str) -> bool:
    if page.evaluate(
        """(oid) => !! [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return True
    setup_filter(page, status)
    for _ in range(30):
        if page.evaluate(
            """(oid) => !! [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
            order_id,
        ):
            return True
        dismiss_modals(page)
        if not page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled); if(b){b.click();return true;} return false; }"
        ):
            break
        time.sleep(2)
    return False


def main() -> int:
    excel_entries = load_excel_entries()
    print(f"Excel entries: {len(excel_entries)}")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
        dismiss_modals(page)

        all_wing: list[dict] = []
        for status in STATUSES:
            rows = fetch_all_via_api(page, status)
            print(f"{status}: {len(rows)} orders (API+DOM)")
            all_wing.extend(rows)

        mismatches = []
        matched = 0
        not_in_excel = 0
        for w in all_wing:
            ex = find_excel_match(w, excel_entries)
            if not ex:
                not_in_excel += 1
                continue
            matched += 1
            cur = w.get("tracking") or ""
            if cur != ex["tracking"]:
                mismatches.append({**w, "expected": ex["tracking"], "excel_addr": ex["addr_raw"]})

        print(f"Matched excel: {matched}, mismatches: {len(mismatches)}, not in excel: {not_in_excel}")
        for m in mismatches:
            print(f"  {m['recipient']} | {m['orderId']} | '{m.get('tracking','')}' -> {m['expected']}")

        results = []
        for i, m in enumerate(mismatches, 1):
            print(f"\n[{i}/{len(mismatches)}] {m['recipient']} ({m['orderId']})")
            setup_filter(page, m["status"])
            if not ensure_row_visible(page, m["orderId"], m["status"]):
                results.append({"orderId": m["orderId"], "error": "not found on page"})
                print("  -> not found")
                continue
            res = fix_one(page, m["orderId"], m["expected"])
            results.append(res)
            print(f"  -> {res}")

        log = {"mismatches": mismatches, "results": results}
        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        fixed = sum(1 for r in results if r.get("ok"))
        print(f"\nDone. Fixed {fixed}/{len(mismatches)}. Log: {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
