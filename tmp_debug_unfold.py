# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", wait_until="domcontentloaded", timeout=120000)
    time.sleep(4)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")

    # expand search panel
    page.locator("button").filter(has_text="검색 펼치기").click()
    time.sleep(1)

    btns = page.evaluate("""()=>[...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='검색').map(b=>({visible:!!b.offsetParent,disabled:b.disabled}))""")
    print("search btns after unfold:", btns)

    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(0.8)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("""() => { const lbl = document.querySelector('label[for="radio-status-배송중"]'); if (lbl) lbl.click(); }""")
    time.sleep(0.3)

    with page.expect_response(lambda r: "/dashboard/search" in r.url, timeout=30000) as resp:
        page.locator("button").filter(has_text="검색").filter(has_not_text="펼치기").last.click()
    api = resp.value.json()
    print("api count", len(api) if isinstance(api, list) else 0)
    if isinstance(api, list) and api:
        print("first", api[0]["orderId"], api[0]["deliveryStatusCode"])

    time.sleep(2)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except: pass

    dom = page.evaluate("""()=>{const tr=[...document.querySelectorAll('table tbody tr')].find(r=>r.querySelectorAll('td').length>=12);const tds=tr?[...tr.querySelectorAll('td')]:[];return {orderId:(tds[1]?.innerText||'').trim(),status:(tds[9]?.innerText||'').trim()};}""")
    print("dom first", dom)
    oid = str(api[0]["orderId"]) if api else ""
    print("match", page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", oid))
