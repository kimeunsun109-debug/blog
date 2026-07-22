# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import re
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

    # find base path variable near apply/invoice
    i = text.find('/apply/invoice?isModify=')
    print("context around apply/invoice:")
    print(text[i - 800 : i + 200])
    print("\n---\n")

    # search for management base URL assignments
    for pat in [
        r'u="/tenants/sfl-portal/[^"]+"',
        r"u='/tenants/sfl-portal/[^']+'",
        r'tenants/sfl-portal/delivery/management[^"\']*',
        r'validate/normal',
    ]:
        ms = re.findall(pat, text)
        print(pat, "->", list(dict.fromkeys(ms))[:15])


if __name__ == "__main__":
    main()
