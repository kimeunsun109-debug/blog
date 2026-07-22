# -*- coding: utf-8 -*-
import sys
import time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    page = b.contexts[0].pages[0]
    page.goto("https://nid.naver.com/user2/help/myInfo?lang=ko_KR", wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
    url = page.url
    title = page.title()
    print("url", url)
    print("title", title)
    logged_in = "nidlogin" not in url and "login" not in url.lower()
    # also try blog write page
    page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
    print("write_url", page.url)
    print("logged_hint", "nidlogin" not in page.url)
