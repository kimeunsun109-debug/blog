# -*- coding: utf-8 -*-
"""Probe Hanjin track page via existing Chrome CDP."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://focus.hanjin.com/track/customertrack"
OUT = Path(__file__).parent / "tmp_hanjin_probe.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        time.sleep(4)

        info = page.evaluate(
            """() => ({
            title: document.title,
            inputs: [...document.querySelectorAll('input, select, textarea')].map(i=>({
                tag: i.tagName, type: i.type||'', name: i.name||'', id: i.id||'',
                placeholder: i.placeholder||'', cls: (i.className||'').slice(0,80),
            })),
            btns: [...document.querySelectorAll('button, a, input[type=submit], input[type=button]')]
              .filter(b=>b.offsetParent)
              .map(b=>({tag:b.tagName, text:(b.innerText||b.value||'').trim().slice(0,40)}))
              .filter(b=>b.text),
            body: document.body.innerText.slice(0,3000),
        })"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(info, ensure_ascii=False, indent=2)[:4000])
        page.close()


if __name__ == "__main__":
    main()
