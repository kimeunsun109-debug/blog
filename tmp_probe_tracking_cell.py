# -*- coding: utf-8 -*-
"""Click tracking cell on target row and probe modal/input that appears."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_tracking_cell_click.json"
TARGET_ORDER = "6101700515777"
NEW_TRACKING = "462872830652"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # click the tracking cell (td[4]) of target row
        result = page.evaluate(
            """(orderId) => {
            const row = [...document.querySelectorAll('table tbody tr')]
              .find(tr => (tr.innerText||'').includes(orderId));
            if (!row) return {error: 'not found'};
            const td = row.querySelectorAll('td')[4];
            if (!td) return {error: 'no td4'};
            // look for clickable element
            const btn = td.querySelector('button,a,[onclick]') || td;
            btn.click();
            return {ok: true, tdText: td.innerText.slice(0,100)};
        }""",
            TARGET_ORDER,
        )
        print("click tracking cell:", result)
        time.sleep(3)

        info = page.evaluate(
            """() => ({
            url: location.href,
            modals: [...document.querySelectorAll('.modal, [class*=modal], [role=dialog], [class*=popup], [class*=overlay], [class*=layer]')]
              .filter(el => el.offsetParent !== null)
              .map(el => ({
                cls: (el.className||'').slice(0,100),
                text: (el.innerText||'').slice(0,2000),
                inputs: [...el.querySelectorAll('input,select,textarea')].map(i=>({tag:i.tagName,v:i.value,ph:i.placeholder,type:i.type,cls:(i.className||'').slice(0,80)})),
                buttons: [...el.querySelectorAll('button')].map(b=>(b.innerText||'').trim()).filter(Boolean),
              })),
            visInputs: [...document.querySelectorAll('input[type=text]')]
              .filter(i => i.offsetParent !== null)
              .map(i => ({v:i.value, ph:i.placeholder, cls:(i.className||'').slice(0,80)})),
        })"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("modals:", len(info["modals"]))
        for m in info["modals"]:
            print("  cls:", m["cls"][:60])
            print("  text:", m["text"][:400])
            print("  inputs:", [(i["tag"],i["v"],i["ph"],i["cls"][:50]) for i in m["inputs"]])
            print("  btns:", m["buttons"])
        print("visible text inputs:", [(i["v"], i["ph"], i["cls"][:50]) for i in info["visInputs"]])


if __name__ == "__main__":
    main()
