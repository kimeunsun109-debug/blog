# -*- coding: utf-8 -*-
import json
import sys

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

JS = """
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
  const data = await (await fetch(url,{credentials:'include'})).json();
  return data && data[0] ? data[0] : null;
}
"""

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url)
    for oid in ["28101716417394", "10101720039820"]:
        r = page.evaluate(JS, oid)
        print(
            oid,
            r.get("receiverName"),
            r.get("invoiceNumber"),
            r.get("deliveryStatusCode"),
            r.get("postCode"),
        )

    # who has 346?
    plan = json.load(open("tmp_tracking_fix_plan.json", encoding="utf-8"))
    print("ops with 346", [o for o in plan["operations"] if "346" in o["to"] or "346" in (o["from"] or "")])
    print("kim in ops", any(o["orderId"] == "28101716417394" for o in plan["operations"]))
