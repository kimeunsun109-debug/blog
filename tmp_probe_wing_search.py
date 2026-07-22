# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    info = page.evaluate("""() => ({
        inputs: [...document.querySelectorAll('input, select')].map(el=>({tag:el.tagName,type:el.type||'',placeholder:el.placeholder||'',name:el.name||'',id:el.id||''})).slice(0,20),
        searchArea: (document.querySelector('.search-area,.filter-area,[class*=search]')||{}).innerText?.slice(0,500)
    })""")
    print(json.dumps(info, ensure_ascii=False, indent=2)[:3000])
