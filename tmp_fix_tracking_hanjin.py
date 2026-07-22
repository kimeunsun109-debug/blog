# -*- coding: utf-8 -*-
"""
Fix Coupang Wing tracking via inline edit.
Lookup correct tracking: Excel (name+address, reprint) -> Hanjin (name+phone fallback).
"""
from __future__ import annotations

import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import openpyxl
from playwright.sync_api import Page, sync_playwright

CDP = "http://127.0.0.1:9233"
WING_URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
HANJIN_URL = "https://focus.hanjin.com/track/customertrack"
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
LOG = Path(__file__).parent / "tmp_fix_tracking_hanjin_log.json"
HANJIN_CACHE = Path(__file__).parent / "tmp_hanjin_cache.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
STATUSES = ("배송지시", "배송중")
DRY_RUN = "--dry-run" in sys.argv
SCAN_ONLY = "--scan-only" in sys.argv


def norm_phone(s: str) -> str:
    return re.sub(r"\D", "", str(s or ""))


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
    dedup: dict[str, dict] = {}
    for e in entries:
        dedup[f"{e['name']}|{e['addr_norm']}"] = e
    return list(dedup.values())


def load_hanjin_cache() -> dict[str, list[dict]]:
    if HANJIN_CACHE.exists():
        return json.loads(HANJIN_CACHE.read_text(encoding="utf-8"))
    return {}


def save_hanjin_cache(cache: dict[str, list[dict]]) -> None:
    HANJIN_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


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


def parse_hanjin_rows(page: Page) -> list[dict]:
    rows = page.evaluate(
        """() => [...document.querySelectorAll('.el-table__body tr, tbody tr')]
            .map(r => [...r.querySelectorAll('td, .cell')].map(c => (c.innerText||'').trim()))
            .filter(cells => cells.some(c => /^\\d{10,}$/.test(c.replace(/\\D/g,''))))"""
    )
    results = []
    seen: set[str] = set()
    for cells in rows:
        # dedupe fixed-column duplicates: take every other cell when mirrored
        if len(cells) >= 20 and cells[0] == cells[1]:
            cells = [cells[i] for i in range(0, len(cells), 2)]
        tracking = ""
        phone = ""
        recipient = ""
        ship_date = ""
        for c in cells:
            digits = re.sub(r"\D", "", c)
            if len(digits) == 12 and digits.startswith("4628"):
                tracking = digits
            elif len(digits) in (10, 11) and digits.startswith("050"):
                phone = digits
        # column layout: [seq, tracking, custNo, shipDate, doneDate, status, sender, senderPhone, recipient, recipientPhone, qty, pay]
        if len(cells) >= 10:
            tracking = tracking or re.sub(r"\D", "", cells[1])
            ship_date = cells[3] if len(cells) > 3 else ""
            recipient = cells[8] if len(cells) > 8 else ""
            phone = phone or norm_phone(cells[9] if len(cells) > 9 else "")
        if not tracking or tracking in seen:
            continue
        seen.add(tracking)
        results.append({"tracking": tracking, "recipient": recipient, "phone": phone, "ship_date": ship_date})
    return results


def hanjin_search(page: Page, name: str, cache: dict[str, list[dict]]) -> list[dict]:
    key = norm_name(name)
    if key in cache:
        return cache[key]

    if "hanjin.com" not in page.url:
        page.goto(HANJIN_URL, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)

    today = date.today().isoformat()
    page.evaluate("() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화'); if(b)b.click(); }")
    time.sleep(0.8)

    page.evaluate(
        """(name) => {
        let target = null;
        for (const el of document.querySelectorAll('*')) {
            if ((el.innerText||'').trim() !== '받는 분') continue;
            let p = el.parentElement;
            for (let i=0; i<6 && p; i++) {
                const inp = p.querySelector('.el-input__inner');
                if (inp && inp.type === 'text') { target = inp; break; }
                p = p.parentElement;
            }
            if (target) break;
        }
        if (!target) return false;
        target.value = name;
        target.dispatchEvent(new Event('input', {bubbles:true}));
        target.dispatchEvent(new Event('change', {bubbles:true}));
        return true;
    }""",
        key,
    )
    page.evaluate(
        """(today) => {
        const start = [...document.querySelectorAll('.el-range-input')].find(i=>i.placeholder==='시작일');
        const end = [...document.querySelectorAll('.el-range-input')].find(i=>i.placeholder==='종료일');
        if (start) { start.value = today; start.dispatchEvent(new Event('input',{bubbles:true})); }
        if (end) { end.value = today; end.dispatchEvent(new Event('input',{bubbles:true})); }
    }""",
        today,
    )
    time.sleep(0.3)
    page.evaluate(
        "() => { const btns=[...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='검색'); (btns[btns.length-1]||btns[0])?.click(); }"
    )
    time.sleep(3)
    results = parse_hanjin_rows(page)
    cache[key] = results
    save_hanjin_cache(cache)
    return results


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


def find_hanjin_match(wing: dict, hanjin_results: list[dict]) -> dict | None:
    if not hanjin_results:
        return None
    wphone = norm_phone(wing.get("phone", ""))
    if wphone:
        for r in hanjin_results:
            if r["phone"] and r["phone"] == wphone:
                return r
    if len(hanjin_results) == 1:
        return hanjin_results[0]
    # prefer newest/highest tracking when ambiguous (reprint tends to be later number)
    return max(hanjin_results, key=lambda r: r["tracking"])


def resolve_tracking(wing: dict, excel_entries: list[dict], hanjin_page: Page, cache: dict) -> tuple[str | None, str]:
    ex = find_excel_match(wing, excel_entries)
    if ex:
        return ex["tracking"], "excel"
    hj = find_hanjin_match(wing, hanjin_search(hanjin_page, wing["recipient"], cache))
    if hj:
        return hj["tracking"], "hanjin"
    return None, "none"


def setup_wing_filter(page: Page, status: str) -> None:
    dismiss_modals(page)
    if "delivery/management" not in page.url:
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
    click_btn(page, "초기화")
    time.sleep(0.8)
    dismiss_modals(page)
    click_btn(page, "지난 30일")
    time.sleep(0.3)
    page.evaluate("(s)=>{const r=document.querySelector('#radio-status-'+s);if(r)r.click();}", status)
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(4)
    dismiss_modals(page)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass


def parse_wing_item(item: dict, status: str) -> dict | None:
    oid = str(item.get("orderId", ""))
    if not oid:
        return None
    addr = f"{item.get('addr1','')} {item.get('addr2','')}".strip()
    phone = item.get("receiverMobile") or (item.get("safeNumberDto") or {}).get("safeNumber", "")
    inv = re.sub(r"\D", "", str(item.get("invoiceNumber", "") or ""))
    return {
        "orderId": oid,
        "recipient": item.get("receiverName") or item.get("memberName") or "",
        "address": addr,
        "phone": phone,
        "tracking": inv,
        "status": status,
        "shipmentBoxId": str(item.get("shipmentBoxId", "")),
    }


def fetch_wing_orders(page: Page, status: str) -> list[dict]:
    captured: list = []

    def on_response(resp):
        if "/delivery/management/dashboard/search" not in resp.url:
            return
        try:
            data = resp.json()
            if isinstance(data, list):
                captured.extend(data)
            elif isinstance(data, dict):
                for key in ("content", "data", "result", "body"):
                    val = data.get(key)
                    if isinstance(val, list):
                        captured.extend(val)
        except Exception:
            pass

    page.on("response", on_response)
    setup_wing_filter(page, status)
    seen: set[str] = set()
    orders: list[dict] = []

    def ingest() -> int:
        nonlocal captured
        added = 0
        for item in captured:
            if not isinstance(item, dict):
                continue
            parsed = parse_wing_item(item, status)
            if parsed and parsed["orderId"] not in seen:
                seen.add(parsed["orderId"])
                orders.append(parsed)
                added += 1
        captured.clear()
        return added

    ingest()
    no_growth = 0
    for _ in range(80):
        prev = len(orders)
        dismiss_modals(page)
        clicked = page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled); if(b){b.scrollIntoView();b.click();return true;} return false; }"
        )
        if not clicked:
            break
        time.sleep(2.5)
        ingest()
        if len(orders) == prev:
            no_growth += 1
            if no_growth >= 3:
                break
        else:
            no_growth = 0

    page.remove_listener("response", on_response)
    return orders


def get_wing_page(ctx) -> Page:
    for pg in ctx.pages:
        if "delivery/management" in pg.url:
            return pg
    for pg in ctx.pages:
        if "wing.coupang.com" in pg.url:
            return pg
    pg = ctx.new_page()
    pg.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(4)
    return pg


def get_hanjin_page(ctx) -> Page:
    for pg in ctx.pages:
        if "hanjin.com" in pg.url:
            return pg
    pg = ctx.new_page()
    pg.goto(HANJIN_URL, wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
    return pg


def ensure_row_visible(wing_page: Page, order_id: str, status: str) -> bool:
    if wing_page.evaluate(
        """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return True
    setup_wing_filter(wing_page, status)
    for _ in range(40):
        if wing_page.evaluate(
            """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
            order_id,
        ):
            return True
        dismiss_modals(wing_page)
        if not wing_page.evaluate(
            "()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled);if(b){b.click();return true;}return false;}"
        ):
            break
        time.sleep(2)
    return False


def fix_one(wing_page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(wing_page)
    wing_page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));if(row)row.scrollIntoView({block:'center'});}""",
        order_id,
    )
    time.sleep(0.3)

    if not wing_page.evaluate(
        """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return {"orderId": order_id, "error": "row not on page"}

    wing_page.evaluate(
        "()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}"
    )
    time.sleep(0.2)
    wing_page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const cb=row.querySelector('input[type=checkbox]');if(!cb.checked)cb.click();}""",
        order_id,
    )
    time.sleep(0.3)
    wing_page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const icon=[...row.querySelectorAll('td')][4]?.querySelector('i.wing-web-component');if(icon)icon.click();}""",
        order_id,
    )
    time.sleep(0.8)

    row = wing_page.locator("table tbody tr").filter(has_text=order_id).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    if inp.count() == 0:
        return {"orderId": order_id, "error": "no tracking input"}

    inp.click()
    inp.fill(new_tracking)
    inp.press("Tab")
    time.sleep(0.5)

    if DRY_RUN:
        return {"orderId": order_id, "dry_run": True, "expected": new_tracking}

    if not click_btn(wing_page, "선택 송장수정"):
        return {"orderId": order_id, "error": "선택 송장수정 unavailable"}

    time.sleep(3)
    dismiss_modals(wing_page)
    current = wing_page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const span=row?.querySelector('.inline-field-value');return span?span.innerText.replace(/\\D/g,''):null;}""",
        order_id,
    )
    return {"orderId": order_id, "expected": new_tracking, "currentAfter": current, "ok": current == new_tracking}


def main() -> int:
    excel_entries = load_excel_entries()
    hanjin_cache = load_hanjin_cache()
    print(f"Excel: {len(excel_entries)} entries, Hanjin cache: {len(hanjin_cache)} names")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        wing_page = get_wing_page(ctx)
        hanjin_page = get_hanjin_page(ctx)
        dismiss_modals(wing_page)

        all_wing: list[dict] = []
        for status in STATUSES:
            rows = fetch_wing_orders(wing_page, status)
            print(f"{status}: {len(rows)} orders")
            all_wing.extend(rows)

        mismatches = []
        ok_count = 0
        no_source = 0
        for w in all_wing:
            expected, source = resolve_tracking(w, excel_entries, hanjin_page, hanjin_cache)
            if not expected:
                no_source += 1
                continue
            if w.get("tracking") != expected:
                mismatches.append({**w, "expected": expected, "source": source})
            else:
                ok_count += 1

        print(f"OK: {ok_count}, mismatches: {len(mismatches)}, no source: {no_source}")
        for m in mismatches:
            print(f"  [{m['source']}] {m['recipient']} | {m['orderId']} | {m.get('tracking','')} -> {m['expected']}")

        log = {"ok": ok_count, "mismatches": mismatches, "results": []}

        if SCAN_ONLY:
            LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Scan saved: {LOG}")
            return 0

        for i, m in enumerate(mismatches, 1):
            print(f"\n[{i}/{len(mismatches)}] {m['recipient']} ({m['orderId']})")
            setup_wing_filter(wing_page, m["status"])
            if not ensure_row_visible(wing_page, m["orderId"], m["status"]):
                res = {"orderId": m["orderId"], "error": "not found on page"}
                print("  -> not found")
            else:
                res = fix_one(wing_page, m["orderId"], m["expected"])
                print(f"  -> {res}")
            log["results"].append(res)
            time.sleep(1)

        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        fixed = sum(1 for r in log["results"] if r.get("ok"))
        print(f"\nDone. Fixed {fixed}/{len(mismatches)}. Log: {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
