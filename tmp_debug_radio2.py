# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")

    # click label for 배송중
    page.evaluate("""() => {
        const lbl = [...document.querySelectorAll('label')].find(l => (l.innerText||'').trim() === '배송중');
        if (lbl) lbl.click();
        else {
            const r = document.querySelector('#radio-status-배송중');
            if (r) { r.checked = true; r.dispatchEvent(new Event('input',{bubbles:true})); r.dispatchEvent(new Event('change',{bubbles:true})); }
        }
    }""")
    time.sleep(0.5)
    checked = page.evaluate("()=>document.querySelector('#radio-status-배송중')?.checked")
    print("배송중 checked:", checked)

    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(5)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except: pass

    sample = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].slice(0,3).map(tr=>{
        const tds=[...tr.querySelectorAll('td')];
        return {orderId:(tds[1]?.innerText||'').trim(), status:(tds[9]?.innerText||'').trim(), tracking:(tds[4]?.innerText||'').replace(/\\D/g,'')};
    })""")
    print(json.dumps(sample, ensure_ascii=False, indent=2))

    # overlap with plan first item
    plan_oid = "10101720039820"
    found = page.evaluate("(oid)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid))", plan_oid)
    print("plan order found:", found)
