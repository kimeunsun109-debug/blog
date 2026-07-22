# -*- coding: utf-8 -*-
"""Fix tracking page-by-page: scan loaded rows, fix mismatches, load more."""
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
LOG = Path(__file__).parent / "tmp_fix_batch_log.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
STATUSES = ("배송지시", "배송중")
DRY_RUN = "--dry-run" in sys.argv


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


def load_excel_map() -> dict[str, str]:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    by_key: dict[str, list[str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME_COL])
        addr = norm_addr(str(row[ADDR_COL] or ""))
        tr = row[TRACK_COL]
        tracking = str(int(tr)) if tr else ""
        if name and tracking:
            by_key.setdefault(f"{name}|{addr}", []).append(tracking)
    wb.close()
    return {k: v[-1] for k, v in by_key.items()}


def lookup_expected(name: str, addr: str, excel_map: dict[str, str]) -> str | None:
    n, a = norm_name(name), norm_addr(addr)
    key = f"{n}|{a}"
    if key in excel_map:
        return excel_map[key]
    best_key, best = None, 0.0
    for k, tr in excel_map.items():
        kn, ka = k.split("|", 1)
        if kn != n:
            continue
        sc = addr_score(a, ka)
        if sc > best:
            best, best_key = sc, k
    return excel_map.get(best_key) if best >= 0.35 else None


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
          return {orderId: oid, recipient: (tds[7]?.innerText||'').split('\\n')[0].trim(), address: (tds[8]?.innerText||'').trim(), tracking};
        }).filter(Boolean)"""
    )


def fix_one(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)
    if not page.evaluate(
        """(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))""",
        order_id,
    ):
        return {"orderId": order_id, "error": "row gone"}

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


def process_status(page: Page, status: str, excel_map: dict[str, str]) -> list[dict]:
    setup_filter(page, status)
    results = []
    fixed_ids: set[str] = set()
    no_growth = 0

    for page_num in range(100):
        rows = parse_dom_rows(page)
        page_fixes = 0
        for r in rows:
            if r["orderId"] in fixed_ids:
                continue
            expected = lookup_expected(r["recipient"], r["address"], excel_map)
            if not expected or r["tracking"] == expected:
                continue
            print(f"  FIX {r['recipient']} | {r['orderId']} | {r['tracking']} -> {expected}")
            res = fix_one(page, r["orderId"], expected)
            print(f"    -> {res}")
            results.append({**r, "expected": expected, **res})
            fixed_ids.add(r["orderId"])
            if res.get("ok"):
                page_fixes += 1
            time.sleep(0.5)

        dismiss_modals(page)
        clicked = page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled); if(b){b.scrollIntoView();b.click();return true;} return false; }"
        )
        if not clicked:
            print(f"  [{status}] page {page_num+1}: no more pages ({len(fixed_ids)} fixes total)")
            break
        time.sleep(3)
        if page_fixes == 0:
            no_growth += 1
            if no_growth >= 5:
                print(f"  [{status}] stopping after 5 pages with no fixes")
                break
        else:
            no_growth = 0

    return results


def main() -> int:
    excel_map = load_excel_map()
    print(f"Excel map: {len(excel_map)} entries")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url),
            browser.contexts[0].pages[0],
        )
        all_results = []
        for status in STATUSES:
            print(f"\n=== {status} ===")
            all_results.extend(process_status(page, status, excel_map))

        LOG.write_text(json.dumps(all_results, ensure_ascii=False, indent=2), encoding="utf-8")
        ok = sum(1 for r in all_results if r.get("ok"))
        print(f"\nDone: {ok}/{len(all_results)} fixed. Log: {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
