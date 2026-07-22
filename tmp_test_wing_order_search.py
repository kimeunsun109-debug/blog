# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

TEST = "28101715749859"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송지시');if(r)r.click();}")
    inp = page.locator("input[placeholder*='검색']").first
    inp.fill(TEST)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(4)
    rows = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].map(tr=>(tr.innerText||'').slice(0,120))""")
    print("rows", len(rows))
    for r in rows[:5]:
        print(r)
