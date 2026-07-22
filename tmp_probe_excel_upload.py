# -*- coding: utf-8 -*-
"""Probe the 엑셀 송장수정 upload flow to understand the expected format."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_excel_upload_probe.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # dismiss any open overlay/modal first
        page.evaluate(
            """() => {
            const btns = [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent && ['닫기','취소','확인'].includes((b.innerText||'').trim()));
            btns.forEach(b => b.click());
        }"""
        )
        time.sleep(1)

        # click 엑셀 송장수정 button
        ok = page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .find(b => (b.innerText||'').trim() === '엑셀 송장수정');
            if (btn) { btn.click(); return true; }
            return false;
        }"""
        )
        print("clicked 엑셀 송장수정:", ok)
        time.sleep(3)

        info = page.evaluate(
            """() => {
            const visible = el => el.offsetWidth>0 && el.offsetHeight>0;
            return {
              overlay: [...document.querySelectorAll('*')]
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
                  text: (el.innerText||'').slice(0,3000),
                  inputs: [...el.querySelectorAll('input,select,textarea')].map(i=>({
                    tag:i.tagName, v:i.value, ph:i.placeholder||'', type:i.type,
                    cls:(i.className||'').slice(0,80), accept:i.accept||''
                  })),
                  buttons: [...el.querySelectorAll('button')].map(b=>(b.innerText||'').trim()).filter(Boolean),
                  links: [...el.querySelectorAll('a')].map(a=>(a.innerText||'').trim() + ' -> ' + (a.href||'')).filter(Boolean),
                })),
            };
        }"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)
        print("overlays:", len(info["overlay"]))
        for o in info["overlay"]:
            if len(o["text"].strip()) > 30:
                print("  cls:", o["cls"][:60])
                print("  text:", o["text"][:600])
                print("  inputs:", o["inputs"])
                print("  btns:", o["buttons"])
                print("  links:", o["links"])


if __name__ == "__main__":
    main()
