# -*- coding: utf-8 -*-
"""Naver login with keyboard typing (anti-bot form)."""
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
        time.sleep(1.5)
        # Turn off IP security if toggle visible
        try:
            page.locator("text=IP 보안").first.click(timeout=2000)
            time.sleep(0.3)
        except Exception:
            pass

        id_box = page.locator("#id").first
        pw_box = page.locator("#pw").first
        id_box.click()
        time.sleep(0.3)
        # clear
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.type(nid, delay=40)
        time.sleep(0.3)
        pw_box.click()
        time.sleep(0.3)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.type(npw, delay=40)
        time.sleep(0.5)
        page.locator("#log\\.login").click()
        time.sleep(5)
        page.screenshot(path="logs/naver_login_after.png", full_page=True)
        print("url", page.url)
        if "nidlogin" not in page.url:
            print("LOGIN_OK")
            return 0
        # wait for manual captcha up to 3 min
        print("waiting captcha/2FA if any…")
        for i in range(90):
            if "nidlogin" not in page.url:
                print("LOGIN_OK", page.url[:80])
                return 0
            time.sleep(2)
            if i % 15 == 0:
                print(f"…{i*2}s still {page.url[:50]}")
        print("LOGIN_FAIL")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
