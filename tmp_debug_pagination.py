# -*- coding: utf-8 -*-
"""Debug why only 9 rows load."""
from __future__ import annotations

import re
import time

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"


def btn(page, text):
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()===t); if(b){b.click();return !b.disabled;} return false; }",
        text,
    )


def row_count(page):
    return page.evaluate("() => document.querySelectorAll('table tbody tr').length")


def main():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        btn(page, "초기화")
        time.sleep(1)
        btn(page, "지난 30일")
        time.sleep(0.5)
        page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송지시")
        time.sleep(0.5)
        btn(page, "검색")
        time.sleep(4)

        body = page.evaluate("() => document.body.innerText")
        for label in ["배송지시", "배송중", "결제완료", "당일출고"]:
            m = re.search(rf"{label}\s*\n?\s*(\d+)", body)
            if m:
                print(f"{label}: {m.group(1)}")

        print("initial rows:", row_count(page))

        # 50 per page
        page.evaluate(
            "() => { const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>(o.text||'').includes('개씩'))); if(sel){sel.value='50';sel.dispatchEvent(new Event('change',{bubbles:true}));} }"
        )
        time.sleep(3)
        print("after 50/page:", row_count(page))

        for i in range(15):
            more_exists = page.evaluate(
                "() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기'); return b ? {visible: b.offsetParent!==null, disabled: b.disabled} : null; }"
            )
            c = row_count(page)
            print(f"iter {i}: rows={c}, more_btn={more_exists}")
            if not more_exists or more_exists.get("disabled"):
                break
            btn(page, "더 불러오기")
            time.sleep(3)

        print("final rows:", row_count(page))
        # show first/last order ids
        ids = page.evaluate(
            """() => [...document.querySelectorAll('table tbody tr')].map(tr=>(tr.querySelector('td:nth-child(2)')||{}).innerText||'').filter(Boolean)"""
        )
        print("order ids count:", len(ids))
        print("first 3:", ids[:3])
        print("last 3:", ids[-3:])


if __name__ == "__main__":
    main()
