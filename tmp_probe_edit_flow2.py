# -*- coding: utf-8 -*-
"""Probe edit flow for 선택 송장수정 modal after navigating to correct page."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OUT = Path(__file__).parent / "tmp_edit_flow_probe2.json"
TARGET_ORDER = "6101700515777"


def click_btn_text(page, text: str) -> bool:
    return page.evaluate(
        """(text) => {
        const btn = [...document.querySelectorAll('button')]
          .find(b => (b.innerText||'').trim() === text);
        if (btn && !btn.disabled) { btn.click(); return true; }
        return false;
    }""",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # navigate fresh
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)

        # select 배송지시 tab
        page.evaluate(
            """() => {
            const tab = [...document.querySelectorAll('a,button,li,span,div')]
              .find(n => (n.innerText||'').trim() === '배송지시');
            if (tab) tab.click();
        }"""
        )
        time.sleep(1)
        click_btn_text(page, "검색")
        time.sleep(3)

        # set 50 per page
        try:
            page.evaluate(
                """() => {
                const sel = [...document.querySelectorAll('select')]
                  .find(s => [...s.options].some(o => o.text.includes('개씩 보기')));
                if (sel) sel.value = '50';
            }"""
            )
            page.select_option("select", "50")
            time.sleep(2)
        except Exception:
            pass

        # scroll to find and click row checkbox - may need pagination
        found = False
        for attempt in range(20):
            result = page.evaluate(
                """(orderId) => {
                const rows = [...document.querySelectorAll('table tbody tr')];
                const row = rows.find(tr => (tr.innerText||'').includes(orderId));
                if (!row) return {found: false, count: rows.length};
                const cb = row.querySelector('input[type=checkbox]');
                if (!cb) return {found: false, error: 'no cb'};
                cb.click();
                return {found: true, checked: cb.checked};
            }""",
                TARGET_ORDER,
            )
            print(f"attempt {attempt}: {result}")
            if result.get("found"):
                found = True
                break
            # try load more
            more = page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').trim() === '더 불러오기');
                if (btn && !btn.disabled) { btn.click(); return true; }
                return false;
            }"""
            )
            if not more:
                print("no more pages")
                break
            time.sleep(2)

        if not found:
            print("ERROR: row not found")
            return

        time.sleep(0.5)
        click_btn_text(page, "선택 송장수정")
        time.sleep(3)

        info = page.evaluate(
            """() => ({
            url: location.href,
            modals: [...document.querySelectorAll('.modal, [class*=modal], [role=dialog], [class*=popup], [class*=dialog]')]
              .filter(el => el.offsetParent !== null)
              .map(el => ({
                cls: (el.className||'').slice(0,80),
                text: (el.innerText||'').slice(0,2000),
                inputs: [...el.querySelectorAll('input,select,textarea')].map(i=>({tag:i.tagName,v:i.value,ph:i.placeholder,type:i.type,cls:(i.className||'').slice(0,60)})),
                buttons: [...el.querySelectorAll('button')].map(b=>(b.innerText||'').trim()).filter(Boolean),
              })),
            body_btns: [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent !== null)
              .map(b => (b.innerText||'').trim()).filter(t=>t&&t.length<40),
        })"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)
        print("modals:", len(info["modals"]))
        for m in info["modals"]:
            print(" modal cls:", m["cls"][:60])
            print(" modal btns:", m["buttons"])
            print(" modal inputs:", [(i["tag"],i["v"],i["ph"],i["cls"][:40]) for i in m["inputs"]])
            print(" modal text:", m["text"][:400])


if __name__ == "__main__":
    main()
