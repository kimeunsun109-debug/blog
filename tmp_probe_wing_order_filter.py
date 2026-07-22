# -*- coding: utf-8 -*-
"""Probe Wing order-id search UI."""
import json, time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    info = page.evaluate("""() => {
        const selects = [...document.querySelectorAll('select')].filter(s => s.offsetParent);
        const detail = selects.find(s => [...s.options].some(o => (o.text||'').includes('주문번호')));
        const inputs = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent && !i.placeholder.includes('검색어'));
        return {
            detailSelect: detail ? [...detail.options].map(o => o.text) : [],
            detailVisible: !!detail?.offsetParent,
            textInputs: inputs.map(i => ({ph: i.placeholder, cls: (i.className||'').slice(0,40), parent: (i.parentElement?.innerText||'').slice(0,60)}))
        };
    }""")
    print(json.dumps(info, ensure_ascii=False, indent=2))
