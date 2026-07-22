# -*- coding: utf-8 -*-
"""Test Wing API pagination and order search."""
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

end = date.today()
start = end - timedelta(days=30)

FETCH = """
async (args) => {
  const [status, startDate, endDate, nextId, detailKey, detailVal] = args;
  const condition = {
    nextShipmentBoxId: nextId,
    startDate, endDate,
    deliveryStatus: status,
    deliveryMethod: null,
    detailConditionKey: detailKey || "NAME",
    detailConditionValue: detailVal || null,
    selectedComplexConditionKey: null,
    deliverCode: null,
    storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  return await (await fetch(url, {credentials:'include'})).json();
}
"""

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)

    all_orders = []
    next_id = None
    for i in range(30):
        batch = page.evaluate(FETCH, ["DEPARTURE", start.isoformat(), end.isoformat(), next_id, "NAME", None])
        if not batch:
            break
        all_orders.extend(batch)
        next_id = batch[-1].get("shipmentBoxId")
        print(f"page {i+1}: +{len(batch)} total={len(all_orders)} next={next_id}")
        if len(batch) < 50:
            break

    print(f"\nTotal DEPARTURE: {len(all_orders)}")
    # test order search
    if all_orders:
        oid = str(all_orders[0]["orderId"])
        for key in ["ORDER_ID", "ORDER_NO", "ORDER_NUMBER", "orderId"]:
            r = page.evaluate(FETCH, ["DEPARTURE", start.isoformat(), end.isoformat(), None, key, oid])
            n = len(r) if isinstance(r, list) else 0
            if n:
                print(f"search key {key}: {n} results for {oid}")
