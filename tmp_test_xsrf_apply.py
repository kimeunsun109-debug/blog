# -*- coding: utf-8 -*-
"""Test apply invoice with XSRF header."""
from __future__ import annotations

import json
import sys
import time

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OID = "10101720039820"
EXPECTED = "462872830615"


def main():
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url),
            b.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        result = page.evaluate(
            """async (args) => {
              const [oid, expected] = args;
              const end = new Date().toISOString().slice(0,10);
              const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const condition = {
                nextShipmentBoxId: null, startDate: start, endDate: end, deliveryStatus: 'DELIVERING',
                deliveryMethod: null, detailConditionKey: 'ORDER_ID', detailConditionValue: oid,
                selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
                isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
                countPerPage: 50, page: 1, shipmentType: null,
              };
              const surl = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
              const order = (await (await fetch(surl,{credentials:'include'})).json())[0];

              const m = document.cookie.match(/(?:^|;\\s*)XSRF-TOKEN=([^;]+)/);
              const xsrf = m ? decodeURIComponent(m[1]) : '';
              const payload = [{
                orderId: order.orderId,
                shipmentBoxId: order.shipmentBoxId,
                deliverCode: order.deliverCode || 'HANJIN',
                deliverName: order.deliverName || '한진택배',
                invoiceNumber: expected,
                plannedShippingDate: order.updatedPlannedShippingDate,
                splitItems: [],
              }];
              const headers = {
                'Content-Type': 'application/json;charset=UTF-8',
                'Accept': 'application/json, text/plain, */*',
                'X-Requested-With': 'XMLHttpRequest',
                'X-XSRF-TOKEN': xsrf,
              };
              const v = await fetch('/tenants/sfl-portal/delivery/management/update/validate/normal', {
                method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
              });
              const vText = await v.text();
              let vJson; try { vJson = JSON.parse(vText); } catch(e) { vJson = vText.slice(0,1000); }

              const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true', {
                method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
              });
              const aText = await a.text();
              let aJson; try { aJson = JSON.parse(aText); } catch(e) { aJson = aText.slice(0,1000); }

              const after = (await (await fetch(surl,{credentials:'include'})).json())[0];
              return {
                xsrf: xsrf.slice(0,20),
                validate: {status:v.status, body:vJson},
                apply: {status:a.status, body:aJson},
                before: order.invoiceNumber,
                after: after && after.invoiceNumber,
              };
            }""",
            [OID, EXPECTED],
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
