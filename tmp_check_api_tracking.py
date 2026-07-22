# -*- coding: utf-8
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

FETCH = """
async (args) => {
  const [oid, startDate, endDate] = args;
  const condition = {
    nextShipmentBoxId: null, startDate, endDate, deliveryStatus: "DELIVERING",
    deliveryMethod: null, detailConditionKey: "ORDER_ID", detailConditionValue: oid,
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
    page = browser.contexts[0].pages[0]
    for oid in ["10101720039820", "10101721364792", "28101715749859"]:
        r = page.evaluate(FETCH, [oid, start.isoformat(), end.isoformat()])
        if r:
            print(oid, r[0].get("invoiceNumber"), r[0].get("receiverName"))
