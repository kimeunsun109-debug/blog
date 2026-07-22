# -*- coding: utf-8 -*-
"""Test Hanjin search by recipient name."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://focus.hanjin.com/track/customertrack"
OUT = Path(__file__).parent / "tmp_hanjin_search_test.json"
TEST_NAME = "김민서"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = next((pg for pg in ctx.pages if "hanjin.com" in pg.url), None)
        if not page:
            page = ctx.new_page()
            page.goto(URL, wait_until="domcontentloaded", timeout=60000)
            time.sleep(4)

        # Find labels and associated inputs for 받는 분
        fields = page.evaluate(
            """() => {
            const labels = [...document.querySelectorAll('label, span, div, th, td')]
              .filter(el => (el.innerText||'').trim() === '받는 분' || (el.innerText||'').includes('받는 분'));
            const inputs = [...document.querySelectorAll('.el-input__inner')].filter(i=>i.type==='text');
            return {
              labelCount: labels.length,
              labelParents: labels.slice(0,3).map(l=>(l.innerText||'').slice(0,30)),
              inputCount: inputs.length,
              inputPlaceholders: inputs.map(i=>i.placeholder||''),
            };
        }"""
        )
        print("fields:", fields)

        # Click 초기화 then set date range to today
        page.evaluate(
            "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화'); if(b)b.click(); }"
        )
        time.sleep(1)

        # Fill 받는 분 - typically one of the el-input__inner fields in the second row
        # From body order: 보내는분 fields first, then 받는분
        filled = page.evaluate(
            """(name) => {
            const inputs = [...document.querySelectorAll('.el-input__inner')].filter(i=>i.type==='text' && !i.placeholder.includes('운송장') && !i.placeholder.includes('일'));
            // indices: 0=sender?, try finding by nearby label '받는 분'
            const allLabels = [...document.querySelectorAll('*')];
            let target = null;
            for (const el of allLabels) {
                if ((el.innerText||'').trim() !== '받는 분') continue;
                let p = el.parentElement;
                for (let i=0; i<5 && p; i++) {
                    const inp = p.querySelector('.el-input__inner');
                    if (inp) { target = inp; break; }
                    p = p.parentElement;
                }
                if (target) break;
            }
            if (!target && inputs.length >= 6) target = inputs[5];
            if (!target) return {error: 'no input', count: inputs.length};
            target.value = name;
            target.dispatchEvent(new Event('input', {bubbles: true}));
            target.dispatchEvent(new Event('change', {bubbles: true}));
            return {ok: true, value: target.value};
        }""",
            TEST_NAME,
        )
        print("filled:", filled)

        # Set date to today (2026-07-20) - click date inputs if needed
        page.evaluate(
            """() => {
            const start = [...document.querySelectorAll('.el-range-input')].find(i=>i.placeholder==='시작일');
            const end = [...document.querySelectorAll('.el-range-input')].find(i=>i.placeholder==='종료일');
            if (start) { start.value='2026-07-20'; start.dispatchEvent(new Event('input',{bubbles:true})); }
            if (end) { end.value='2026-07-20'; end.dispatchEvent(new Event('input',{bubbles:true})); }
        }"""
        )
        time.sleep(0.5)

        # Click 검색 (the one in form area, not top nav)
        page.evaluate(
            """() => {
            const btns = [...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='검색');
            const formBtn = btns.find(b => b.closest('.el-form') || b.closest('[class*=form]')) || btns[btns.length-1];
            if (formBtn) formBtn.click();
        }"""
        )
        time.sleep(4)

        result = page.evaluate(
            """() => {
            const table = document.querySelector('table');
            const rows = table ? [...table.querySelectorAll('tbody tr')].map(tr=>{
                const tds = [...tr.querySelectorAll('td')].map(td=>(td.innerText||'').trim());
                return tds;
            }) : [];
            return {
                total: (document.body.innerText.match(/Total\\s*\\n?\\s*(\\d+)/)||[])[1],
                rows: rows.slice(0,10),
                body: document.body.innerText.slice(1000,2500),
            };
        }"""
        )
        OUT.write_text(json.dumps({"filled": filled, "result": result}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("total:", result.get("total"))
        for row in result.get("rows", []):
            print(" ", row)


if __name__ == "__main__":
    main()
