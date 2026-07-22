# -*- coding: utf-8 -*-
"""Navigate to delivery management, reload with 30-day range, find targets, read row attrs."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGETS = ["6101700515777", "6101705897008", "1101706248138"]
OUT = Path(__file__).parent / "tmp_row_html.json"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def row_count(page) -> int:
    return page.evaluate("() => document.querySelectorAll('table tbody tr').length")


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # Set 30-day range
        click_btn(page, "지난 30일")
        time.sleep(0.5)

        # Filter 배송지시
        page.evaluate(
            "(s) => { const tab=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s&&el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/)); if(tab) tab.click(); }",
            "배송지시",
        )
        time.sleep(0.5)
        click_btn(page, "검색")
        time.sleep(4)

        # set 50/page
        page.evaluate(
            "() => { const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>(o.text||'').includes('개씩'))); if(sel){sel.value='50';sel.dispatchEvent(new Event('change',{bubbles:true}));} }"
        )
        time.sleep(2)

        # Paginate to find all targets
        for _ in range(20):
            body = page.evaluate("() => document.body.innerText")
            if all(oid in body for oid in TARGETS):
                break
            more = click_btn(page, "더 불러오기")
            if not more:
                break
            time.sleep(2)

        found = [oid for oid in TARGETS if oid in page.evaluate("() => document.body.innerText")]
        print("found:", found)
        print("rows:", row_count(page))

        result = {}
        for oid in found:
            info = page.evaluate(
                """(oid) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const row = rows.find(tr => (tr.innerText||'').includes(oid));
                if (!row) return {error: 'no row'};
                const tds = [...row.querySelectorAll('td')];
                const td1 = tds[1];
                const div1 = td1 ? td1.querySelector('div') : null;
                const trackAttr = div1 ? div1.getAttribute('deliverytrackingmodal') : '';
                const invoiceAttr = div1 ? div1.getAttribute('additionalinvoiceviewmodal') : '';
                return {
                    trackAttr,
                    invoiceAttr,
                    td1html: td1 ? td1.innerHTML.slice(0,1000) : '',
                };
            }""",
                oid,
            )
            print(f"{oid}: trackAttr={info.get('trackAttr','')[:100]}")
            print(f"  invoiceAttr={info.get('invoiceAttr','')[:100]}")
            result[oid] = info

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)


if __name__ == "__main__":
    main()
