# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
        page = next(
            (pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url),
            b.contexts[0].pages[0],
        )
        text = page.evaluate(
            """async () => {
              const s=[...document.querySelectorAll('script[src]')].map(x=>x.src).find(u=>u.includes('deliveryManagement'));
              return await (await fetch(s,{credentials:'include'})).text();
            }"""
        )

    key = "NOT_ALLOW_INVOICE_NUMBER_RE_UPLOAD"
    idxs = []
    i = text.find(key)
    while i != -1 and len(idxs) < 10:
        idxs.append(i)
        i = text.find(key, i + 1)
    print("count", len(idxs))
    for n, idx in enumerate(idxs):
        print(f"\n=== {n} ===")
        print(text[max(0, idx - 400) : idx + 400])

    # Also find how UI calls modify for delivering - _updateInvoiceNumber
    for key2 in ["_updateInvoiceNumber", "APPLY_INVOICE_MODIFY", "isModify", "RE_UPLOAD"]:
        print("\n####", key2)
        i = text.find(key2)
        c = 0
        while i != -1 and c < 3:
            print(text[max(0, i - 200) : i + 500])
            print("---")
            i = text.find(key2, i + 1)
            c += 1


if __name__ == "__main__":
    main()
