# -*- coding: utf-8 -*-
"""Fix tracking mismatches discovered from intercept JSON + Excel reprint file."""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import openpyxl
from playwright.sync_api import Page, sync_playwright

CDP = "http://127.0.0.1:9233"
WING_URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
INTERCEPT = Path(__file__).parent / "tmp_intercepted_data.json"
LOG = Path(__file__).parent / "tmp_fix_from_intercept_log.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
DRY_RUN = "--dry-run" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0


def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def norm_addr(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def addr_score(a: str, b: str) -> float:
    a, b = norm_addr(a), norm_addr(b)
    if not a or not b:
        return 0.0
    if a == b or a in b or b in a:
        return 0.9
    aw, bw = set(a.split()), set(b.split())
    return len(aw & bw) / max(len(aw), len(bw)) if aw and bw else 0.0


def load_excel() -> list[dict]:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME_COL])
        addr = str(row[ADDR_COL] or "")
        tr = row[TRACK_COL]
        tracking = str(int(tr)) if tr else ""
        if name and tracking:
            rows.append({"name": name, "addr": addr, "tracking": tracking})
    wb.close()
    return rows


def build_mismatches() -> list[dict]:
    excel = load_excel()
    data = json.loads(INTERCEPT.read_text(encoding="utf-8"))
    orders = []
    for block in data.get("api_data", []):
        for item in block.get("body", []):
            code = item.get("deliveryStatusCode")
            if code not in ("DEPARTURE", "DELIVERING", "DEPARTURED"):
                continue
            name = norm_name(item.get("receiverName", ""))
            addr = f"{item.get('addr1', '')} {item.get('addr2', '')}".strip()
            cur = re.sub(r"\D", "", str(item.get("invoiceNumber") or ""))
            cands = [e for e in excel if e["name"] == name]
            if not cands:
                continue
            ex = cands[0] if len(cands) == 1 else max(cands, key=lambda e: addr_score(addr, e["addr"]))
            if cur != ex["tracking"]:
                status = "배송중" if code == "DELIVERING" else "배송지시"
                orders.append({
                    "orderId": str(item["orderId"]),
                    "recipient": name,
                    "address": addr,
                    "tracking": cur,
                    "expected": ex["tracking"],
                    "status": status,
                })
    # dedupe by orderId
    seen: set[str] = set()
    out = []
    for o in orders:
        if o["orderId"] in seen:
            continue
        seen.add(o["orderId"])
        out.append(o)
    return out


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


def ensure_row(page: Page, order_id: str, status: str) -> bool:
    if page.evaluate(
        """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return True
    setup_filter(page, status)
    for _ in range(50):
        if page.evaluate(
            """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
            order_id,
        ):
            return True
        dismiss_modals(page)
        if not page.evaluate(
            "()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled);if(b){b.click();return true;}return false;}"
        ):
            break
        time.sleep(2)
    return False


def fix_one(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)
    page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));if(row)row.scrollIntoView({block:'center'});}""",
        order_id,
    )
    time.sleep(0.3)
    page.evaluate(
        "()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}"
    )
    time.sleep(0.2)
    page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const cb=row?.querySelector('input[type=checkbox]');if(cb&&!cb.checked)cb.click();}""",
        order_id,
    )
    time.sleep(0.3)
    page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const icon=[...row.querySelectorAll('td')][4]?.querySelector('i.wing-web-component');if(icon)icon.click();}""",
        order_id,
    )
    time.sleep(0.8)
    row = page.locator("table tbody tr").filter(has_text=order_id).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    if inp.count() == 0:
        return {"orderId": order_id, "error": "no input"}
    inp.click()
    inp.fill(new_tracking)
    inp.press("Tab")
    time.sleep(0.5)
    if DRY_RUN:
        return {"orderId": order_id, "dry_run": True, "expected": new_tracking}
    if not click_btn(page, "선택 송장수정"):
        return {"orderId": order_id, "error": "button unavailable"}
    time.sleep(3)
    dismiss_modals(page)
    current = page.evaluate(
        """(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));return row?.querySelector('.inline-field-value')?.innerText.replace(/\\D/g,'')||null;}""",
        order_id,
    )
    return {"orderId": order_id, "expected": new_tracking, "currentAfter": current, "ok": current == new_tracking}


def main() -> int:
    mismatches = build_mismatches()
    print(f"Mismatches to fix: {len(mismatches)}")
    if LIMIT:
        mismatches = mismatches[:LIMIT]
        print(f"Limited to {LIMIT}")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url),
            browser.contexts[0].pages[0],
        )
        results = []
        for i, m in enumerate(mismatches, 1):
            print(f"[{i}/{len(mismatches)}] {m['recipient']} {m['orderId']} {m['tracking']} -> {m['expected']}")
            setup_filter(page, m["status"])
            if not ensure_row(page, m["orderId"], m["status"]):
                res = {"orderId": m["orderId"], "error": "not found"}
            else:
                res = fix_one(page, m["orderId"], m["expected"])
            print(" ", res)
            results.append({**m, **res})
            time.sleep(0.8)

        log = {"mismatches": mismatches, "results": results}
        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        ok = sum(1 for r in results if r.get("ok"))
        print(f"\nFixed {ok}/{len(mismatches)}. Log: {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
