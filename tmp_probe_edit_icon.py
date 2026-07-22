# -*- coding: utf-8 -*-
"""Probe edit icon on tracking cell - fixed selectors."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # Ensure on 배송지시 tab
        if "delivery/management" not in page.url:
            page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", timeout=120000)
            time.sleep(5)

        r1 = page.evaluate(
            """() => {
            const row = document.querySelector('table tbody tr');
            const td = [...row.querySelectorAll('td')][4];
            const icon = td?.querySelector('i.wing-web-component');
            if (icon) { icon.click(); return {clicked: 'icon'}; }
            const span = td?.querySelector('.inline-field-value');
            if (span) { span.click(); return {clicked: 'span', text: span.innerText}; }
            return {error: 'no target'};
        }"""
        )
        print("1) edit click:", r1)
        time.sleep(2)

        state1 = page.evaluate(
            """() => ({
            inputs: [...document.querySelectorAll('input')].filter(i=>i.offsetParent&&i.type!=='checkbox'&&i.type!=='radio'&&i.type!=='file')
              .map(i=>({type:i.type,v:i.value,ph:i.placeholder,cls:(i.className||'').slice(0,80)})),
            td4html: document.querySelector('table tbody tr td:nth-child(5)')?.innerHTML?.slice(0,600),
            modal: [...document.querySelectorAll('[role=dialog]')].filter(el=>el.offsetParent).map(el=>(el.innerText||'').slice(0,800)),
        })"""
        )
        print("   inputs:", state1["inputs"])
        print("   td4:", state1["td4html"][:300] if state1["td4html"] else None)
        print("   modal:", state1["modal"])

        # Try typing if input appeared in row
        if state1["inputs"]:
            page.evaluate(
                """() => {
                const inp = [...document.querySelectorAll('input')].find(i=>i.offsetParent&&i.type!=='checkbox'&&i.type!=='radio'&&i.type!=='file');
                if (inp) { inp.value='999999999999'; inp.dispatchEvent(new Event('input',{bubbles:true})); inp.dispatchEvent(new Event('change',{bubbles:true})); }
            }"""
            )
            time.sleep(1)
            print("   typed test value")

        # Test: check row + click 선택 송장수정
        page.keyboard.press("Escape")
        time.sleep(0.5)
        page.evaluate("() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }")
        time.sleep(0.5)

        page.evaluate("() => { const cb=document.querySelector('table tbody tr input[type=checkbox]'); if(cb&&!cb.checked) cb.click(); }")
        time.sleep(0.5)

        # Before clicking 선택 송장수정 - maybe we need to click edit on checked row
        r_edit2 = page.evaluate(
            """() => {
            const row = document.querySelector('table tbody tr');
            const td = [...row.querySelectorAll('td')][4];
            const icon = td?.querySelector('i.wing-web-component');
            if (icon) { icon.click(); return true; }
            return false;
        }"""
        )
        print("2) edit after checkbox:", r_edit2)
        time.sleep(2)

        state2 = page.evaluate(
            """() => ({
            inputs: [...document.querySelectorAll('input')].filter(i=>i.offsetParent&&i.type!=='checkbox'&&i.type!=='radio'&&i.type!=='file')
              .map(i=>({type:i.type,v:i.value,ph:i.placeholder})),
            td4html: document.querySelector('table tbody tr td:nth-child(5)')?.innerHTML?.slice(0,800),
        })"""
        )
        print("   inputs after check+edit:", state2["inputs"])
        print("   td4 html:", state2["td4html"][:400] if state2["td4html"] else None)


if __name__ == "__main__":
    main()
