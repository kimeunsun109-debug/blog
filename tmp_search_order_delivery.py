# -*- coding: utf-8 -*-
"""Search each order by order number via Wing delivery management search."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGETS = {
    "6101700515777": {"name": "김민서", "expected": "462872830652"},
    "6101705897008": {"name": "이수민", "expected": "462872831374"},
    "1101706248138": {"name": "김하나", "expected": "462872831061"},
}
OUT = Path(__file__).parent / "tmp_search_orders.json"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        result = {}

        for oid, meta in TARGETS.items():
            page.goto(URL, wait_until="domcontentloaded", timeout=120000)
            time.sleep(5)

            # Set 30-day range
            click_btn(page, "지난 30일")
            time.sleep(0.5)

            # Open advanced search and select 주문번호 field
            adv_opened = page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').includes('검색 열기') || (b.innerText||'').includes('상세조건'));
                if (btn) { btn.click(); return true; }
                return false;
            }"""
            )
            time.sleep(1)

            # Set search type to 주문번호
            set_type = page.evaluate(
                """() => {
                const sels = [...document.querySelectorAll('select')];
                for (const sel of sels) {
                    const opt = [...sel.options].find(o => o.text.trim() === '주문번호');
                    if (opt) { sel.value = opt.value; sel.dispatchEvent(new Event('change',{bubbles:true})); return opt.value; }
                }
                return null;
            }"""
            )
            time.sleep(0.5)

            # Fill order number
            page.evaluate(
                """(oid) => {
                const inputs = [...document.querySelectorAll('input[type=text], input:not([type=radio]):not([type=checkbox]):not([type=file])')];
                const inp = inputs.find(i => i.offsetParent && !i.disabled && !i.readOnly && i.value === '');
                if (inp) { inp.value = oid; inp.dispatchEvent(new Event('input',{bubbles:true})); inp.dispatchEvent(new Event('change',{bubbles:true})); return inp.placeholder; }
                return null;
            }""",
                oid,
            )

            click_btn(page, "검색")
            time.sleep(4)

            # Read the row
            row_data = page.evaluate(
                """(oid) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const row = rows.find(tr => (tr.innerText||'').includes(oid));
                if (!row) return {error: 'not found', count: rows.length};
                const tds = [...row.querySelectorAll('td')];
                const div1 = tds[1] ? tds[1].querySelector('div') : null;
                const trackingModal = div1 ? div1.getAttribute('deliverytrackingmodal') : '';
                const invoiceModal = div1 ? div1.getAttribute('additionalinvoiceviewmodal') : '';
                return {
                    texts: tds.map(t=>(t.innerText||'').slice(0,100)),
                    trackingModal,
                    invoiceModal,
                    td1html: tds[1] ? tds[1].innerHTML.slice(0,1500) : '',
                };
            }""",
                oid,
            )
            print(f"\n{oid} ({meta['name']}):")
            if "error" in row_data:
                print(f"  ERROR: {row_data}")
                # show body search result
                body_sample = page.evaluate("() => document.body.innerText.slice(0, 1000)")
                print("  body:", body_sample[:300])
            else:
                print(f"  texts[1-5]: {row_data['texts'][1:6]}")
                print(f"  trackingModal: {row_data['trackingModal'][:200]}")
                print(f"  invoiceModal: {row_data['invoiceModal'][:200]}")
            result[oid] = row_data

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
