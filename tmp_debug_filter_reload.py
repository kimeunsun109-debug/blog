# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(4)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)

    page.get_by_role("button", name="초기화").click()
    time.sleep(1)
    page.get_by_role("button", name="지난 30일").click()
    time.sleep(0.3)

    with page.expect_response(lambda r: "/dashboard/search" in r.url, timeout=30000) as resp:
        page.get_by_text("배송중", exact=True).click()
        time.sleep(0.3)
        # click search in filter area - last 검색 button
        page.locator("button").filter(has_text="검색").last.click()
    data = resp.value.json()
    print("API response count:", len(data) if isinstance(data, list) else data)
    if isinstance(data, list) and data:
        print("first api order:", data[0].get("orderId"), data[0].get("deliveryStatusCode"))

    time.sleep(2)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except: pass

    dom = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].slice(0,3).map(tr=>{
        const tds=[...tr.querySelectorAll('td')];
        return {orderId:(tds[1]?.innerText||'').trim(), status:(tds[9]?.innerText||'').split('\\n')[0]};
    })""")
    print("dom:", json.dumps(dom, ensure_ascii=False))
    print("found plan order:", page.evaluate("(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))", "10101720039820"))
