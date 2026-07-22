# -*- coding: utf-8 -*-
"""Debug Wing CDP pages and API."""
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    ctx = browser.contexts[0]
    pages = [{"url": pg.url, "title": pg.title()} for pg in ctx.pages]
    print(json.dumps(pages, ensure_ascii=False, indent=2))
