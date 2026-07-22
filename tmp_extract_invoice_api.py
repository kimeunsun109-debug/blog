# -*- coding: utf-8 -*-
"""Extract saveInvoiceNumber / apply invoice request shapes from Wing JS."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).resolve().parent / "tmp_invoice_api_shapes.json"


def main():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        src = page.evaluate(
            """async () => {
              const s=[...document.querySelectorAll('script[src]')].map(x=>x.src).find(u=>u.includes('deliveryManagement'));
              if(!s) return null;
              return {url:s, text: await (await fetch(s,{credentials:'include'})).text()};
            }"""
        )
        if not src:
            print("no js")
            return
        text = src["text"]
        print("js len", len(text), src["url"][-80:])

        patterns = [
            r"saveInvoiceNumber.{0,400}",
            r"apply/add-invoice.{0,400}",
            r"applyInvoices.{0,500}",
            r"applySingleOrderNormalInvoices.{0,800}",
            r"validateApplyInvoices.{0,500}",
            r"/update/apply[^\"'`]{0,80}",
        ]
        extracts = {}
        for pat in patterns:
            ms = re.findall(pat, text)
            extracts[pat] = ms[:5]

        # find function bodies around saveInvoiceNumber URL string
        idx = text.find("saveInvoiceNumber")
        snippets = []
        while idx != -1 and len(snippets) < 8:
            snippets.append(text[max(0, idx - 200) : idx + 500])
            idx = text.find("saveInvoiceNumber", idx + 1)

        idx2 = text.find("apply/add-invoice")
        snippets2 = []
        while idx2 != -1 and len(snippets2) < 8:
            snippets2.append(text[max(0, idx2 - 300) : idx2 + 600])
            idx2 = text.find("apply/add-invoice", idx2 + 1)

        # Also search for POST methods near invoice
        postish = re.findall(r".{0,120}(saveInvoiceNumber|apply/add-invoice|applyInvoices).{0,200}", text)
        OUT.write_text(
            json.dumps(
                {
                    "url": src["url"],
                    "extracts": {k: v for k, v in extracts.items()},
                    "snippets_save": snippets,
                    "snippets_apply": snippets2,
                    "postish": postish[:20],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print("wrote", OUT)
        for i, s in enumerate(snippets[:3]):
            print(f"\n=== save snippet {i} ===\n{s}\n")
        for i, s in enumerate(snippets2[:3]):
            print(f"\n=== apply snippet {i} ===\n{s}\n")


if __name__ == "__main__":
    main()
