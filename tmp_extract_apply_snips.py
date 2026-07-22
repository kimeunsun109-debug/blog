# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = Path(__file__).resolve().parent / "tmp_invoice_apply_snips.json"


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

    keys = [
        "applyInvoices",
        "validateApplyInvoices",
        "/apply/invoice",
        "applySingleOrderNormalInvoices",
        "selectedInvoice",
        "updateInvoice",
        "modifyInvoice",
        "선택 송장",
    ]
    out = {}
    for k in keys:
        idxs = []
        i = text.find(k)
        while i != -1 and len(idxs) < 4:
            idxs.append(i)
            i = text.find(k, i + 1)
        out[k] = [text[max(0, i - 250) : i + 800] for i in idxs]

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    for k, snips in out.items():
        print("====", k, "count", len(snips))
        if snips:
            print(snips[0][:1000])
            print()


if __name__ == "__main__":
    main()
