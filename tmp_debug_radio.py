# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    time.sleep(0.5)

    # try playwright click on radio label
    radio = page.locator("#radio-status-배송중")
    print("exists", radio.count())
    radio.click(force=True)
    time.sleep(0.5)

    checked = page.evaluate("""()=>[...document.querySelectorAll('[id^=radio-status-]')].map(r=>({id:r.id,checked:r.checked}))""")
    print("radios after click:", json.dumps(checked, ensure_ascii=False))

    page.locator("button").filter(has_text="검색").last.click()
    time.sleep(5)

    statuses = page.evaluate("""()=>{const s=new Set();[...document.querySelectorAll('table tbody tr')].forEach(tr=>{const tds=[...tr.querySelectorAll('td')];if(tds[9])s.add((tds[9].innerText||'').trim().split('\\n')[0]);});return[...s];}""")
    count = page.evaluate("()=>[...document.querySelectorAll('table tbody tr')].filter(tr=>tr.querySelectorAll('td').length>=12).length")
    print("rows", count, "statuses", statuses)
