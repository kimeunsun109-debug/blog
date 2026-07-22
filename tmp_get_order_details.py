# -*- coding: utf-8 -*-
"""Find target orders and get full row data to extract vendorItemId."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGETS = ["6101700515777", "6101705897008", "1101706248138"]
OUT = Path(__file__).parent / "tmp_order_details.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # filter to 배송지시
        page.evaluate(
            """() => {
            const tab = [...document.querySelectorAll('*')]
              .find(el => (el.innerText||'').trim() === '배송지시' && el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/));
            if (tab) tab.click();
        }"""
        )
        time.sleep(1)
        page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim() === '검색');
            if (btn) btn.click();
        }"""
        )
        time.sleep(4)

        # set 50 per page
        page.evaluate(
            """() => {
            const sel = [...document.querySelectorAll('select')]
              .find(s => [...s.options].some(o => (o.text||'').includes('개씩')));
            if (sel) { sel.value = '50'; sel.dispatchEvent(new Event('change', {bubbles: true})); }
        }"""
        )
        time.sleep(2)

        # paginate to find all target rows
        found: dict[str, dict] = {}
        for _ in range(15):
            rows_data = page.evaluate(
                """(targets) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const result = {};
                for (const row of rows) {
                    const tds = [...row.querySelectorAll('td')];
                    const t = i => (tds[i] ? tds[i].innerText.trim() : '');
                    // td[1] = orderId, td[4] = tracking, td[7] = recipient, td[11] = bundleId
                    const orderId = t(1);
                    if (!targets.includes(orderId)) continue;
                    const courierSel = row.querySelector('select');
                    result[orderId] = {
                        orderId,
                        tracking: t(4).replace(/\\D/g, ''),
                        bundleId: t(11),
                        recipient: t(7).split('\\n')[0].trim(),
                        courierText: courierSel ? courierSel.options[courierSel.selectedIndex]?.text : '',
                        // Try to get vendorItemId from row data attributes
                        rowAttrs: Object.fromEntries(
                            [...row.attributes].map(a => [a.name, a.value])
                        ),
                        // Scan all data attributes in cells
                        cellAttrs: tds.slice(0,8).map(td => ({
                            text: (td.innerText||'').slice(0,100),
                            attrs: Object.fromEntries([...td.attributes].map(a=>[a.name,a.value])),
                            childAttrs: [...td.querySelectorAll('[data-v],[vendoritem],[optionid]')]
                              .map(el => Object.fromEntries([...el.attributes].map(a=>[a.name,a.value]))),
                        })),
                    };
                }
                return result;
            }""",
                TARGETS,
            )
            found.update(rows_data)
            if all(oid in found for oid in TARGETS):
                break
            more = page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').trim() === '더 불러오기');
                if (btn && !btn.disabled) { btn.click(); return true; }
                return false;
            }"""
            )
            if not more:
                break
            time.sleep(2)

        OUT.write_text(json.dumps(found, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)
        for oid, d in found.items():
            print(f"  {oid}: {d.get('recipient')} bundle={d.get('bundleId')}")
            print(f"    rowAttrs: {d.get('rowAttrs')}")
            print(f"    cellAttrs[0]:{d.get('cellAttrs',[])[0] if d.get('cellAttrs') else 'n/a'}")


if __name__ == "__main__":
    main()
