# -*- coding: utf-8 -*-
"""Probe Wing delivery management DOM for pagination / orderId columns."""
from __future__ import annotations

import json
import time
from datetime import date, timedelta

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
TARGET_OIDS = ["10101720039820", "10101721364792", "10101737472317"]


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


JS_FETCH = """
async (args) => {
  const [status, startDate, endDate, nextId] = args;
  const condition = {
    nextShipmentBoxId: nextId, startDate, endDate, deliveryStatus: status,
    deliveryMethod: null, detailConditionKey: "NAME", detailConditionValue: null,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const r = await fetch(url, {credentials:'include'});
  if (!r.ok) throw new Error('API '+r.status);
  return await r.json();
}
"""

JS_FETCH_OID = """
async (oid) => {
  const end = new Date().toISOString().slice(0,10);
  const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
  const condition = {
    nextShipmentBoxId: null, startDate: start, endDate: end, deliveryStatus: null,
    deliveryMethod: null, detailConditionKey: 'ORDER_ID', detailConditionValue: oid,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const data = await (await fetch(url, {credentials:'include'})).json();
  return data;
}
"""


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

        end, start = date.today(), date.today() - timedelta(days=30)
        api_rows = []
        next_id = None
        for _ in range(80):
            batch = page.evaluate(JS_FETCH, ["DELIVERING", start.isoformat(), end.isoformat(), next_id])
            if not isinstance(batch, list) or not batch:
                break
            api_rows.extend(batch)
            if len(batch) < 50:
                break
            next_id = batch[-1].get("shipmentBoxId")
        print(f"API DELIVERING count: {len(api_rows)}")
        api_oids = {str(r.get("orderId")) for r in api_rows}
        for oid in TARGET_OIDS:
            hit = [r for r in api_rows if str(r.get("orderId")) == oid]
            print(f"  API oid {oid}: found={bool(hit)} status={[x.get('deliveryStatus') for x in hit]} inv={[x.get('invoiceNumber') for x in hit]}")

        # ORDER_ID lookup regardless of status
        for oid in TARGET_OIDS:
            data = page.evaluate(JS_FETCH_OID, oid)
            if isinstance(data, list) and data:
                r = data[0]
                print(
                    f"  ORDER_ID {oid}: status={r.get('deliveryStatus')} inv={r.get('invoiceNumber')} name={r.get('receiverName')}"
                )
            else:
                print(f"  ORDER_ID {oid}: empty {type(data)} {str(data)[:120]}")

        click_btn(page, "초기화")
        time.sleep(0.8)
        dismiss(page)
        click_btn(page, "지난 30일")
        time.sleep(0.2)
        page.evaluate(
            "(s)=>{const el=[...document.querySelectorAll('label,span')].find(e=>(e.innerText||'').trim()===s && e.childElementCount===0); if(el) el.click();}",
            "배송중",
        )
        time.sleep(0.2)
        click_btn(page, "검색")
        time.sleep(5)
        dismiss(page)

        info = page.evaluate(
            """() => {
              const btns=[...document.querySelectorAll('button')].map(b=>({
                t:(b.innerText||'').trim().slice(0,60),
                dis:!!b.disabled,
                vis:!!(b.offsetParent||b.getClientRects().length)
              })).filter(b=>b.t);
              const interesting=btns.filter(b=>/더|다음|이전|페이지|검색|초기화|송장|개씩/.test(b.t));
              const sels=[...document.querySelectorAll('select')].map(s=>({
                opts:[...s.options].map(o=>(o.text||'').trim()),
                val:s.value
              }));
              const rows=[...document.querySelectorAll('table tbody tr')];
              const sample=rows.slice(0,3).map(tr=>{
                const tds=[...tr.querySelectorAll('td')];
                return tds.map((td,i)=>({i, text:(td.innerText||'').replace(/\\s+/g,' ').trim().slice(0,100)}));
              });
              const allText=rows.map(tr=>(tr.innerText||'').replace(/\\s+/g,' ').trim().slice(0,200));
              const pageBits=[...document.querySelectorAll('div,span,p,label')].filter(e=>{
                const t=(e.innerText||'').trim();
                return t.length>0 && t.length<40 && (/총|건|개씩|페이지|\\d+\\s*\\/\\s*\\d+/.test(t));
              }).slice(0,40).map(e=>(e.innerText||'').trim());
              return {
                rowCount: rows.length,
                interesting,
                sels,
                sample,
                allTextFirst10: allText.slice(0,10),
                pageBits: [...new Set(pageBits)].slice(0,30),
              };
            }"""
        )
        print("\n=== UI after 배송중 search ===")
        print(json.dumps(info, ensure_ascii=False, indent=2)[:12000])

        # try load more
        clicks = 0
        for i in range(20):
            more = page.evaluate(
                """() => {
                  const b=[...document.querySelectorAll('button')].find(b=>{
                    const t=(b.innerText||'').trim();
                    return (t==='더 불러오기' || t.includes('더 보기') || t.includes('더보기')) && !b.disabled;
                  });
                  if(!b) return {ok:false, texts:[...document.querySelectorAll('button')].map(x=>(x.innerText||'').trim()).filter(Boolean).slice(0,40)};
                  b.scrollIntoView(); b.click(); return {ok:true, text:(b.innerText||'').trim()};
                }"""
            )
            if not more.get("ok"):
                print(f"load-more stop at {i}: {more}")
                break
            clicks += 1
            time.sleep(2)
        rows_after = page.evaluate("() => document.querySelectorAll('table tbody tr').length")
        print(f"load-more clicks={clicks}, rows_after={rows_after}")

        # check if target oids appear anywhere in page text
        body = page.evaluate("() => document.body.innerText")
        for oid in TARGET_OIDS:
            print(f"oid in body {oid}: {oid in body}")


if __name__ == "__main__":
    main()
