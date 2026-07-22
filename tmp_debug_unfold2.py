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

    page.evaluate("""() => {
        const b = [...document.querySelectorAll('button.unfold, button')].find(b => (b.innerText||'').includes('펼치기'));
        if (b) b.click();
    }""")
    time.sleep(1)

    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(0.8)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("""() => { document.querySelector('label[for="radio-status-배송중"]')?.click(); }""")
    time.sleep(0.3)

    captured = []
    def on_resp(r):
        if "/dashboard/search" in r.url:
            try: captured.append(r.json())
            except: pass
    page.on("response", on_resp)
    page.evaluate("""() => {
        const btns = [...document.querySelectorAll('button')].filter(b => (b.innerText||'').trim()==='검색' && b.offsetParent);
        (btns[0]||btns[btns.length-1])?.click();
    }""")
    time.sleep(5)
    page.remove_listener("response", on_resp)

    print("captures", len(captured), "batch", len(captured[0]) if captured else 0)
    if captured and captured[0]:
        print("api first", captured[0][0].get("orderId"), captured[0][0].get("deliveryStatusCode"))

    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except: pass

    dom = page.evaluate("""()=>{
        const rows=[...document.querySelectorAll('table tbody tr')].filter(tr=>tr.querySelectorAll('td').length>=12);
        return rows.slice(0,2).map(tr=>{const t=[...tr.querySelectorAll('td')];return {orderId:(t[1]?.innerText||'').trim(),status:(t[9]?.innerText||'').trim().split('\\n')[0]};});
    }""")
    print("dom", json.dumps(dom, ensure_ascii=False))
