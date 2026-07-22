# -*- coding: utf-8 -*-
"""Download the 엑셀 대량배송 template or probe the upload format."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT_DIR = Path(r"C:\Users\user\OneDrive\Desktop")


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # The modal is still open from previous probe
        # Check what the template download button does
        with page.expect_download(timeout=15000) as dl:
            page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').trim() === '엑셀 대량배송 작성가이드');
                if (btn) btn.click();
            }"""
            )
        download = dl.value
        dest = OUT_DIR / download.suggested_filename
        download.save_as(str(dest))
        print("Downloaded:", dest)


if __name__ == "__main__":
    main()
