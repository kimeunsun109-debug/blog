# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

def click_btn(page, text):
    return page.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}", text)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(5)
    click_btn(page, "초기화")
    time.sleep(0.8)
    click_btn(page, "지난 30일")
    time.sleep(0.3)

    captured = []
    def on_resp(r):
        if "/dashboard/search" in r.url:
            try: captured.append(r.json())
            except: pass
    page.on("response", on_resp)

    # same as successful test_one_fix
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송중")
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(5)
    page.remove_listener("response", on_resp)

    print("captures", len(captured), "n", len(captured[0]) if captured else 0)
    if captured and captured[0]:
        print("api status", captured[0][0].get("deliveryStatusCode"), "oid", captured[0][0].get("orderId"))

    dom = page.evaluate("""()=>{const tr=[...document.querySelectorAll('table tbody tr')].find(r=>r.querySelectorAll('td').length>=12);const t=tr?[...tr.querySelectorAll('td')]:[];return {orderId:(t[1]?.innerText||'').trim(),status:(t[9]?.innerText||'').trim().split('\\n')[0]};}""")
    print("dom", dom)
    if captured:
        oid = str(captured[0][0]["orderId"])
        print("found", page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", oid))
