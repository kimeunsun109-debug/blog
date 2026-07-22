# -*- coding: utf-8 -*-
"""Search each order by number on Wing order inquiry and extract optionId."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/order/info"
TARGETS = {
    "6101700515777": {"name": "김민서", "expected": "462872830652"},
    "6101705897008": {"name": "이수민", "expected": "462872831374"},
    "1101706248138": {"name": "김하나", "expected": "462872831061"},
}
OUT = Path(__file__).parent / "tmp_vendor_item_ids2.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        result = {}

        for oid, info in TARGETS.items():
            page.goto(URL, wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)

            # Select 주문번호 search type
            page.evaluate(
                """() => {
                const sel = [...document.querySelectorAll('select')]
                  .find(s => [...s.options].some(o => o.text.includes('주문번호')));
                if (sel) {
                    const opt = [...sel.options].find(o => o.text.trim() === '주문번호');
                    if (opt) sel.value = opt.value;
                }
            }"""
            )
            # Fill search input
            page.evaluate(
                """(oid) => {
                const inp = document.querySelector('input[type=text]');
                if (inp) { inp.value = oid; inp.dispatchEvent(new Event('input',{bubbles:true})); }
            }""",
                oid,
            )
            # Click search
            page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').trim() === '검색');
                if (btn) btn.click();
            }"""
            )
            time.sleep(3)

            data = page.evaluate(
                """(oid) => {
                const tables = [...document.querySelectorAll('table')].map(t => ({
                    heads: [...t.querySelectorAll('th')].map(h=>h.innerText.trim()),
                    rows: [...t.querySelectorAll('tbody tr')].map(tr=>[...tr.querySelectorAll('td')].map(td=>td.innerText.trim())),
                }));
                return {body: document.body.innerText.slice(0,2000), tables};
            }""",
                oid,
            )

            print(f"\n{oid} ({info['name']}):")
            print("  body:", data["body"][:300])
            option_id = None
            for tbl in data["tables"]:
                print("  table heads:", tbl["heads"][:10])
                if tbl["rows"]:
                    print("  first row:", tbl["rows"][0][:8])
                for i, h in enumerate(tbl["heads"]):
                    if "옵션ID" in h or "옵션id" in h.lower():
                        if tbl["rows"]:
                            option_id = tbl["rows"][0][i]
                            break
                if option_id:
                    break

            print(f"  optionId: {option_id}")
            result[oid] = option_id or ""

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\nsaved:", result)


if __name__ == "__main__":
    main()
