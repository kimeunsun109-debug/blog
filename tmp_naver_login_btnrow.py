# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
load_dotenv(Path(__file__).resolve().parent / ".env")


def main() -> int:
    nid = os.getenv("NAVER_ID", "").strip()
    npw = os.getenv("NAVER_PW", "").strip()
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        page = b.contexts[0].pages[0]
        page.goto("https://nid.naver.com/nidlogin.login", wait_until="domcontentloaded", timeout=60000)
        time.sleep(1)
        page.fill("#id", nid)
        page.fill("#pw", npw)
        lens = page.evaluate(
            "() => ({id: (document.querySelector('#id')||{}).value?.length, pw:(document.querySelector('#pw')||{}).value?.length})"
        )
        print("lens", lens)
        page.locator("#loginBtn_row").click(force=True, timeout=10000)
        time.sleep(5)
        print("url", page.url)
        page.screenshot(path="logs/naver_login_btnrow.png", full_page=True)
        body = (page.inner_text("body") or "")[:800]
        print(body.replace("\n", " | "))
        for i in range(90):
            if "nidlogin" not in page.url:
                print("LOGIN_OK", page.url)
                return 0
            # new device / captcha pages
            if "captcha" in page.url.lower() or "release" in page.url.lower():
                print("NEED_MANUAL", page.url)
            time.sleep(2)
            if i % 10 == 0:
                print(f"wait {i*2}s {page.url[:70]}")
        print("LOGIN_FAIL")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
