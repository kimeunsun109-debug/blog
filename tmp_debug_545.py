# -*- coding: utf-8 -*-
import json
import sys
import time
from datetime import date, timedelta

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"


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

        hits = page.evaluate(
            """async () => {
              const targets = ['462872830545','462872830346','462872830560','462872830361'];
              const end = new Date().toISOString().slice(0,10);
              const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const statuses = ['INSTRUCT','DEPARTURE','DELIVERING','ACCEPT','FINAL_DELIVERY'];
              const found = {};
              for (const t of targets) found[t]=[];
              for (const status of statuses) {
                let nextId=null;
                for (let i=0;i<80;i++) {
                  const condition={nextShipmentBoxId:nextId,startDate:start,endDate:end,deliveryStatus:status,deliveryMethod:null,detailConditionKey:'NAME',detailConditionValue:null,selectedComplexConditionKey:null,deliverCode:null,storePickupStatus:null,isEsdToday:false,isEsdIn5d:false,isEsdTmr:null,countPerPage:50,page:1,shipmentType:null};
                  const url='/tenants/sfl-portal/delivery/management/dashboard/search?condition='+encodeURIComponent(JSON.stringify(condition))+'&mockingTestMode=false';
                  const batch=await (await fetch(url,{credentials:'include'})).json();
                  if(!Array.isArray(batch)||!batch.length) break;
                  for (const r of batch) {
                    const inv=String(r.invoiceNumber||'').replace(/\\D/g,'');
                    if (found[inv]) found[inv].push({status, orderId:r.orderId, name:r.receiverName, box:r.shipmentBoxId});
                  }
                  if (batch.length<50) break;
                  nextId=batch[batch.length-1].shipmentBoxId;
                }
              }
              return found;
            }"""
        )
        print(json.dumps(hits, ensure_ascii=False, indent=2))

        # Try apply 545 to 아트웨이 again with fresh fetch
        art = page.evaluate(
            """async () => {
              const oid='19101719307625';
              const end = new Date().toISOString().slice(0,10);
              const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const condition={nextShipmentBoxId:null,startDate:start,endDate:end,deliveryStatus:null,deliveryMethod:null,detailConditionKey:'ORDER_ID',detailConditionValue:oid,selectedComplexConditionKey:null,deliverCode:null,storePickupStatus:null,isEsdToday:false,isEsdIn5d:false,isEsdTmr:null,countPerPage:50,page:1,shipmentType:null};
              const url='/tenants/sfl-portal/delivery/management/dashboard/search?condition='+encodeURIComponent(JSON.stringify(condition))+'&mockingTestMode=false';
              return (await (await fetch(url,{credentials:'include'})).json())[0];
            }"""
        )
        print("artway", art.get("invoiceNumber"), art.get("receiverName"))

        # Try fake temp on artway first then to 545
        for target in ["462872839900", "462872830545"]:
            res = page.evaluate(
                """async (args) => {
                  const [order, inv] = args;
                  const m = document.cookie.match(/(?:^|;\\s*)XSRF-TOKEN=([^;]+)/);
                  const xsrf = m ? decodeURIComponent(m[1]) : '';
                  const headers = {
                    'Content-Type': 'application/json;charset=UTF-8',
                    'Accept': 'application/json, text/plain, */*',
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-XSRF-TOKEN': xsrf,
                  };
                  const payload=[{
                    orderId: order.orderId,
                    shipmentBoxId: order.shipmentBoxId,
                    deliverCode: order.deliverCode || 'HANJIN',
                    deliverName: order.deliverName || '한진택배',
                    invoiceNumber: inv,
                    plannedShippingDate: null,
                    splitItems: [],
                  }];
                  const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true', {
                    method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
                  });
                  return {status:a.status, body: await a.json()};
                }""",
                [art, target],
            )
            print("try", target, json.dumps(res, ensure_ascii=False)[:400])
            time.sleep(0.5)
            art = page.evaluate(
                """async () => {
                  const oid='19101719307625';
                  const end = new Date().toISOString().slice(0,10);
                  const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
                  const condition={nextShipmentBoxId:null,startDate:start,endDate:end,deliveryStatus:null,deliveryMethod:null,detailConditionKey:'ORDER_ID',detailConditionValue:oid,selectedComplexConditionKey:null,deliverCode:null,storePickupStatus:null,isEsdToday:false,isEsdIn5d:false,isEsdTmr:null,countPerPage:50,page:1,shipmentType:null};
                  const url='/tenants/sfl-portal/delivery/management/dashboard/search?condition='+encodeURIComponent(JSON.stringify(condition))+'&mockingTestMode=false';
                  return (await (await fetch(url,{credentials:'include'})).json())[0];
                }"""
            )
            print("  now", art.get("invoiceNumber"))


if __name__ == "__main__":
    main()
