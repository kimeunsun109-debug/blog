# -*- coding: utf-8 -*-
"""Scan Wing delivery pages and compare tracking numbers with Excel mapping."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import openpyxl
from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
CDP = "http://127.0.0.1:9233"
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
OUT = Path(__file__).parent / "tmp_tracking_mismatches.json"

TRACK, NAME = 3, 19


def load_mapping() -> dict[str, str]:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    mapping: dict[str, str] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[NAME]:
            continue
        name = str(row[NAME]).strip()
        tr = row[TRACK]
        mapping[name] = str(int(tr)) if tr else ""
    wb.close()
    return mapping


def parse_rows(page) -> list[dict]:
    return page.evaluate(
        """() => {
        const table = document.querySelector('table');
        if (!table) return [];
        return [...table.querySelectorAll('tbody tr')].map(tr => {
          const tds = [...tr.querySelectorAll('td')];
          const texts = tds.map(td => (td.innerText||'').trim());
          const recipient = (texts[7]||'').split('\\n')[0].trim();
          const tracking = (texts[4]||'').replace(/\\D/g,'');
          return {
            orderId: texts[1]||'',
            recipient,
            tracking,
            status: texts[9]||'',
            orderer: texts[12]||'',
          };
        });
    }"""
    )


def filter_status(page, status: str) -> None:
    clicked = page.evaluate(
        """(status) => {
        const tab = [...document.querySelectorAll('a,button,li,span,div')]
          .find(n => {
            const t = (n.innerText||'').trim();
            return t === status || t.startsWith(status + ' ') || t.startsWith(status + '\\n');
          });
        if (tab) { tab.click(); return 'tab'; }
        const el = document.querySelector('#radio-status-' + status);
        if (el) { el.click(); return 'radio'; }
        return null;
    }""",
        status,
    )
    if not clicked:
        raise RuntimeError(f"cannot select status {status}")
    time.sleep(2)
    page.evaluate(
        """() => {
        const btn = [...document.querySelectorAll('button')]
          .find(b => (b.innerText||'').trim() === '검색');
        if (btn) btn.click();
    }"""
    )
    time.sleep(3)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass


def load_more(page) -> bool:
    try:
        added = page.evaluate(
            """() => {
            const before = document.querySelectorAll('table tbody tr').length;
            const btn = [...document.querySelectorAll('button')]
              .find(b => (b.innerText||'').trim() === '더 불러오기');
            if (!btn || btn.disabled) return 0;
            btn.click();
            return before;
        }"""
        )
        if not added:
            return False
        for _ in range(20):
            time.sleep(0.5)
            grew = page.evaluate(
                """(before) => document.querySelectorAll('table tbody tr').length > before""",
                added,
            )
            if grew:
                time.sleep(1)
                return True
        return False
    except Exception:
        return False


def collect_all(page, status: str) -> list[dict]:
    filter_status(page, status)
    seen: set[str] = set()
    all_rows: list[dict] = []
    stagnant = 0
    while stagnant < 3:
        rows = parse_rows(page)
        added = 0
        for r in rows:
            key = r.get("orderId", "")
            if key and key not in seen:
                seen.add(key)
                r["tab"] = status
                all_rows.append(r)
                added += 1
        if load_more(page):
            stagnant = 0
        else:
            stagnant += 1
    return all_rows


def main() -> None:
    mapping = load_mapping()
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if "delivery/management" not in page.url:
            page.goto(URL, wait_until="domcontentloaded", timeout=120000)
            time.sleep(4)

        all_rows: list[dict] = []
        for status in ("배송지시", "배송중"):
            all_rows.extend(collect_all(page, status))

        mismatches = []
        missing_in_excel = []
        ok = []
        for r in all_rows:
            name = r["recipient"]
            current = re.sub(r"\D", "", r.get("tracking", ""))
            expected = mapping.get(name, "")
            if not expected:
                missing_in_excel.append(r)
                continue
            if current != expected:
                mismatches.append({**r, "expected": expected, "current": current})
            else:
                ok.append(r)

        result = {
            "total_rows": len(all_rows),
            "ok": len(ok),
            "mismatches": mismatches,
            "missing_in_excel_count": len(missing_in_excel),
            "missing_in_excel_sample": missing_in_excel[:20],
        }
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("total", len(all_rows), "mismatches", len(mismatches), "ok", len(ok))
        for m in mismatches[:30]:
            print(f"  {m['recipient']}: {m['current']} -> {m['expected']} ({m['tab']})")


if __name__ == "__main__":
    main()
