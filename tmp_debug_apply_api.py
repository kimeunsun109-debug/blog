# -*- coding: utf-8 -*-
"""Debug validate/apply invoice API headers and responses."""
from __future__ import annotations

import json
import sys
import time
from datetime import date, timedelta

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

        order = page.evaluate(
            """async (oid) => {
              const end = new Date().toISOString().slice(0,10);
              const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const condition = {
                nextShipmentBoxId: null, startDate: start, endDate: end, deliveryStatus: 'DELIVERING',
                deliveryMethod: null, detailConditionKey: 'ORDER_ID', detailConditionValue: oid,
                selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
                isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
                countPerPage: 50, page: 1, shipmentType: null,
              };
              const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
              const data = await (await fetch(url,{credentials:'include'})).json();
              return data[0];
            }""",
            OID,
        )
        print("order", order["orderId"], order["shipmentBoxId"], order["invoiceNumber"])

        payload = [
            {
                "orderId": order["orderId"],
                "shipmentBoxId": order["shipmentBoxId"],
                "deliverCode": order.get("deliverCode") or "HANJIN",
                "deliverName": order.get("deliverName") or "한진택배",
                "invoiceNumber": EXPECTED,
                "plannedShippingDate": order.get("updatedPlannedShippingDate"),
                "splitItems": [],
            }
        ]

        # Try multiple header/body variants
        result = page.evaluate(
            """async (payload) => {
              const urls = [
                '/tenants/sfl-portal/delivery/management/update/validate/normal',
                '/tenants/sfl-portal/delivery/management/update/validate/normal/',
              ];
              const out = [];
              for (const url of urls) {
                for (const headers of [
                  {'Content-Type':'application/json'},
                  {'Content-Type':'application/json;charset=UTF-8', 'Accept':'application/json, text/plain, */*', 'X-Requested-With':'XMLHttpRequest'},
                ]) {
                  try {
                    const r = await fetch(url, {method:'POST', credentials:'include', headers, body: JSON.stringify(payload)});
                    const text = await r.text();
                    out.push({url, headers, status:r.status, ok:r.ok, text:text.slice(0,800), ct:r.headers.get('content-type')});
                  } catch(e) {
                    out.push({url, headers, error:String(e)});
                  }
                }
              }
              // also try page-origin absolute
              try {
                const r = await fetch(location.origin + '/tenants/sfl-portal/delivery/management/update/validate/normal', {
                  method:'POST', credentials:'include',
                  headers:{'Content-Type':'application/json;charset=UTF-8','Accept':'application/json, text/plain, */*'},
                  body: JSON.stringify(payload)
                });
                out.push({url:'absolute', status:r.status, text:(await r.text()).slice(0,800)});
              } catch(e) {
                out.push({url:'absolute', error:String(e)});
              }
              return out;
            }""",
            payload,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))

        # Extract axios defaults / csrf from JS
        meta = page.evaluate(
            """() => ({
              cookies: document.cookie.slice(0,300),
              csrf: [...document.querySelectorAll('meta')].map(m=>({name:m.name, content:m.content})),
              xsrf: document.cookie.split(';').map(s=>s.trim()).filter(s=>/xsrf|csrf|token/i.test(s))
            })"""
        )
        print("meta", json.dumps(meta, ensure_ascii=False, indent=2)[:2000])


if __name__ == "__main__":
    main()
