# -*- coding: utf-8
"""Debug single fix with modal capture."""
import time
from playwright.sync_api import sync_playwright

ORDER = "28101716417394"  # 김유경
NEW = "462872830346"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

def click_btn(page, t):
    return page.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}", t)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(5)
    click_btn(page, "초기화"); time.sleep(0.8)
    click_btn(page, "지난 30일")
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송중")
    click_btn(page, "검색"); time.sleep(4)
    try: page.locator("select").filter(has_text="개씩 보기").first.select_option("50"); time.sleep(2)
    except: pass

    for _ in range(15):
        if page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", ORDER):
            break
        click_btn(page, "더 불러오기"); time.sleep(2)

    page.evaluate("()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}")
    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const cb=row?.querySelector('input[type=checkbox]');if(cb&&!cb.checked)cb.click();}""", ORDER)
    time.sleep(0.3)
    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));const icon=[...row.querySelectorAll('td')][4]?.querySelector('i.wing-web-component');if(icon)icon.click();}""", ORDER)
    time.sleep(0.8)
    page.evaluate("""(args)=>{const [oid,tr]=args;const row=[...document.querySelectorAll('table tbody tr')].find(r=>(r.innerText||'').includes(oid));const inp=row?.querySelector('td input[type=text]');if(inp){inp.value=tr;inp.dispatchEvent(new Event('input',{bubbles:true}));}}""", [ORDER, NEW])
    time.sleep(0.5)
    click_btn(page, "선택 송장수정")
    time.sleep(4)

    modal = page.evaluate("""()=>{
        const dialogs=[...document.querySelectorAll('[role=dialog], .wing-web-component[data-wuic-props*=modal]')].filter(el=>el.offsetParent);
        return dialogs.map(el=>(el.innerText||'').trim()).filter(t=>t.length>0);
    }""")
    print("MODAL:", modal)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['확인','닫기','취소'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(1)
    cur = page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));return row?.querySelector('.inline-field-value')?.innerText.replace(/\\D/g,'');}""", ORDER)
    print("DOM tracking:", cur)
