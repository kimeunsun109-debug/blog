# -*- coding: utf-8 -*-
"""Probe Wing ORDER_ID UI search + inline edit path."""
from __future__ import annotations

import json
import time

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OID = "10101720039820"


def dismiss(page):
    try:
        page.evaluate(
            "()=>{[...document.querySelectorAll('button')].forEach(b=>{const t=(b.innerText||'').trim(); if(['닫기','취소','확인'].includes(t)) b.click();});}"
        )
    except Exception:
        pass


def click_btn(page, text: str) -> bool:
    return bool(
        page.evaluate(
            "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null || b.getClientRects().length).find(b=>(b.innerText||'').trim()===t && !b.disabled); if(b){b.click();return true;} return false;}",
            text,
        )
    )


def main():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)
        dismiss(page)
        click_btn(page, "초기화")
        time.sleep(1)
        dismiss(page)
        click_btn(page, "지난 30일")
        time.sleep(0.3)

        # Inspect detail filter controls
        info = page.evaluate(
            """() => {
              const sels=[...document.querySelectorAll('select')].map((s,idx)=>({
                idx,
                vis:!!(s.offsetParent||s.getClientRects().length),
                opts:[...s.options].slice(0,5).map(o=>({v:o.value,t:(o.text||'').trim()})),
                val:s.value,
                name:s.getAttribute('name')||'',
                id:s.id||'',
                cls:(s.className||'').toString().slice(0,80),
              }));
              const inputs=[...document.querySelectorAll('input')].filter(i=>{
                const t=(i.type||'text').toLowerCase();
                return ['text','search','tel','number'].includes(t) && (i.offsetParent||i.getClientRects().length);
              }).map((i,idx)=>({
                idx,
                type:i.type,
                placeholder:i.placeholder||'',
                value:i.value||'',
                name:i.name||'',
                id:i.id||'',
                cls:(i.className||'').toString().slice(0,80),
              }));
              return {sels, inputs};
            }"""
        )
        print("BEFORE DETAIL SET")
        print(json.dumps(info, ensure_ascii=False, indent=2)[:5000])

        # Set select to ORDER_ID / 주문번호
        set_sel = page.evaluate(
            """() => {
              const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>{
                const t=(o.text||'').trim();
                return t==='주문번호' || o.value==='ORDER_ID';
              }));
              if(!sel) return {ok:false, reason:'no_select'};
              const opt=[...sel.options].find(o=>(o.text||'').trim()==='주문번호' || o.value==='ORDER_ID');
              sel.value = opt.value;
              sel.dispatchEvent(new Event('input',{bubbles:true}));
              sel.dispatchEvent(new Event('change',{bubbles:true}));
              // Vue-friendly
              const native = Object.getOwnPropertyDescriptor(window.HTMLSelectElement.prototype,'value').set;
              native.call(sel, opt.value);
              sel.dispatchEvent(new Event('change',{bubbles:true}));
              return {ok:true, value:sel.value, text:opt.text};
            }"""
        )
        print("set_sel", set_sel)
        time.sleep(0.5)

        # Fill detail value
        filled = page.evaluate(
            """(oid) => {
              // prefer visible text inputs near the detail select
              const inputs=[...document.querySelectorAll('input')].filter(i=>{
                const t=(i.type||'text').toLowerCase();
                if(!['text','search','tel','number'].includes(t)) return false;
                return !!(i.offsetParent||i.getClientRects().length);
              });
              // usually the detail condition input is empty placeholder-ish
              let inp = inputs.find(i => (i.placeholder||'').includes('입력') || (i.placeholder||'').includes('검색') || !i.value);
              if(!inp && inputs.length) inp = inputs[inputs.length-1];
              if(!inp) return {ok:false, count:inputs.length, placeholders:inputs.map(i=>i.placeholder)};
              inp.focus();
              const native=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
              native.call(inp, oid);
              inp.dispatchEvent(new Event('input',{bubbles:true}));
              inp.dispatchEvent(new Event('change',{bubbles:true}));
              return {ok:true, placeholder:inp.placeholder, value:inp.value, count:inputs.length};
            }""",
            OID,
        )
        print("filled", filled)
        time.sleep(0.3)

        # Also try Playwright locator fill
        try:
            # click option via UI if custom dropdown
            page.get_by_text("주문번호", exact=True).first.click(timeout=2000)
            time.sleep(0.3)
        except Exception as e:
            print("click 주문번호 text:", type(e).__name__, str(e)[:120])

        click_btn(page, "검색")
        time.sleep(4)
        dismiss(page)

        after = page.evaluate(
            """(oid) => {
              const rows=[...document.querySelectorAll('table tbody tr')];
              const texts=rows.map(tr=>(tr.innerText||'').replace(/\\s+/g,' ').trim().slice(0,250));
              const bodyHas = (document.body.innerText||'').includes(oid);
              const sample=rows.slice(0,5).map(tr=>[...tr.querySelectorAll('td')].map((td,i)=>({i,t:(td.innerText||'').replace(/\\s+/g,' ').trim().slice(0,80)})));
              return {rowCount:rows.length, bodyHas, texts, sample};
            }""",
            OID,
        )
        print("AFTER SEARCH")
        print(json.dumps(after, ensure_ascii=False, indent=2)[:8000])

        # Try page size 50 + load more diagnostics
        page_size = page.evaluate(
            """() => {
              const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>(o.text||'').includes('개씩')));
              if(!sel) return {ok:false};
              const opt=[...sel.options].find(o=>(o.text||'').includes('50'));
              if(!opt) return {ok:false, opts:[...sel.options].map(o=>o.text)};
              const native=Object.getOwnPropertyDescriptor(window.HTMLSelectElement.prototype,'value').set;
              native.call(sel, opt.value);
              sel.dispatchEvent(new Event('change',{bubbles:true}));
              return {ok:true, value:sel.value, text:opt.text};
            }"""
        )
        print("page_size", page_size)


if __name__ == "__main__":
    main()
