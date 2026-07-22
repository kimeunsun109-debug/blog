# -*- coding: utf-8 -*-
"""Fix remaining INSTRUCT (상품준비중) missing invoices with isModify=false."""
from __future__ import annotations

import json
import sys
import time

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"
TARGETS = [
    {"orderId": "26101738047627", "expected": "462872831536", "name": "강효주"},
    {"orderId": "22101738347320", "expected": "462872831540", "name": "정한별"},
]


def main():
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url)
        page.goto(
            "https://wing.coupang.com/tenants/sfl-portal/delivery/management",
            wait_until="domcontentloaded",
            timeout=120000,
        )
        time.sleep(2)

        for t in TARGETS:
            order = page.evaluate(
                """async (oid) => {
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
                }""",
                t["orderId"],
            )
            print(
                t["name"],
                "status",
                order.get("deliveryStatusCode") if order else None,
                "inv",
                order.get("invoiceNumber") if order else None,
                "box",
                order.get("shipmentBoxId") if order else None,
            )
            if not order:
                continue

            for modify in ["false", "true"]:
                res = page.evaluate(
                    """async (args) => {
                      const [order, inv, modify] = args;
                      const m = document.cookie.match(/(?:^|;\\s*)XSRF-TOKEN=([^;]+)/);
                      const xsrf = m ? decodeURIComponent(m[1]) : '';
                      const headers = {
                        'Content-Type': 'application/json;charset=UTF-8',
                        'Accept': 'application/json, text/plain, */*',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-XSRF-TOKEN': xsrf,
                      };
                      const payload = [{
                        orderId: order.orderId,
                        shipmentBoxId: order.shipmentBoxId,
                        deliverCode: order.deliverCode || 'HANJIN',
                        deliverName: order.deliverName || '한진택배',
                        invoiceNumber: inv,
                        plannedShippingDate: order.updatedPlannedShippingDate,
                        splitItems: [],
                      }];
                      // validate first
                      const v = await fetch('/tenants/sfl-portal/delivery/management/update/validate/normal', {
                        method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
                      });
                      const vj = await v.json();
                      const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=' + modify, {
                        method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
                      });
                      const aj = await a.json();
                      return {modify, validate:vj, apply:aj};
                    }""",
                    [order, t["expected"], modify],
                )
                print(" ", json.dumps(res, ensure_ascii=False)[:500])
                ok = bool(res.get("apply") and res["apply"][0].get("success"))
                if ok:
                    break
                time.sleep(0.3)

            # verify
            after = page.evaluate(
                """async (oid) => {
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
                  return data && data[0] ? {inv:data[0].invoiceNumber, status:data[0].deliveryStatusCode} : null;
                }""",
                t["orderId"],
            )
            print("  after", after)


if __name__ == "__main__":
    main()
