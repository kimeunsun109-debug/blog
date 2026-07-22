# -*- coding: utf-8 -*-
"""Compare API order IDs vs DOM on 배송중 tab."""
import json, time
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

FETCH = """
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
  return await (await fetch(url, {credentials:'include'})).json();
}
"""

end, start = date.today(), date.today() - timedelta(days=30)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)

    api_ids = set()
    batch = page.evaluate(FETCH, ["DELIVERING", start.isoformat(), end.isoformat(), None])
    api_ids.update(str(o["orderId"]) for o in batch)

    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송중');if(r)r.click();}")
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(4)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except: pass

    dom_rows = page.evaluate("""()=>[...document.querySelectorAll('table tbody tr')].map(tr=>{
        const tds=[...tr.querySelectorAll('td')];
        if(tds.length<8) return null;
        return {orderId:(tds[1]?.innerText||'').trim(), status:(tds[9]?.innerText||'').trim()};
    }).filter(r=>r&&/\\d{10,}/.test(r.orderId))""")

    dom_ids = {r["orderId"] for r in dom_rows}
    overlap = api_ids & dom_ids
    sample_api = list(api_ids)[:5]
    sample_dom = list(dom_ids)[:5]
    print("api batch", len(api_ids), "dom", len(dom_ids), "overlap", len(overlap))
    print("sample api", sample_api)
    print("sample dom", sample_dom)
    print("dom statuses", set(r["status"] for r in dom_rows))
