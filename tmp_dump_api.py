# -*- coding: utf-8 -*-
"""Dump one API search response item structure."""
import json
import time
from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
sample = []


def on_resp(resp):
    if "/delivery/management/dashboard/search" not in resp.url:
        return
    try:
        data = resp.json()
        sample.append(data)
    except Exception:
        pass


with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    page = browser.contexts[0].pages[0]
    page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", timeout=120000)
    time.sleep(4)
    page.on("response", on_resp)
    page.evaluate("() => { document.querySelector('#radio-status-배송지시')?.click(); }")
    page.evaluate("() => { const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색'); if(b)b.click(); }")
    time.sleep(5)
    page.remove_listener("response", on_resp)

if sample:
    data = sample[0]
    print("top keys:", list(data.keys()) if isinstance(data, dict) else type(data))
    content = data.get("content") or data.get("data") or data.get("result") or []
    if content:
        item = content[0]
        print("item keys:", list(item.keys()))
        print(json.dumps(item, ensure_ascii=False, indent=2)[:3000])
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2)[:3000])
