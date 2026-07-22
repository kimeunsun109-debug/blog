# -*- coding: utf-8 -*-
"""Probe: reveal search conditions, map API fields, try invoice update API."""
from __future__ import annotations

import json
import time
from datetime import date, timedelta

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OID = "10101720039820"


def dismiss(page):
    try:
        page.evaluate(
            "()=>{[...document.querySelectorAll('button')].forEach(b=>{const t=(b.innerText||'').trim(); if(['닫기','취소','확인'].includes(t)) b.click();});}"
        )
    except Exception:
        pass


def click_btn(page, text: str) -> bool:
    return bool(
        page.evaluate(
            "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null || b.getClientRects().length).find(b=>(b.innerText||'').trim()===t && !b.disabled); if(b){b.click();return true;} return false;}",
            text,
        )
    )


def main():
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)
        dismiss(page)

        # Fetch one order via API
        end = date.today().isoformat()
        start = (date.today() - timedelta(days=30)).isoformat()
        data = page.evaluate(
            """async (args) => {
              const [oid, start, end] = args;
              const condition = {
                nextShipmentBoxId: null, startDate: start, endDate: end, deliveryStatus: null,
                deliveryMethod: null, detailConditionKey: 'ORDER_ID', detailConditionValue: oid,
                selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
                isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
                countPerPage: 50, page: 1, shipmentType: null,
              };
              const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
              return await (await fetch(url,{credentials:'include'})).json();
            }""",
            [OID, start, end],
        )
        print("API ORDER keys/sample:")
        if isinstance(data, list) and data:
            row = data[0]
            keys = sorted(row.keys())
            print("keys:", keys)
            interesting = {
                k: row.get(k)
                for k in keys
                if any(
                    x in k.lower()
                    for x in (
                        "order",
                        "invoice",
                        "track",
                        "ship",
                        "box",
                        "status",
                        "deliver",
                        "name",
                        "addr",
                        "vendor",
                    )
                )
            }
            print(json.dumps(interesting, ensure_ascii=False, indent=2, default=str)[:4000])
        else:
            print(data)

        # Open search conditions
        for label in ["검색 조건", "검색조건"]:
            if click_btn(page, label):
                print("clicked", label)
                time.sleep(1.5)
                break

        info = page.evaluate(
            """() => {
              const sels=[...document.querySelectorAll('select')].map((s,idx)=>({
                idx,
                vis:!!(s.offsetParent||s.getClientRects().length),
                opts:[...s.options].slice(0,4).map(o=>({v:o.value,t:(o.text||'').trim()})),
                val:s.value,
              }));
              const inputs=[...document.querySelectorAll('input')].map((i,idx)=>({
                idx,
                type:i.type,
                vis:!!(i.offsetParent||i.getClientRects().length),
                placeholder:i.placeholder||'',
                value:(i.value||'').slice(0,40),
                aria:i.getAttribute('aria-label')||'',
              })).filter(i=>i.vis || i.type==='text' || i.type==='search');
              // custom dropdowns / wuic
              const custom=[...document.querySelectorAll('[class*=select], [class*=dropdown], [role=combobox], [data-wuic-props]')].slice(0,30).map(e=>({
                tag:e.tagName,
                cls:(e.className||'').toString().slice(0,80),
                text:(e.innerText||'').trim().slice(0,60),
                vis:!!(e.offsetParent||e.getClientRects().length),
              })).filter(e=>e.vis && e.text);
              return {sels:sels.slice(0,5), inputs:inputs.slice(0,30), custom:custom.slice(0,40)};
            }"""
        )
        print("\nAFTER 검색 조건:")
        print(json.dumps(info, ensure_ascii=False, indent=2)[:8000])

        # Discover invoice update endpoints from performance entries / try common paths
        discovered = page.evaluate(
            """() => performance.getEntriesByType('resource')
              .map(e=>e.name)
              .filter(u=>/invoice|tracking|delivery|shipment|송장/i.test(u))
              .slice(-40)"""
        )
        print("\nresource urls:", json.dumps(discovered, ensure_ascii=False, indent=2)[:3000])

        # Listen for network while clicking around - first set filters properly with Playwright
        # Try to use locator on visible "주문자명" dropdown text (custom select)
        try:
            # often shows current value as text "주문자명"
            loc = page.locator("text=주문자명").first
            if loc.count():
                print("found 주문자명 count", loc.count())
                loc.click(timeout=3000)
                time.sleep(0.8)
                page.locator("text=주문번호").first.click(timeout=3000)
                time.sleep(0.5)
                print("switched to 주문번호 via UI")
        except Exception as e:
            print("custom dropdown fail:", e)

        # Find any now-visible input
        inputs2 = page.evaluate(
            """() => [...document.querySelectorAll('input')].filter(i=>{
              const t=(i.type||'').toLowerCase();
              return ['text','search','tel','number'].includes(t) && !!(i.offsetParent||i.getClientRects().length);
            }).map(i=>({ph:i.placeholder,val:i.value,cls:(i.className||'').toString().slice(0,60)}))"""
        )
        print("visible inputs after dropdown:", inputs2)

        # Try Playwright fill on first visible text input
        try:
            page.locator("input[type=text]:visible").last.fill(OID, timeout=3000)
            print("filled via playwright")
        except Exception as e:
            print("pw fill fail:", e)

        # Click 배송중 status and search
        page.evaluate(
            "(s)=>{const el=[...document.querySelectorAll('label,span')].find(e=>(e.innerText||'').trim()===s && e.childElementCount===0); if(el) el.click();}",
            "배송중",
        )
        click_btn(page, "지난 30일")
        click_btn(page, "검색")
        time.sleep(4)
        after = page.evaluate(
            """(oid) => ({
              rows: document.querySelectorAll('table tbody tr').length,
              has: (document.body.innerText||'').includes(oid),
              firstOids: [...document.querySelectorAll('table tbody tr')].slice(0,5).map(tr=>{
                const tds=[...tr.querySelectorAll('td')];
                return (tds[1]?.innerText||'').trim();
              })
            })""",
            OID,
        )
        print("search result:", after)


if __name__ == "__main__":
    main()
