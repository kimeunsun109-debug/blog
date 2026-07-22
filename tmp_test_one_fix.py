# -*- coding: utf-8
"""Fix one tracking number: checkbox -> edit icon -> input -> 선택 송장수정."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGET_ORDER = "6101700515777"
NEW_TRACKING = "462872830652"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def find_row(page, order_id: str) -> bool:
    return page.evaluate(
        """(oid) => {
        const rows = [...document.querySelectorAll('table tbody tr')];
        return rows.some(tr => (tr.innerText||'').includes(oid));
    }""",
        order_id,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)
        click_btn(page, "지난 30일")
        time.sleep(0.3)
        page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송지시")
        time.sleep(0.3)
        click_btn(page, "검색")
        time.sleep(4)

        for _ in range(20):
            if find_row(page, TARGET_ORDER):
                break
            if not click_btn(page, "더 불러오기"):
                break
            time.sleep(2)

        if not find_row(page, TARGET_ORDER):
            print("ERROR: order not found")
            return

        # Step 1: check checkbox
        page.evaluate(
            """(oid) => {
            const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
            const cb = row.querySelector('input[type=checkbox]');
            if (!cb.checked) cb.click();
        }""",
            TARGET_ORDER,
        )
        time.sleep(0.5)
        print("checkbox checked")

        # Step 2: click edit icon on tracking cell
        page.evaluate(
            """(oid) => {
            const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
            const td = [...row.querySelectorAll('td')][4];
            const icon = td.querySelector('i.wing-web-component');
            if (icon) icon.click();
        }""",
            TARGET_ORDER,
        )
        time.sleep(1)
        print("edit icon clicked")

        # Step 3: fill tracking in row input
        page.evaluate(
            """(args) => {
            const [oid, tracking] = args;
            const row = [...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
            const inp = row.querySelector('td input[type=text]');
            if (!inp) return false;
            inp.focus();
            inp.value = tracking;
            inp.dispatchEvent(new Event('input', {bubbles: true}));
            inp.dispatchEvent(new Event('change', {bubbles: true}));
            inp.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true}));
            return true;
        }""",
            [TARGET_ORDER, NEW_TRACKING],
        )
        time.sleep(1)
        print("tracking filled:", NEW_TRACKING)

        # Step 4: click 선택 송장수정
        ok = click_btn(page, "선택 송장수정")
        print("선택 송장수정 clicked:", ok)
        time.sleep(4)

        result = page.evaluate(
            """() => {
            const overlays = [...document.querySelectorAll('*')]
              .filter(el=>{
                const s=getComputedStyle(el);
                return el.offsetParent && (el.getAttribute('role')==='dialog'||(s.position==='fixed'&&parseInt(s.zIndex||0)>200));
              })
              .map(el=>(el.innerText||'').slice(0,2000))
              .filter(t=>t.includes('성공')||t.includes('실패')||t.includes('선택물품')||t.includes('변경')||t.includes('불가'));
            const tracking = [...document.querySelectorAll('table tbody tr')]
              .find(tr=>(tr.innerText||'').includes('6101700515777'));
            const td4 = tracking ? [...tracking.querySelectorAll('td')][4]?.innerText?.replace(/\\D/g,'') : null;
            return {overlays, currentTracking: td4};
        }"""
        )
        print("result overlays:", result["overlays"])
        print("current tracking on page:", result["currentTracking"])


if __name__ == "__main__":
    main()
