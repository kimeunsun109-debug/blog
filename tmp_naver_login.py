# -*- coding: utf-8 -*-
"""Naver login via env NAVER_ID/NAVER_PW on CDP 9222."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
load_dotenv(Path(__file__).resolve().parent / ".env")

CDP = "http://127.0.0.1:9222"


def main() -> int:
    nid = os.getenv("NAVER_ID", "").strip()
    npw = os.getenv("NAVER_PW", "").strip()
    if not nid or not npw:
        print("NAVER_ID/PW missing")
        return 1
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = b.contexts[0].pages[0]
        page.goto("https://nid.naver.com/nidlogin.login", wait_until="domcontentloaded", timeout=60000)
        time.sleep(2)
        # prefer JS fill to avoid autocomplete quirks
        page.evaluate(
            """(args) => {
              const [id, pw] = args;
              const idEl = document.querySelector('#id') || document.querySelector('input[name=id]');
              const pwEl = document.querySelector('#pw') || document.querySelector('input[name=pw]');
              if (!idEl || !pwEl) return false;
              const set = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
              set.call(idEl, id);
              idEl.dispatchEvent(new Event('input', {bubbles:true}));
              set.call(pwEl, pw);
              pwEl.dispatchEvent(new Event('input', {bubbles:true}));
              return true;
            }""",
            [nid, npw],
        )
        time.sleep(0.5)
        btn = page.locator("#log\\.login, .btn_login, button[type=submit]").first
        if btn.count():
            btn.click()
        time.sleep(4)
        # captcha / 2fa may appear
        for i in range(60):
            if "nidlogin" not in page.url:
                print("LOGIN_OK", page.url[:80])
                return 0
            # check for captcha text
            body = (page.inner_text("body") or "")[:200]
            if i % 10 == 0:
                print(f"waiting login/captcha… {i*2}s url={page.url[:60]}")
            time.sleep(2)
        print("LOGIN_FAIL still on", page.url)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
