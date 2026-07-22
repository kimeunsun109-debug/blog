# -*- coding: utf-8 -*-
"""Free 545 from 김규연 extra box, then continue reassignment from current state."""
from __future__ import annotations

import json
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import openpyxl
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9233"
WING = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
DESK = Path(r"C:\\Users\\user\\OneDrive\\Desktop")
ROOT = Path(__file__).resolve().parent
LOG = ROOT / "tmp_tracking_fix_log.json"
def digits(s):
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def load_reprint():
    path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)))
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        tr, name, zipc = digits(row[3]), str(row[19] or "").strip(), digits(row[25])
        if name and zipc and tr:
            out[f"{name}|{zipc}"] = tr
    wb.close()
    return out


JS_APPLY = """
async (payload) => {
  const m = document.cookie.match(/(?:^|;\\s*)XSRF-TOKEN=([^;]+)/);
  const xsrf = m ? decodeURIComponent(m[1]) : '';
  const headers = {
    'Content-Type': 'application/json;charset=UTF-8',
    'Accept': 'application/json, text/plain, */*',
    'X-Requested-With': 'XMLHttpRequest',
    'X-XSRF-TOKEN': xsrf,
  };
  const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true', {
    method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
  });
  return {status:a.status, body: await a.json()};
}
"""

JS_FETCH = """
async (args) => {
  const [status, startDate, endDate, nextId] = args;
  const condition = {
    nextShipmentBoxId: nextId, startDate, endDate, deliveryStatus: status,
    deliveryMethod: null, detailConditionKey: "NAME", detailConditionValue: null,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  return await (await fetch(url, {credentials:'include'})).json();
}
"""


def fetch_all(page, status):
    end, start = date.today(), date.today() - timedelta(days=30)
    out, next_id = [], None
    for _ in range(80):
        batch = page.evaluate(JS_FETCH, [status, start.isoformat(), end.isoformat(), next_id])
        if not isinstance(batch, list) or not batch:
            break
        out.extend(batch)
        if len(batch) < 50:
            break
        next_id = batch[-1].get("shipmentBoxId")
    return out


def apply(page, order, inv):
    payload = [
        {
            "orderId": order["orderId"],
            "shipmentBoxId": order["shipmentBoxId"],
            "deliverCode": order.get("deliverCode") or "HANJIN",
            "deliverName": order.get("deliverName") or "한진택배",
            "invoiceNumber": inv,
            "plannedShippingDate": None,
            "splitItems": [],
        }
    ]
    return page.evaluate(JS_APPLY, payload)


def main():
    reprint = load_reprint()
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url)
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        # 1) Fix 김규연 DEPARTURE box: set 545 -> 346 (same recipient duplicate)
        print("=== free 545 from 김규연 DEPARTURE box ===")
        res = apply(
            page,
            {
                "orderId": 28101716417394,
                "shipmentBoxId": 711377249222720,
                "deliverCode": "HANJIN",
                "deliverName": "한진택배",
            },
            "462872830346",
        )
        print(json.dumps(res, ensure_ascii=False))
        time.sleep(0.5)

        # 2) Rebuild todo from live + assign iteratively
        print("=== rebuild & execute ===")
        wing = []
        for st in ("INSTRUCT", "DEPARTURE", "DELIVERING"):
            wing.extend(fetch_all(page, st))

        items = []
        for r in wing:
            name = r.get("receiverName") or ""
            zipc = digits(r.get("postCode"))
            exp = reprint.get(f"{name}|{zipc}")
            if not exp:
                continue
            cur = digits(r.get("invoiceNumber"))
            items.append(
                {
                    "orderId": r.get("orderId"),
                    "shipmentBoxId": r.get("shipmentBoxId"),
                    "name": name,
                    "cur": cur,
                    "exp": exp,
                    "deliverCode": r.get("deliverCode") or "HANJIN",
                    "deliverName": r.get("deliverName") or "한진택배",
                    "status": r.get("deliveryStatusCode"),
                }
            )

        # Prefer DELIVERING box when duplicate orderIds
        by_oid = {}
        for it in items:
            oid = str(it["orderId"])
            prev = by_oid.get(oid)
            if not prev:
                by_oid[oid] = it
            else:
                # keep the one already correct, else prefer DELIVERING, else keep existing
                if prev["cur"] == prev["exp"]:
                    continue
                if it["cur"] == it["exp"]:
                    by_oid[oid] = it
                elif it.get("status") == "DELIVERING" and prev.get("status") != "DELIVERING":
                    by_oid[oid] = it

        items = list(by_oid.values())
        todo = [it for it in items if it["cur"] != it["exp"]]
        print(f"items={len(items)} todo={len(todo)}")

        results = []
        guard = 0
        while todo and guard < 300:
            guard += 1
            holder = {it["cur"]: it for it in items if it["cur"]}
            progress = False
            still = []
            for it in todo:
                who = holder.get(it["exp"])
                if who is None:
                    print(f"SET {it['name']} {it['orderId']} {it['cur'] or '(없음)'} -> {it['exp']}")
                    res = apply(page, it, it["exp"])
                    ok = bool(res.get("body") and res["body"][0].get("success"))
                    print(f"  -> {ok} {res}")
                    results.append({**it, "to": it["exp"], "ok": ok, "api": res})
                    if ok:
                        it["cur"] = it["exp"]
                        progress = True
                    else:
                        still.append(it)
                    time.sleep(0.3)
                elif str(who["orderId"]) == str(it["orderId"]):
                    # same order different box holding - already handled preference
                    still.append(it)
                else:
                    still.append(it)
            todo = [it for it in still if it["cur"] != it["exp"]]
            if not progress:
                print(f"stuck with {len(todo)} remaining")
                for it in todo[:20]:
                    who = holder.get(it["exp"])
                    print(
                        f"  {it['name']} has={it['cur']} want={it['exp']} held_by={who['name'] if who else None} {who['orderId'] if who else None}"
                    )
                break

        still_wrong = [it for it in items if it["cur"] != it["exp"]]
        print(f"DONE results_ok={sum(1 for r in results if r.get('ok'))}/{len(results)} still={len(still_wrong)}")
        LOG.write_text(
            json.dumps({"results": results, "still": still_wrong}, ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )
        print("log", LOG)


if __name__ == "__main__":
    main()
