# -*- coding: utf-8 -*-
import json, re, time
from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    captured = []

    def on_resp(resp):
        if "/delivery/management/dashboard/search" in resp.url:
            try:
                data = resp.json()
                n = len(data) if isinstance(data, list) else len(data.get("content", data.get("data", [])) or [])
                captured.append({"url": resp.url[:120], "count": n, "type": type(data).__name__})
            except Exception as e:
                captured.append({"error": str(e)})

    page.on("response", on_resp)
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(3)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    time.sleep(0.3)
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송지시');if(r)r.click();}")
    time.sleep(0.3)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(5)
    dom = page.evaluate("()=>[...document.querySelectorAll('table tbody tr')].length")
    radios = page.evaluate("()=>[...document.querySelectorAll('[id^=radio-status-]')].map(r=>({id:r.id,checked:r.checked}))")
    print("dom rows:", dom)
    print("radios:", json.dumps(radios, ensure_ascii=False))
    print("api captures:", json.dumps(captured, ensure_ascii=False, indent=2))
