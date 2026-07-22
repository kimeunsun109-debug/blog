# -*- coding: utf-8 -*-
"""Download current 배송지시 excel and extract vendorItemId / optionId fields."""
from __future__ import annotations

import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT_DIR = Path(r"C:\Users\user\OneDrive\Desktop")


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # Dismiss modals
        page.evaluate(
            """() => {
            [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent && ['닫기','취소'].includes((b.innerText||'').trim()))
              .forEach(b => b.click());
        }"""
        )
        time.sleep(1)

        # Click 엑셀 다운 button
        ok = page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .find(b => !b.disabled && (b.innerText||'').trim() === '엑셀 다운');
            if (btn) { btn.click(); return true; }
            return false;
        }"""
        )
        print("엑셀 다운 clicked:", ok)

        with page.expect_download(timeout=30000) as dl:
            pass

        download = dl.value
        dest = OUT_DIR / download.suggested_filename
        download.save_as(str(dest))
        print("Downloaded:", dest)


if __name__ == "__main__":
    main()
