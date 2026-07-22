# -*- coding: utf-8 -*-
"""Get vendorItemId from Wing order inquiry page."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
TARGETS = {
    "6101700515777": {"name": "김민서", "expected": "462872830652"},
    "6101705897008": {"name": "이수민", "expected": "462872831374"},
    "1101706248138": {"name": "김하나", "expected": "462872831061"},
}
OUT = Path(__file__).parent / "tmp_vendor_item_ids.json"


def search_order(page, order_id: str) -> dict:
    """Use Wing order inquiry to find optionId."""
    url = f"https://wing.coupang.com/tenants/sfl-portal/order/info?orderId={order_id}"
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(4)
    data = page.evaluate(
        """(oid) => {
        const body = document.body.innerText;
        const tables = [...document.querySelectorAll('table')].map(t => ({
            heads: [...t.querySelectorAll('th')].map(h=>h.innerText.trim()),
            rows: [...t.querySelectorAll('tbody tr')].map(tr=>[...tr.querySelectorAll('td')].map(td=>td.innerText.trim())),
        }));
        return {body: body.slice(0,3000), tables};
    }""",
        order_id,
    )
    return data


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        result = {}
        for oid, info in TARGETS.items():
            data = search_order(page, oid)
            # Look for optionId / 옵션ID in tables
            option_id = None
            for tbl in data["tables"]:
                heads_lower = [h.lower() for h in tbl["heads"]]
                print(f"  {oid} table heads: {tbl['heads'][:10]}")
                for i, h in enumerate(heads_lower):
                    if "옵션id" in h or "optionid" in h or "option" in h:
                        if tbl["rows"]:
                            option_id = tbl["rows"][0][i] if i < len(tbl["rows"][0]) else None
                            break
                if option_id:
                    break
            print(f"  {oid} ({info['name']}): optionId={option_id}")
            print(f"  body sample: {data['body'][:400]}")
            result[oid] = option_id or ""

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved:", result)


if __name__ == "__main__":
    main()
