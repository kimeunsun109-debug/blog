# -*- coding: utf-8 -*-
"""Debug pagination with radio filter and Playwright click."""
from __future__ import annotations

import time

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"


def main():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        page.get_by_role("button", name="초기화").click(timeout=5000)
        time.sleep(1)
        page.get_by_role("button", name="지난 30일").click(timeout=5000)
        time.sleep(0.5)

        # Use hidden radio for 배송지시
        page.evaluate("() => { const r = document.querySelector('#radio-status-배송지시'); if(r) r.click(); }")
        time.sleep(0.5)
        page.get_by_role("button", name="검색", exact=True).click(timeout=5000)
        time.sleep(4)

        status = page.evaluate(
            """() => ({
            checked: document.querySelector('#radio-status-배송지시')?.checked,
            rows: document.querySelectorAll('table tbody tr').length,
            sample: [...document.querySelectorAll('table tbody tr')].slice(0,3).map(tr=>(tr.querySelector('td:nth-child(10)')||{}).innerText||''),
        })"""
        )
        print("after radio filter:", status)

        # 50 per page via select
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(3)
        print("rows after 50/page:", page.evaluate("() => document.querySelectorAll('table tbody tr').length"))

        prev = 0
        for i in range(20):
            page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(0.5)
            btn = page.get_by_role("button", name="더 불러오기")
            if not btn.is_visible(timeout=2000):
                print(f"iter {i}: no more button")
                break
            if btn.is_disabled():
                print(f"iter {i}: button disabled")
                break
            c = page.evaluate("() => document.querySelectorAll('table tbody tr').length")
            print(f"iter {i}: rows={c} (delta={c-prev})")
            prev = c
            btn.scroll_into_view_if_needed()
            btn.click()
            time.sleep(3)

        ids = page.evaluate(
            """() => [...document.querySelectorAll('table tbody tr')]
              .map(tr => {
                const tds = [...tr.querySelectorAll('td')];
                if (tds.length < 10) return null;
                const status = (tds[9]?.innerText||'').trim();
                return {id: (tds[1]?.innerText||'').trim(), status};
              }).filter(Boolean)"""
        )
        print("valid data rows:", len(ids))
        statuses = {}
        for x in ids:
            statuses[x["status"]] = statuses.get(x["status"], 0) + 1
        print("status breakdown:", statuses)


if __name__ == "__main__":
    main()
