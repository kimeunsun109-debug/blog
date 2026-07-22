# -*- coding: utf-8 -*-
"""Probe direct inline tracking edit on a single row."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_inline_edit_probe.json"
TARGET_ORDER = "6101700515777"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # check what's currently on screen
        body_text = page.evaluate("() => document.body.innerText.slice(0,1000)")
        print("page:", body_text[:200])

        # find the exact row and inspect its cells
        info = page.evaluate(
            """(orderId) => {
            const rows = [...document.querySelectorAll('table tbody tr')];
            const row = rows.find(tr => (tr.innerText||'').includes(orderId));
            if (!row) return {error: 'not found', count: rows.length};
            const tds = [...row.querySelectorAll('td')];
            return {
              texts: tds.map(td => (td.innerText||'').slice(0,100)),
              selects: [...row.querySelectorAll('select')].map(s => ({
                v: s.value,
                text: s.options[s.selectedIndex]?.text,
                optCount: s.options.length,
                name: s.name,
                cls: (s.className||'').slice(0,60),
                idx: [...row.querySelectorAll('select')].indexOf(s),
              })),
              trackingInputs: [...row.querySelectorAll('input')].map(i => ({
                type: i.type,
                v: i.value,
                ph: i.placeholder,
                cls: (i.className||'').slice(0,60),
              })),
              htmlRow: row.outerHTML.slice(0, 3000),
            };
        }""",
            TARGET_ORDER,
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("row texts (cells):", info.get("texts", "err"))
        print("selects:", info.get("selects", "err"))
        print("inputs:", info.get("trackingInputs", "err"))


if __name__ == "__main__":
    main()
