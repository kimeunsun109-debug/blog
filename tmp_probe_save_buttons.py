# -*- coding: utf-8
import time
from playwright.sync_api import sync_playwright

ORDER = "22101721981518"
NEW = "462872830766"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

def click_btn(page, t):
    return page.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}", t)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(5)
    click_btn(page, "지난 30일")
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송지시")
    click_btn(page, "검색"); time.sleep(4)
    for _ in range(20):
        if page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", ORDER): break
        click_btn(page, "더 불러오기"); time.sleep(2)

    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));row?.querySelector('input[type=checkbox]')?.click();}""", ORDER)
    time.sleep(0.5)
    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));row?.querySelectorAll('td')[4]?.querySelector('i.wing-web-component')?.click();}""", ORDER)
    time.sleep(1)
    row = page.locator("table tbody tr").filter(has_text=ORDER).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    inp.click(force=True); inp.fill(NEW); inp.press("Tab")
    time.sleep(0.5)

    btns = page.evaluate("""()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>({
        text:(b.innerText||'').trim(), disabled:b.disabled
    })).filter(b=>b.text.includes('송장')||b.text.includes('수정'))""")
    print("buttons:", btns)
    for name in ["선택 송장수정", "송장번호 수정", "선택 송장수정 "]:
        print(name, click_btn(page, name))
