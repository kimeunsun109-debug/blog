# -*- coding: utf-8 -*-
"""Probe 배송지시 UI: checkbox, tracking input, 송장번호 수정 button."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OUT = Path(__file__).parent / "tmp_invoice_edit_ui.json"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t|| (b.innerText||'').trim().startsWith(t)); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)
        click_btn(page, "지난 30일")
        time.sleep(0.5)
        page.evaluate(
            "(s) => { const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s); if(t)t.click(); }",
            "배송지시",
        )
        time.sleep(0.5)
        click_btn(page, "검색")
        time.sleep(4)

        # List top action buttons
        btns = page.evaluate(
            """() => [...document.querySelectorAll('button,a')]
              .filter(b=>b.offsetParent)
              .map(b=>({tag:b.tagName,text:(b.innerText||'').trim().slice(0,40),cls:(b.className||'').slice(0,80),disabled:b.disabled}))
              .filter(b=>b.text && (b.text.includes('송장')||b.text.includes('수정')||b.text.includes('선택')))"""
        )
        print("invoice-related btns:", btns)

        # Check first row checkbox
        before = page.evaluate(
            """() => {
            const row = document.querySelector('table tbody tr');
            if (!row) return null;
            const tds = [...row.querySelectorAll('td')];
            const trackingTd = tds[4];
            return {
              recipient: (tds[7]?.innerText||'').split('\\n')[0],
              trackingText: trackingTd?.innerText?.trim(),
              trackingHtml: trackingTd?.innerHTML?.slice(0,800),
              inputsBefore: [...row.querySelectorAll('input')].map(i=>({type:i.type,v:i.value,ph:i.placeholder})),
            };
        }"""
        )
        print("before check:", before)

        page.evaluate(
            "() => { const cb = document.querySelector('table tbody tr input[type=checkbox]'); if(cb){cb.click();} }"
        )
        time.sleep(1)

        after = page.evaluate(
            """() => {
            const row = document.querySelector('table tbody tr');
            const tds = [...row.querySelectorAll('td')];
            const trackingTd = tds[4];
            const allInputs = [...document.querySelectorAll('input[type=text]')]
              .filter(i=>i.offsetParent)
              .map(i=>({v:i.value,ph:i.placeholder,cls:(i.className||'').slice(0,60)}));
            return {
              trackingText: trackingTd?.innerText?.trim(),
              trackingHtml: trackingTd?.innerHTML?.slice(0,800),
              rowInputs: [...row.querySelectorAll('input')].map(i=>({type:i.type,v:i.value,ph:i.placeholder,cls:(i.className||'').slice(0,60)})),
              visibleTextInputs: allInputs,
              selectedCount: (document.body.innerText.match(/(\\d+)\\s*선택됨/)||[])[1],
              actionBtns: [...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>(b.innerText||'').trim()).filter(t=>t.includes('송장')||t.includes('수정')),
            };
        }"""
        )
        print("after check:", json.dumps(after, ensure_ascii=False, indent=2))

        OUT.write_text(json.dumps({"btns": btns, "before": before, "after": after}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
