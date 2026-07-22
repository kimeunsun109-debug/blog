# -*- coding: utf-8 -*-
"""Click each order's detail modal and extract optionId / vendorItemId."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
TARGETS = ["6101700515777", "6101705897008", "1101706248138"]
OUT = Path(__file__).parent / "tmp_option_ids.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        result: dict[str, str] = {}

        for oid in TARGETS:
            # Find row and click order number button
            clicked = page.evaluate(
                """(oid) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const row = rows.find(tr => (tr.innerText||'').includes(oid));
                if (!row) return false;
                // Click the td containing order number (not a button — it's a div/link)
                const td2 = [...row.querySelectorAll('td')][1];
                if (!td2) return false;
                // find clickable child
                const link = td2.querySelector('button,a') || td2;
                link.click();
                return true;
            }""",
                oid,
            )
            print(f"{oid} clicked td2: {clicked}")
            time.sleep(3)

            # Extract from order detail modal
            details = page.evaluate(
                """() => {
                // Look for modal with order details
                const allVisible = [...document.querySelectorAll('*')]
                  .filter(el => el.offsetParent !== null);
                // find any table with optionId header or rows with numbers
                const tables = [...document.querySelectorAll('table')]
                  .filter(t => t.offsetParent !== null)
                  .map(t => ({
                    head: [...t.querySelectorAll('th')].map(h=>h.innerText.trim()),
                    rows: [...t.querySelectorAll('tbody tr')].map(tr=>
                      [...tr.querySelectorAll('td')].map(td=>td.innerText.trim())
                    ),
                  }));
                // look for any input with optionId / vendorItemId style info
                const inputs = [...document.querySelectorAll('input')]
                  .filter(i=>i.offsetParent && i.type !=='checkbox' && i.type!=='radio' && i.type!=='file')
                  .map(i=>({v:i.value,ph:i.placeholder,cls:(i.className||'').slice(0,80)}));
                // body text of any overlay or fixed panel
                const overlays = [...document.querySelectorAll('[class*=modal],[class*=popup],[class*=overlay],[role=dialog]')]
                  .filter(el=>el.offsetParent)
                  .map(el=>(el.innerText||'').slice(0,3000));
                return {tables, inputs, overlays};
            }"""
            )

            option_id = None
            # Look for a table with optionId columns
            for tbl in details["tables"]:
                heads = [h.lower() for h in tbl["head"]]
                if any("옵션id" in h or "option" in h.lower() for h in heads):
                    idx = next(
                        (i for i, h in enumerate(heads) if "옵션id" in h or "optionid" in h.lower()),
                        None,
                    )
                    if idx is not None and tbl["rows"]:
                        option_id = tbl["rows"][0][idx] if idx < len(tbl["rows"][0]) else None
                    print(f"  found option table: heads={tbl['head']}, rows={tbl['rows'][:2]}")
                    break

            # Check overlays for any IDs
            for ovl in details["overlays"]:
                if "옵션ID" in ovl or "optionId" in ovl:
                    print("  overlay with optionId:", ovl[:500])

            print(f"  option_id: {option_id}")
            result[oid] = option_id or ""

            # close modal
            page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .filter(b => b.offsetParent)
                  .find(b => (b.innerText||'').trim() === '닫기');
                if (btn) btn.click();
            }"""
            )
            time.sleep(1)

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved:", result)


if __name__ == "__main__":
    main()
