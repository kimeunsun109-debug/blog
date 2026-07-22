# -*- coding: utf-8 -*-
"""Scan 배송지시 rows vs Excel (name+address) and fix mismatches via inline edit."""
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
LOG = Path(__file__).parent / "tmp_fix_tracking_log.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
DRY_RUN = "--dry-run" in sys.argv


def norm_addr(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    return re.sub(r"\s+", " ", s).strip()[:50]


def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def load_excel_map() -> dict[str, str]:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    by_key: dict[str, list[str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME_COL])
        addr = norm_addr(row[ADDR_COL])
        tr = row[TRACK_COL]
        tracking = str(int(tr)) if tr else ""
        if not name or not tracking:
            continue
        key = f"{name}|{addr}"
        by_key.setdefault(key, []).append(tracking)
    wb.close()
    return {k: v[-1] for k, v in by_key.items()}


def match_expected(name: str, addr: str, excel_map: dict[str, str]) -> str | None:
    n, a = norm_name(name), norm_addr(addr)
    key = f"{n}|{a}"
    if key in excel_map:
        return excel_map[key]
    # fuzzy: same name, address overlap
    for k, tr in excel_map.items():
        kn, ka = k.split("|", 1)
        if kn != n:
            continue
        if a in ka or ka in a or (len(a) > 10 and len(ka) > 10 and a[:15] == ka[:15]):
            return tr
    return None


def click_btn(page: Page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def parse_rows(page: Page) -> list[dict]:
    return page.evaluate(
        """() => {
        return [...document.querySelectorAll('table tbody tr')].map(tr => {
          const tds = [...tr.querySelectorAll('td')];
          if (tds.length < 12) return null;
          const t = i => (tds[i] ? tds[i].innerText.trim() : '');
          const orderId = t(1).replace(/\\D/g,'');
          if (!orderId || orderId.length < 10) return null;
          const trackingSpan = tds[4]?.querySelector('.inline-field-value');
          const tracking = trackingSpan ? trackingSpan.innerText.replace(/\\D/g,'') : t(4).replace(/\\D/g,'');
          return {
            orderId: t(1).trim(),
            recipient: t(7).split('\\n')[0].trim(),
            address: t(8),
            tracking,
            status: t(9),
          };
        }).filter(Boolean);
    }"""
    )


def load_all_rows(page: Page) -> list[dict]:
    dismiss_modals(page)
    click_btn(page, "초기화")
    time.sleep(1)
    dismiss_modals(page)
    click_btn(page, "지난 30일")
    time.sleep(0.3)
    page.evaluate("() => { const r = document.querySelector('#radio-status-배송지시'); if(r) r.click(); }")
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(4)
    dismiss_modals(page)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass

    seen: set[str] = set()
    all_rows: list[dict] = []
    no_growth = 0
    for _ in range(40):
        for r in parse_rows(page):
            if r["orderId"] not in seen:
                seen.add(r["orderId"])
                all_rows.append(r)
        prev_len = len(all_rows)
        dismiss_modals(page)
        clicked = page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'&&!b.disabled); if(b){b.scrollIntoView();b.click();return true;} return false; }"
        )
        if not clicked:
            break
        time.sleep(3)
        if len(all_rows) == prev_len:
            no_growth += 1
            if no_growth >= 2:
                break
        else:
            no_growth = 0
    return all_rows


def dismiss_modals(page: Page) -> None:
    page.evaluate(
        "() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }"
    )
    time.sleep(0.3)


def fix_one(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)

    # scroll row into view
    page.evaluate(
        """(oid) => {
        const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        if (row) row.scrollIntoView({block: 'center'});
    }""",
        order_id,
    )
    time.sleep(0.3)

    # uncheck all first
    page.evaluate(
        "() => { [...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb => { if(cb.checked) cb.click(); }); }"
    )
    time.sleep(0.2)

    # check target row
    ok = page.evaluate(
        """(oid) => {
        const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        if (!row) return {error: 'row not found'};
        const cb = row.querySelector('input[type=checkbox]');
        if (!cb.checked) cb.click();
        return {ok: true};
    }""",
        order_id,
    )
    if ok.get("error"):
        return ok

    time.sleep(0.4)

    # click edit icon
    page.evaluate(
        """(oid) => {
        const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        const td = [...row.querySelectorAll('td')][4];
        const icon = td.querySelector('i.wing-web-component');
        if (icon) icon.click();
    }""",
        order_id,
    )
    time.sleep(0.8)

    # fill tracking via Playwright locator for reliability
    row = page.locator("table tbody tr").filter(has_text=order_id).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    if inp.count() == 0:
        return {"error": "no input after edit click", "orderId": order_id}

    inp.click()
    inp.fill(new_tracking)
    inp.press("Tab")
    time.sleep(0.5)

    if DRY_RUN:
        return {"dry_run": True, "orderId": order_id, "tracking": new_tracking}

    # click 선택 송장수정
    if not click_btn(page, "선택 송장수정"):
        return {"error": "선택 송장수정 button not clickable", "orderId": order_id}

    time.sleep(3)

    result_text = page.evaluate(
        """() => {
        return [...document.querySelectorAll('*')]
          .filter(el=>{
            const s=getComputedStyle(el);
            return el.offsetParent && (el.getAttribute('role')==='dialog'||(s.position==='fixed'&&parseInt(s.zIndex||0)>200));
          })
          .map(el=>(el.innerText||'').trim())
          .filter(t=>t.includes('선택물품')||t.includes('성공')||t.includes('실패')||t.includes('불가')||t.includes('변경'))
          .join('\\n---\\n');
    }"""
    )

    # verify tracking on row
    current = page.evaluate(
        """(oid) => {
        const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
        const span = row?.querySelector('.inline-field-value');
        return span ? span.innerText.replace(/\\D/g,'') : null;
    }""",
        order_id,
    )

    dismiss_modals(page)
    return {
        "orderId": order_id,
        "expected": new_tracking,
        "currentAfter": current,
        "ok": current == new_tracking,
        "resultText": result_text[:500],
    }


def main() -> int:
    excel_map = load_excel_map()
    print(f"Excel map: {len(excel_map)} entries")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)

        rows = load_all_rows(page)
        print(f"Wing rows loaded: {len(rows)}")

        mismatches = []
        missing = []
        ok_count = 0
        for r in rows:
            expected = match_expected(r["recipient"], r["address"], excel_map)
            if not expected:
                missing.append(r)
                continue
            if r["tracking"] != expected:
                mismatches.append({**r, "expected": expected})
            else:
                ok_count += 1

        print(f"OK: {ok_count}, mismatches: {len(mismatches)}, not in excel: {len(missing)}")
        for m in mismatches:
            print(f"  FIX {m['recipient']} | {m['orderId']} | {m['tracking']} -> {m['expected']}")

        log = {"ok": ok_count, "mismatches": mismatches, "results": []}

        for i, m in enumerate(mismatches, 1):
            print(f"\n[{i}/{len(mismatches)}] Fixing {m['recipient']} ({m['orderId']})...")
            res = fix_one(page, m["orderId"], m["expected"])
            print("  ->", res)
            log["results"].append(res)
            time.sleep(1)

        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nLog saved: {LOG}")
        fixed = sum(1 for r in log["results"] if r.get("ok"))
        print(f"Fixed: {fixed}/{len(mismatches)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
