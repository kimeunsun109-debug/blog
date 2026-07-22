# -*- coding: utf-8 -*-
"""Step through 선택 송장수정 carefully: check → click → find modal."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_edit_modal_probe.json"
TARGET_ORDER = "6101700515777"


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        """(t) => {
        const btn = [...document.querySelectorAll('button')]
          .find(b => !b.disabled && (b.innerText||'').trim() === t);
        if (btn) { btn.click(); return true; }
        return false;
    }""",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # scroll page to find target row
        found = page.evaluate(
            """(id) => {
            const row = [...document.querySelectorAll('table tbody tr')]
              .find(tr => (tr.innerText||'').includes(id));
            if (!row) return false;
            const cb = row.querySelector('input[type=checkbox]');
            if (!cb) return false;
            row.scrollIntoView();
            cb.checked = false;
            cb.dispatchEvent(new Event('change', {bubbles:true}));
            cb.click();
            return {checked: cb.checked};
        }""",
            TARGET_ORDER,
        )
        print("checkbox click:", found)
        time.sleep(1)

        # check selected count
        sel_count = page.evaluate(
            """() => (document.body.innerText.match(/(\\d+)\\s*선택됨/) || [])[1]"""
        )
        print("selected count:", sel_count)

        # all visible buttons
        btns = page.evaluate(
            """() => [...document.querySelectorAll('button')]
            .filter(b => b.offsetParent !== null && !b.disabled)
            .map(b => (b.innerText||'').trim())
            .filter(t => t && t.length < 40)"""
        )
        print("buttons:", btns)

        # click 선택 송장수정
        ok = click_btn(page, "선택 송장수정")
        print("clicked 선택 송장수정:", ok)
        time.sleep(3)

        info = page.evaluate(
            """() => {
            const visible = el => el.offsetWidth>0 && el.offsetHeight>0;
            const overlay = [...document.querySelectorAll('*')]
              .filter(el => {
                const s = getComputedStyle(el);
                return visible(el) && (
                  el.getAttribute('role') === 'dialog' ||
                  (s.position === 'fixed' && parseInt(s.zIndex||0) > 100) ||
                  (s.position === 'absolute' && parseInt(s.zIndex||0) > 100)
                );
              })
              .map(el => ({
                cls: (el.className||'').slice(0,100),
                role: el.getAttribute('role')||'',
                text: (el.innerText||'').slice(0,2000),
                inputs: [...el.querySelectorAll('input,select,textarea')].map(i=>({tag:i.tagName,v:i.value,ph:i.placeholder||'',type:i.type,cls:(i.className||'').slice(0,80)})),
                buttons: [...el.querySelectorAll('button')].map(b=>(b.innerText||'').trim()).filter(Boolean),
              }));
            return {
              overlay,
              visInputs: [...document.querySelectorAll('input[type=text]')]
                .filter(i=>visible(i))
                .map(i=>({v:i.value,ph:i.placeholder||'',cls:(i.className||'').slice(0,80)})),
              allBtns: [...document.querySelectorAll('button')]
                .filter(b=>visible(b))
                .map(b=>(b.innerText||'').trim()).filter(t=>t&&t.length<40),
            };
        }"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("overlay count:", len(info["overlay"]))
        for o in info["overlay"]:
            print("  cls:", o["cls"][:60], "role:", o["role"])
            print("  text:", o["text"][:500])
            print("  inputs:", [(i["tag"],i["v"],i["ph"],i["cls"][:50]) for i in o["inputs"]])
            print("  btns:", o["buttons"])
        print("visible text inputs:", info["visInputs"])
        print("all btns:", info["allBtns"])


if __name__ == "__main__":
    main()
