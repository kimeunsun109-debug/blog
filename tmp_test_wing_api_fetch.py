# -*- coding: utf-8 -*-
"""Test Wing API fetch via page context."""
import json, time
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

end = date.today()
start = end - timedelta(days=30)

JS_FETCH = """
async ([status, startDate, endDate, nextId]) => {
  const condition = {
    nextShipmentBoxId: nextId,
    startDate,
    endDate,
    deliveryStatus: status,
    deliveryMethod: null,
    detailConditionKey: "NAME",
    detailConditionValue: null,
    selectedComplexConditionKey: null,
    deliverCode: null,
    storePickupStatus: null,
    isEsdToday: false,
    isEsdIn5d: false,
    isEsdTmr: null,
    countPerPage: 50,
    page: 1,
    shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const r = await fetch(url, {credentials: 'include'});
  return await r.json();
}
"""

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    data = page.evaluate(JS_FETCH, ["DEPARTURE", start.isoformat(), end.isoformat(), None])
    print("type", type(data), "count", len(data) if isinstance(data, list) else data)
    if isinstance(data, list) and data:
        item = data[0]
        print(json.dumps({
            "orderId": item.get("orderId"),
            "receiverName": item.get("receiverName"),
            "invoiceNumber": item.get("invoiceNumber"),
            "addr1": item.get("addr1"),
        }, ensure_ascii=False))
