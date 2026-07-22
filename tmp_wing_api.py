# -*- coding: utf-8 -*-
"""Use Wing API to get order details and find vendorItemId."""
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
OUT = Path(__file__).parent / "tmp_api_order_data.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0]

        # Navigate to delivery management to get authenticated cookies/session
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # Find the Wing API base URL and try fetching order details directly
        result = {}
        for oid, meta in TARGETS.items():
            # Try Wing SFL portal order detail API
            api_result = page.evaluate(
                """async (orderId) => {
                try {
                    // Try order detail endpoint
                    const res = await fetch('/tenants/sfl-portal/order/info/detail?orderId=' + orderId, {
                        credentials: 'include',
                        headers: {'Accept': 'application/json, */*'},
                    });
                    const text = await res.text();
                    return {status: res.status, body: text.slice(0, 3000)};
                } catch(e) {
                    return {error: e.message};
                }
            }""",
                oid,
            )
            print(f"{oid} ({meta['name']}) - status {api_result.get('status')}: {api_result.get('body','')[:300]}")
            result[oid] = api_result

            # Try alternative endpoints
            for endpoint in [
                f"/tenants/sfl-portal/delivery/management/detail?orderId={oid}",
                f"/api/v1/order/{oid}",
                f"/tenants/sfl-portal/order/info?orderId={oid}&type=json",
            ]:
                r2 = page.evaluate(
                    """async (url) => {
                    try {
                        const res = await fetch(url, {credentials: 'include', headers: {'Accept': 'application/json'}});
                        const text = await res.text();
                        return {status: res.status, url, body: text.slice(0, 500)};
                    } catch(e) { return {error: e.message, url}; }
                }""",
                    endpoint,
                )
                if r2.get("status") in (200, None) and r2.get("body") and "{" in str(r2.get("body", "")):
                    print(f"  HIT {endpoint}: {r2['body'][:200]}")

        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
