# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    btns = page.evaluate("""()=>[...document.querySelectorAll('button')].map((b,i)=>({
        i, text:(b.innerText||'').trim(), visible:!!b.offsetParent, disabled:b.disabled,
        cls:(b.className||'').slice(0,50)
    })).filter(b=>b.text.includes('검색'))""")
    print(json.dumps(btns, ensure_ascii=False, indent=2))
