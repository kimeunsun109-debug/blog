# -*- coding: utf-8 -*-
"""Poll until Naver login on CDP 9222 succeeds."""
from __future__ import annotations

import sys
import time

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        page = b.contexts[0].pages[0]
        for i in range(180):  # up to ~15 min
            try:
                page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded", timeout=30000)
                time.sleep(2)
                if "nidlogin" not in page.url:
                    print("LOGIN_OK", page.url[:100])
                    return 0
            except Exception as e:
                print("err", type(e).__name__)
            if i % 6 == 0:
                print(f"still waiting login… {i*5}s")
            time.sleep(5)
    print("LOGIN_TIMEOUT")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
