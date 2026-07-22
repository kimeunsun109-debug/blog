# -*- coding: utf-8 -*-
"""Probe Hanjin search result table structure."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_hanjin_table_probe.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = next((pg for pg in ctx.pages if "hanjin.com" in pg.url), ctx.pages[0])

        info = page.evaluate(
            """() => {
            const tables = [...document.querySelectorAll('.el-table, table')].map((t,i)=>({
                i, tag: t.tagName, cls: (t.className||'').slice(0,80),
                rows: [...t.querySelectorAll('tr, .el-table__row')].slice(0,5).map(r=>({
                    cells: [...r.querySelectorAll('td, th, .cell')].map(c=>(c.innerText||'').trim().slice(0,40))
                }))
            }));
            const bodyText = document.body.innerText;
            const idx = bodyText.indexOf('Total');
            return {
                tables,
                totalSnippet: bodyText.slice(Math.max(0,idx-20), idx+400),
                allRows: [...document.querySelectorAll('.el-table__body tr, .el-table__body-wrapper tr, tbody tr')]
                    .map(r=>[...r.querySelectorAll('td, .cell')].map(c=>(c.innerText||'').trim()))
            };
        }"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("rows:", len(info.get("allRows", [])))
        for r in info.get("allRows", [])[:5]:
            print(r)


if __name__ == "__main__":
    main()
