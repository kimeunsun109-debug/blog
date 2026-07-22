# -*- coding: utf-8 -*-
"""Try downloading Wing delivery excel via 엑셀 다운 with network intercept."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OUT_DIR = Path(r"C:\Users\user\OneDrive\Desktop")

RESPONSES: dict[str, bytes] = {}


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # Set 30-day range
        click_btn(page, "지난 30일")
        time.sleep(0.5)

        # Filter to 배송지시
        page.evaluate(
            "(s) => { const tab=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s&&el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/)); if(tab) tab.click(); }",
            "배송지시",
        )
        time.sleep(0.5)
        click_btn(page, "검색")
        time.sleep(4)

        # Click 엑셀 다운 and wait for any network requests
        downloaded_url = None
        excel_data = None

        def on_response(resp):
            nonlocal downloaded_url, excel_data
            url = resp.url
            content_type = resp.headers.get("content-type", "")
            if "excel" in content_type or "spreadsheet" in content_type or url.endswith(".xlsx") or "excel" in url.lower() or "download" in url.lower():
                try:
                    body = resp.body()
                    downloaded_url = url
                    excel_data = body
                    print(f"Got excel response: {url[:100]} size={len(body)}")
                except Exception as e:
                    print(f"Error reading response: {e}")

        page.on("response", on_response)

        click_btn(page, "엑셀 다운")
        time.sleep(5)

        if excel_data:
            out = OUT_DIR / "wing_delivery_current.xlsx"
            out.write_bytes(excel_data)
            print("saved:", out)
        else:
            print("no excel download detected, checking for modal/popup")
            info = page.evaluate(
                """() => ({
                btns: [...document.querySelectorAll('button')]
                  .filter(b=>b.offsetParent).map(b=>(b.innerText||'').trim()).filter(t=>t&&t.length<40),
                body: document.body.innerText.slice(1500,3000),
            })"""
            )
            print("btns:", info["btns"][:20])
            print("body:", info["body"][:500])


if __name__ == "__main__":
    main()
