# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

NAME = "이다훈"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송지시');if(r)r.click();}")
    # set search type to 수취인명
    page.evaluate("""() => {
        const sel = [...document.querySelectorAll('select')].find(s => [...s.options].some(o => (o.text||'').includes('수취인')));
        if (sel) { sel.value = [...sel.options].find(o=>(o.text||'').includes('수취인')).value; sel.dispatchEvent(new Event('change',{bubbles:true})); }
    }""")
    time.sleep(0.5)
    # fill detail search input (near the select)
    page.evaluate("""(name) => {
        const inputs = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent && !i.placeholder.includes('검색어'));
        const inp = inputs.find(i => i.closest('form') || i.closest('[class*=filter]')) || inputs[inputs.length-1];
        if (inp) { inp.value = name; inp.dispatchEvent(new Event('input',{bubbles:true})); }
    }""", NAME)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(4)
    rows = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].map(tr=>{
        const tds=[...tr.querySelectorAll('td')];
        return {orderId:(tds[1]?.innerText||'').trim(), recipient:(tds[7]?.innerText||'').split('\\n')[0], tracking:(tds[4]?.innerText||'').replace(/\\D/g,'')};
    }).filter(r=>r.orderId)""")
    print(json.dumps(rows, ensure_ascii=False, indent=2))
