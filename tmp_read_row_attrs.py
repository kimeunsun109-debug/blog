# -*- coding: utf-8 -*-
"""Click order row to open detail and read openOrderDetailDialogParams."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGETS = ["6101700515777", "6101705897008", "1101706248138"]
OUT = Path(__file__).parent / "tmp_order_params.json"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const btn = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim() === t); if(btn&&!btn.disabled){btn.click();return true;} return false; }",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # filter 배송지시
        page.evaluate(
            "() => { const tab = [...document.querySelectorAll('*')].find(el => (el.innerText||'').trim()==='배송지시' && el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/)); if(tab) tab.click(); }"
        )
        time.sleep(1)
        click_btn(page, "검색")
        time.sleep(4)

        # load until we find all targets
        for _ in range(15):
            body = page.evaluate("() => document.body.innerText")
            if all(oid in body for oid in TARGETS):
                break
            more = page.evaluate(
                "() => { const btn = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim()==='더 불러오기'); if(btn&&!btn.disabled){btn.click();return true;} return false; }"
            )
            if not more:
                break
            time.sleep(2)

        # For each target, click the tracking number td to open a detail view
        # Or click the 주문번호 area
        result = {}
        for oid in TARGETS:
            # click main cell area (td[1]) — this area has a delivery tracking modal
            r = page.evaluate(
                """(oid) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const row = rows.find(tr => (tr.innerText||'').includes(oid));
                if (!row) return {error: 'no row'};
                const tds = [...row.querySelectorAll('td')];
                const td1 = tds[1];
                if (!td1) return {error: 'no td1'};
                // read the deliverytrackingmodal attr value from the div inside td1
                const div = td1.querySelector('div');
                const trackAttr = div ? div.getAttribute('deliverytrackingmodal') : null;
                const invoiceAttr = div ? div.getAttribute('additionalinvoiceviewmodal') : null;
                return {
                    trackAttr,
                    invoiceAttr,
                    tdHtml: td1.innerHTML.slice(0, 500),
                };
            }""",
                oid,
            )
            print(f"{oid}: {r}")
            result[oid] = r

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)


if __name__ == "__main__":
    main()
