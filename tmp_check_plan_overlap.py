# -*- coding: utf-8 -*-
import json, time
from playwright.sync_api import sync_playwright

def click_btn(page, text):
    return page.evaluate(
        "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}",
        text,
    )

plan = json.loads(open(r"c:\Users\user\OneDrive\Desktop\blog\tmp_tracking_fix_plan.json", encoding="utf-8").read())
plan_ids = {p["orderId"] for p in plan["items"]}

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", wait_until="domcontentloaded", timeout=120000)
    time.sleep(5)
    click_btn(page, "초기화")
    time.sleep(0.8)
    click_btn(page, "지난 30일")
    time.sleep(0.3)
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송중")
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(4)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass

    found = set()
    total_rows = 0
    for i in range(20):
        rows = page.evaluate(
            """()=>[...document.querySelectorAll('table tbody tr')].map(tr=>{
                const tds=[...tr.querySelectorAll('td')];
                if(tds.length<12) return null;
                return (tds[1]?.innerText||'').trim();
            }).filter(x=>x&&/\\d{10,}/.test(x))"""
        )
        total_rows += len(rows)
        found.update(r for r in rows if r in plan_ids)
        if not click_btn(page, "더 불러오기"):
            break
        time.sleep(2)

    print(f"pages scanned rows~{total_rows}, plan overlap={len(found)}/{len(plan_ids)}")
    print("sample", list(found)[:8])
