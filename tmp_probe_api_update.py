# -*- coding: utf-8 -*-
"""Discover invoice update API by intercepting Wing network + try update."""
from __future__ import annotations

import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
OID = "10101720039820"
EXPECTED = "462872830615"
OUT = Path(__file__).resolve().parent / "tmp_probe_api_net.json"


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


def main():
    captured = []

    def on_request(req):
        u = req.url
        if "wing.coupang.com" not in u:
            return
        if any(x in u for x in ("invoice", "tracking", "delivery", "shipment", "송장")):
            captured.append(
                {
                    "method": req.method,
                    "url": u[:500],
                    "post": (req.post_data or "")[:2000],
                }
            )

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.on("request", on_request)
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)
        dismiss(page)

        # Get full order for update payload candidates
        end = date.today().isoformat()
        start = (date.today() - timedelta(days=30)).isoformat()
        order = page.evaluate(
            """async (args) => {
              const [oid, start, end] = args;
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
              return data && data[0] ? data[0] : null;
            }""",
            [OID, start, end],
        )
        print("order", order.get("orderId"), order.get("shipmentBoxId"), order.get("invoiceNumber"), order.get("deliveryStatusCode"))

        # Probe candidate update endpoints (read-only first with OPTIONS/GET, then careful POST dry)
        candidates = [
            "/tenants/sfl-portal/delivery/management/dashboard/updateInvoice",
            "/tenants/sfl-portal/delivery/management/dashboard/invoice",
            "/tenants/sfl-portal/delivery/management/invoice/update",
            "/tenants/sfl-portal/delivery/management/dashboard/modifyInvoice",
            "/tenants/sfl-portal/delivery/management/dashboard/saveInvoice",
            "/tenants/sfl-portal/delivery/management/dashboard/invoices",
            "/tenants/sfl-portal/vendor-inventory/delivery/invoices",
        ]

        probe = page.evaluate(
            """async (urls) => {
              const out=[];
              for (const u of urls) {
                try {
                  const r = await fetch(u, {method:'OPTIONS', credentials:'include'});
                  out.push({u, status:r.status, allow:r.headers.get('allow')});
                } catch(e) {
                  out.push({u, error:String(e)});
                }
              }
              return out;
            }""",
            candidates,
        )
        print("OPTIONS probe:", json.dumps(probe, ensure_ascii=False, indent=2))

        # Search JS bundles for invoice update path
        js_hits = page.evaluate(
            """async () => {
              const scripts=[...document.querySelectorAll('script[src]')].map(s=>s.src).filter(s=>/wing|sfl|delivery|chunk|app/i.test(s));
              const hits=[];
              for (const src of scripts.slice(0,25)) {
                try {
                  const txt = await (await fetch(src,{credentials:'include'})).text();
                  const re = /[\\/\\w.-]*(invoice|Invoice|송장)[\\/\\w.-]*/g;
                  const m = txt.match(re);
                  if (m) hits.push({src:src.slice(-80), sample:[...new Set(m)].slice(0,30)});
                  // more specific
                  const re2 = /tenants\\/sfl-portal\\/[^"'`\\s]{0,80}invoice[^"'`\\s]{0,40}/gi;
                  const m2 = txt.match(re2);
                  if (m2) hits.push({src:src.slice(-80), paths:[...new Set(m2)].slice(0,20)});
                } catch(e) {}
              }
              return {scriptCount:scripts.length, hits};
            }"""
        )
        print("JS hits count", len(js_hits.get("hits") or []))
        OUT.write_text(json.dumps({"order": order, "options": probe, "js": js_hits, "captured": captured}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("wrote", OUT)

        # UI path: set page size 50, filter 배송중, load-more while scanning for OID
        click_btn(page, "초기화")
        time.sleep(1)
        click_btn(page, "지난 30일")
        page.evaluate(
            "(s)=>{const el=[...document.querySelectorAll('label,span')].find(e=>(e.innerText||'').trim()===s && e.childElementCount===0); if(el) el.click();}",
            "배송중",
        )
        page.evaluate(
            """() => {
              const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>(o.text||'').includes('개씩')));
              if(!sel) return false;
              const opt=[...sel.options].find(o=>(o.text||'').includes('50'));
              const native=Object.getOwnPropertyDescriptor(window.HTMLSelectElement.prototype,'value').set;
              native.call(sel, opt.value);
              sel.dispatchEvent(new Event('change',{bubbles:true}));
              return true;
            }"""
        )
        time.sleep(0.5)
        click_btn(page, "검색")
        time.sleep(4)

        found_at = None
        seen_oids = set()
        for i in range(80):
            batch = page.evaluate(
                """() => [...document.querySelectorAll('table tbody tr')].map(tr=>{
                  const tds=[...tr.querySelectorAll('td')];
                  return {
                    c1:(tds[1]?.innerText||'').replace(/\\D/g,''),
                    c11:(tds[11]?.innerText||'').replace(/\\D/g,''),
                    text:(tr.innerText||'').replace(/\\s+/g,' ').slice(0,120),
                    status:(tds[9]?.innerText||'').trim(),
                    inv:(tds[4]?.innerText||'').replace(/\\D/g,''),
                  };
                })"""
            )
            for r in batch:
                if r["c1"]:
                    seen_oids.add(r["c1"])
                if OID in (r["c1"],) or OID in (r.get("text") or ""):
                    found_at = i
                    print("FOUND in DOM at load", i, r)
                    break
            if found_at is not None:
                break
            # click more - check if list changes
            before = batch[0]["c1"] if batch else None
            clicked = page.evaluate(
                """() => {
                  const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기' && !b.disabled);
                  if(!b) return false; b.click(); return true;
                }"""
            )
            if not clicked:
                print("no more button at", i, "unique oids", len(seen_oids))
                break
            time.sleep(1.8)
            after0 = page.evaluate(
                "() => { const tr=document.querySelector('table tbody tr'); const td=tr&&tr.querySelectorAll('td')[1]; return td?td.innerText.replace(/\\D/g,''):null; }"
            )
            if i < 5 or i % 10 == 0:
                print(f"load {i}: rows={len(batch)} first={before}->{after0} unique={len(seen_oids)}")
        print("found_at", found_at, "unique_oids_seen", len(seen_oids))
        print("target in seen?", OID in seen_oids)
        # show if shipment box id appears
        box = str(order.get("shipmentBoxId"))
        print("shipmentBoxId in body?", box in page.evaluate("()=>document.body.innerText"))
        OUT.write_text(
            json.dumps(
                {
                    "order": {k: order.get(k) for k in ("orderId", "shipmentBoxId", "invoiceNumber", "deliveryStatusCode", "receiverName")},
                    "options": probe,
                    "js": js_hits,
                    "captured": captured[-50:],
                    "found_at": found_at,
                    "unique_oids": len(seen_oids),
                    "target_in_seen": OID in seen_oids,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
