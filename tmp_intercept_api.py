# -*- coding: utf-8 -*-
"""Intercept Wing API responses while loading the delivery page to get vendorItemId."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGETS = ["6101700515777", "6101705897008", "1101706248138"]
OUT = Path(__file__).parent / "tmp_intercepted_data.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]

        # Create a fresh page and intercept responses
        page = ctx.new_page()

        api_data: list[dict] = []

        def on_response(resp):
            try:
                ct = resp.headers.get("content-type", "")
                url = resp.url
                if "application/json" in ct and any(
                    kw in url for kw in ["delivery", "order", "shipment", "sfl-portal"]
                ):
                    try:
                        body = resp.json()
                        body_str = json.dumps(body, ensure_ascii=False)
                        if any(oid in body_str for oid in TARGETS) or "vendorItemId" in body_str or "optionId" in body_str:
                            api_data.append({"url": url, "body": body})
                            print(f"CAPTURED: {url[:100]}")
                    except Exception:
                        pass
            except Exception:
                pass

        page.on("response", on_response)

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)

        # Filter to 배송지시, 30 days
        page.evaluate(
            "(t) => { const b = [...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()===t); if(b)b.click(); }",
            "지난 30일",
        )
        time.sleep(0.3)
        page.evaluate(
            "(s) => { const tab=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s&&el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/)); if(tab)tab.click(); }",
            "배송지시",
        )
        time.sleep(0.5)
        page.evaluate(
            "(t) => { const b = [...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()===t); if(b)b.click(); }",
            "검색",
        )
        time.sleep(5)

        # Load more pages to include our targets
        for _ in range(20):
            body = page.evaluate("() => document.body.innerText")
            if all(oid in body for oid in TARGETS):
                print("Found all targets in DOM")
                break
            more = page.evaluate(
                "(t) => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
                "더 불러오기",
            )
            if not more:
                break
            time.sleep(2)

        # Print what we captured
        print(f"\nCaptured {len(api_data)} API responses with relevant data")
        for item in api_data:
            print(f"\nURL: {item['url'][:100]}")
            body_str = json.dumps(item["body"], ensure_ascii=False)
            # look for vendorItemId
            import re
            vids = re.findall(r'"vendorItemId"\s*:\s*(\d+)', body_str)
            oits = re.findall(r'"optionId"\s*:\s*(\d+)', body_str)
            oids_in = [oid for oid in TARGETS if oid in body_str]
            print(f"  vendorItemIds: {vids[:10]}, optionIds: {oits[:10]}, orderIds: {oids_in}")

        # Try to find vendorItemId from captured data
        vendor_item_map = {}
        for item in api_data:
            body_str = json.dumps(item["body"], ensure_ascii=False)
            for oid in TARGETS:
                if oid in body_str:
                    # Try to extract vendorItemId from context around this orderId
                    import re
                    chunk_match = re.search(
                        r'\{[^{}]*"' + oid.replace(".", "\\.") + r'"[^{}]*\}',
                        body_str,
                    )
                    if chunk_match:
                        chunk = chunk_match.group(0)
                        vid = re.search(r'"vendorItemId"\s*:\s*(\d+)', chunk)
                        if vid:
                            vendor_item_map[oid] = vid.group(1)

        print("\nvendorItemId map:", vendor_item_map)
        OUT.write_text(
            json.dumps({"api_data": api_data, "vendor_item_map": vendor_item_map}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        page.close()


if __name__ == "__main__":
    main()
