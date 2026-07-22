# -*- coding: utf-8 -*-
"""Test Wing UI search by order ID."""
import json, time
from playwright.sync_api import sync_playwright

ORDER_ID = "28101715749859"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    page.evaluate("()=>{[...document.querySelectorAll('button')].filter(b=>['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}")
    time.sleep(0.5)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송중');if(r)r.click();}")

    ok = page.evaluate("""(oid) => {
        const sel = [...document.querySelectorAll('select')].find(s => [...s.options].some(o => (o.text||'').includes('주문번호')));
        if (!sel) return {error: 'no select'};
        const opt = [...sel.options].find(o => (o.text||'').includes('주문번호'));
        sel.value = opt.value;
        sel.dispatchEvent(new Event('change', {bubbles:true}));
        // find adjacent text input in same row/container
        let inp = null;
        let p = sel.parentElement;
        for (let i=0; i<8 && p; i++) {
            inp = p.querySelector('input[type=text]');
            if (inp) break;
            p = p.parentElement;
        }
        if (!inp) {
            const inputs = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent);
            inp = inputs.find(i => !i.placeholder.includes('검색어')) || inputs[0];
        }
        if (!inp) return {error: 'no input'};
        inp.focus();
        inp.value = oid;
        inp.dispatchEvent(new Event('input', {bubbles:true}));
        inp.dispatchEvent(new Event('change', {bubbles:true}));
        return {ok: true, selText: opt.text, inpVal: inp.value};
    }""", ORDER_ID)
    print("setup:", ok)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(4)
    rows = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].map(tr=>{
        const tds=[...tr.querySelectorAll('td')];
        if(tds.length<8) return null;
        const span=tds[4]?.querySelector('.inline-field-value');
        return {orderId:(tds[1]?.innerText||'').trim(), recipient:(tds[7]?.innerText||'').split('\\n')[0], tracking:span?span.innerText.replace(/\\D/g,''):''};
    }).filter(Boolean)""")
    print(json.dumps(rows, ensure_ascii=False, indent=2))
