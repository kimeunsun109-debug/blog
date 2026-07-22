# -*- coding: utf-8
import time
from playwright.sync_api import sync_playwright

def click_btn(page, t):
    return page.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}", t)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", wait_until="domcontentloaded", timeout=120000)
    time.sleep(4)
    click_btn(page, "지난 30일")
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송중")
    click_btn(page, "검색"); time.sleep(4)
    info = page.evaluate("""()=>{
        const tr=[...document.querySelectorAll('table tbody tr')].find(r=>r.querySelectorAll('td').length>=12);
        const tds=tr?[...tr.querySelectorAll('td')]:[];
        const td4=tds[4];
        return {
            trackingText:(td4?.innerText||'').slice(0,40),
            hasEditIcon:!!td4?.querySelector('i.wing-web-component'),
            hasInput:!!td4?.querySelector('input')
        };
    }""")
    print(info)
