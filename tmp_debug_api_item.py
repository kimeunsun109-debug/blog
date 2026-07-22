# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    captured = []
    def on_resp(resp):
        if "/dashboard/search" in resp.url:
            try:
                d = resp.json()
                if isinstance(d, list):
                    captured.extend(d)
            except Exception as e:
                print("err", e)
    page.on("response", on_resp)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송지시');if(r)r.click();}")
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(5)
    sample = captured[0] if captured else {}
    print("count", len(captured))
    print("keys", list(sample.keys())[:15])
    print("receiverName", sample.get("receiverName"))
    print("orderId", sample.get("orderId"))
