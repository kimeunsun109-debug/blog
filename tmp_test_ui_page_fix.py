# -*- coding: utf-8 -*-
"""Check tracking ownership + try UI inline fix via paging."""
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
CUR = "462872830630"
EXP = "462872830615"


def click_btn(page, text: str) -> bool:
    return bool(
        page.evaluate(
            "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null || b.getClientRects().length).find(b=>(b.innerText||'').trim()===t && !b.disabled); if(b){b.click();return true;} return false;}",
            text,
        )
    )


def dismiss(page):
    try:
        page.evaluate(
            "()=>{[...document.querySelectorAll('button')].forEach(b=>{const t=(b.innerText||'').trim(); if(['닫기','취소','확인'].includes(t)) b.click();});}"
        )
    except Exception:
        pass


def main():
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url),
            b.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        # Who owns CUR and EXP across statuses?
        ownership = page.evaluate(
            """async (args) => {
              const [cur, exp] = args;
              const end = new Date().toISOString().slice(0,10);
              const start = new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const statuses = ['INSTRUCT','DEPARTURE','DELIVERING','ACCEPT','FINAL_DELIVERY'];
              const hits = {cur:[], exp:[]};
              for (const status of statuses) {
                let nextId = null;
                for (let pageNo=0; pageNo<80; pageNo++) {
                  const condition = {
                    nextShipmentBoxId: nextId, startDate: start, endDate: end, deliveryStatus: status,
                    deliveryMethod: null, detailConditionKey: 'NAME', detailConditionValue: null,
                    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
                    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
                    countPerPage: 50, page: 1, shipmentType: null,
                  };
                  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
                  const batch = await (await fetch(url,{credentials:'include'})).json();
                  if (!Array.isArray(batch) || !batch.length) break;
                  for (const r of batch) {
                    const inv = String(r.invoiceNumber||'').replace(/\\D/g,'');
                    const row = {status, orderId:r.orderId, name:r.receiverName, inv, box:r.shipmentBoxId};
                    if (inv === cur) hits.cur.push(row);
                    if (inv === exp) hits.exp.push(row);
                  }
                  if (batch.length < 50) break;
                  nextId = batch[batch.length-1].shipmentBoxId;
                }
              }
              return hits;
            }""",
            [CUR, EXP],
        )
        print("OWNERSHIP")
        print(json.dumps(ownership, ensure_ascii=False, indent=2))

        # UI paging + fix one
        dismiss(page)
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
              if(!sel) return;
              const opt=[...sel.options].find(o=>(o.text||'').includes('50'));
              const native=Object.getOwnPropertyDescriptor(window.HTMLSelectElement.prototype,'value').set;
              native.call(sel, opt.value);
              sel.dispatchEvent(new Event('change',{bubbles:true}));
            }"""
        )
        click_btn(page, "검색")
        time.sleep(4)

        found = False
        for i in range(30):
            has = page.evaluate("(oid)=>[...document.querySelectorAll('table tbody tr')].some(tr=>(tr.innerText||'').includes(oid))", OID)
            print(f"page {i} has oid={has}")
            if has:
                found = True
                break
            more = page.evaluate(
                """() => {
                  const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기' && !b.disabled);
                  if(!b) return false; b.click(); return true;
                }"""
            )
            if not more:
                break
            time.sleep(1.8)

        if not found:
            print("OID not found in UI pages")
            return

        # Try inline edit
        page.evaluate(
            "()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}"
        )
        page.evaluate(
            """(oid) => {
              const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
              row.scrollIntoView({block:'center'});
              const cb=row.querySelector('input[type=checkbox]');
              if(cb && !cb.checked) cb.click();
              const td=[...row.querySelectorAll('td')][4];
              const icon=td && (td.querySelector('i.wing-web-component') || td.querySelector('i'));
              if(icon) icon.click(); else if(td) td.click();
            }""",
            OID,
        )
        time.sleep(1.2)

        filled = False
        try:
            row = page.locator("table tbody tr").filter(has_text=OID).first
            inp = row.locator("td").nth(4).locator("input[type=text]")
            inp.wait_for(state="visible", timeout=5000)
            inp.click(force=True)
            inp.fill("")
            inp.fill(EXP, force=True)
            inp.press("Tab")
            filled = True
            print("filled via playwright")
        except Exception as e:
            print("pw fill fail", e)
            filled = page.evaluate(
                """(args) => {
                  const [oid, tracking]=args;
                  const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
                  const inp=row && row.querySelector('td input[type=text]');
                  if(!inp) return false;
                  const native=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
                  native.call(inp, tracking);
                  inp.dispatchEvent(new Event('input',{bubbles:true}));
                  inp.dispatchEvent(new Event('change',{bubbles:true}));
                  return true;
                }""",
                [OID, EXP],
            )
            print("js fill", filled)

        if not filled:
            print("could not fill")
            return

        time.sleep(0.5)
        saved = click_btn(page, "선택 송장수정")
        print("clicked save", saved)
        time.sleep(4)
        modal = page.evaluate(
            """() => [...document.querySelectorAll('[role=dialog], .modal, [class*=modal]')].filter(e=>e.offsetParent).map(e=>(e.innerText||'').trim().slice(0,400)).join(' | ')"""
        )
        print("modal:", modal)
        dismiss(page)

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
              return data && data[0] ? data[0].invoiceNumber : null;
            }""",
            OID,
        )
        print("after invoice:", after, "expected", EXP, "ok", str(after).replace("-", "") == EXP or after == EXP)


if __name__ == "__main__":
    main()
