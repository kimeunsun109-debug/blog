# -*- coding: utf-8 -*-
"""Probe Coupang Wing delivery management page structure."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_delivery_probe.json"


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0] if browser.contexts else browser.new_context()
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)
        info = page.evaluate(
            """() => {
            const body = document.body.innerText || '';
            const tabs = [...document.querySelectorAll('button, a, [role=tab], .tab, li')]
              .map(el => (el.innerText||'').trim())
              .filter(t => t && t.length < 30 && /배송|지시|중|완료|출고/.test(t));
            const inputs = [...document.querySelectorAll('input, textarea, select')]
              .slice(0, 40)
              .map(el => ({
                tag: el.tagName,
                type: el.type || '',
                name: el.name || '',
                placeholder: el.placeholder || '',
                id: el.id || '',
                cls: (el.className||'').toString().slice(0,80),
              }));
            const tables = [...document.querySelectorAll('table')].map((t,i) => ({
              i,
              rows: t.querySelectorAll('tr').length,
              head: [...t.querySelectorAll('th')].map(th => th.innerText.trim()).slice(0,20),
            }));
            const btns = [...document.querySelectorAll('button')]
              .map(b => (b.innerText||'').trim())
              .filter(t => t && t.length < 40);
            return {
              url: location.href,
              title: document.title,
              bodySample: body.slice(0, 4000),
              tabs: [...new Set(tabs)].slice(0, 30),
              inputs,
              tables,
              btns: [...new Set(btns)].slice(0, 50),
            };
        }"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)
        print("url:", info.get("url"))
        print("tabs:", info.get("tabs"))
        print("tables:", info.get("tables"))
        page.close()
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
