# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    if "delivery/management" not in page.url:
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)

    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    time.sleep(0.3)

    page.evaluate("""() => {
        const r = document.querySelector('#radio-status-배송중');
        const lbl = document.querySelector('label[for="radio-status-배송중"]');
        if (lbl) lbl.click();
        else if (r) { r.click(); }
    }""")
    time.sleep(0.5)

    with page.expect_response(lambda r: "/dashboard/search" in r.url, timeout=30000) as resp:
        page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색'&&b.offsetParent);if(b)b.click();}")
    api_data = resp.value.json()
    print("api count", len(api_data) if isinstance(api_data, list) else 0)
    if isinstance(api_data, list) and api_data:
        print("api first", api_data[0].get("orderId"), api_data[0].get("deliveryStatusCode"), api_data[0].get("invoiceNumber"))

    time.sleep(3)
    dom = page.evaluate("""()=>{
        const rows=[...document.querySelectorAll('table tbody tr')].filter(tr=>tr.querySelectorAll('td').length>=12);
        return {count:rows.length, first:{orderId:(rows[0]?.querySelectorAll('td')[1]?.innerText||'').trim(), status:(rows[0]?.querySelectorAll('td')[9]?.innerText||'').trim()}};
    }""")
    print("dom", dom)
    oid = str(api_data[0]["orderId"]) if api_data else "10101720039820"
    print("order in dom", page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", oid))
