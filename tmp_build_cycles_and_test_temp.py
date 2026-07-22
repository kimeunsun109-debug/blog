# -*- coding: utf-8 -*-
"""Build true cycles with full holder map; list free temps; test one API modify to free number."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent
audit = json.loads((ROOT / "tmp_tracking_oid_audit.json").read_text(encoding="utf-8"))

# Need full wing list - reload from a quick embedded approach: reconstruct from wrong+missing+conflicts owners
# Better re-read by running logic inline from audit wrong/missing only and fetch holders from conflicts

wrong = audit["wrong"]
missing = audit["missing"]
problems = wrong + missing

# Load reprint all trackings from desktop via openpyxl in this script
import re
from pathlib import Path as P
import openpyxl
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

DESK = P(r"C:\Users\user\OneDrive\Desktop")
CDP = "http://127.0.0.1:9233"


def digits(s):
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)))
wb = openpyxl.load_workbook(path, read_only=True)
ws = wb.active
reprint_trs = set()
by_name_zip = {}
for row in ws.iter_rows(min_row=2, values_only=True):
    if len(row) <= 26:
        continue
    tr, name, zipc = digits(row[3]), str(row[19] or "").strip(), digits(row[25])
    if tr:
        reprint_trs.add(tr)
    if name and zipc and tr:
        by_name_zip[f"{name}|{zipc}"] = tr
wb.close()

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp(CDP)
    page = next((pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url), b.contexts[0].pages[0])
    page.goto("https://wing.coupang.com/tenants/sfl-portal/delivery/management", wait_until="domcontentloaded", timeout=120000)
    import time
    time.sleep(2)
    wing = []
    end, start = date.today(), date.today() - timedelta(days=30)
    for status in ("INSTRUCT", "DEPARTURE", "DELIVERING"):
        next_id = None
        for _ in range(80):
            batch = page.evaluate(
                """async (args) => {
                  const [status, startDate, endDate, nextId] = args;
                  const condition = {
                    nextShipmentBoxId: nextId, startDate, endDate, deliveryStatus: status,
                    deliveryMethod: null, detailConditionKey: 'NAME', detailConditionValue: null,
                    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
                    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
                    countPerPage: 50, page: 1, shipmentType: null,
                  };
                  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
                  return await (await fetch(url,{credentials:'include'})).json();
                }""",
                [status, start.isoformat(), end.isoformat(), next_id],
            )
            if not isinstance(batch, list) or not batch:
                break
            wing.extend(batch)
            if len(batch) < 50:
                break
            next_id = batch[-1].get("shipmentBoxId")

    # Also include ACCEPT/FINAL for holder map? only for detecting taken
    used = {digits(r.get("invoiceNumber")) for r in wing if r.get("invoiceNumber")}
    # free temps from reprint not currently used in these statuses
    free = sorted(reprint_trs - used)
    print("wing", len(wing), "used inv", len(used), "reprint", len(reprint_trs), "free temps", len(free))
    print("free sample", free[:10])

    # Build desired for all wing with name|zip
    items = []
    for r in wing:
        oid = digits(r.get("orderId"))
        name = r.get("receiverName") or ""
        zipc = digits(r.get("postCode"))
        cur = digits(r.get("invoiceNumber"))
        exp = by_name_zip.get(f"{name}|{zipc}")
        if not exp:
            continue
        items.append(
            {
                "orderId": oid,
                "name": name,
                "cur": cur,
                "exp": exp,
                "box": r.get("shipmentBoxId"),
                "deliverCode": r.get("deliverCode") or "HANJIN",
                "deliverName": r.get("deliverName") or "한진택배",
                "status": r.get("deliveryStatusCode"),
            }
        )

    holder = {it["cur"]: it["orderId"] for it in items if it["cur"]}
    by_oid = {it["orderId"]: it for it in items}
    todo = [it for it in items if it["cur"] != it["exp"]]
    print("todo", len(todo), "of matched", len(items))

    # succ: oid -> oid currently holding my exp
    succ = {}
    for it in todo:
        who = holder.get(it["exp"])
        succ[it["orderId"]] = who  # may be None if free, or another oid

    visited = set()
    cycles = []
    chains = []
    for start in list(succ):
        if start in visited:
            continue
        path = []
        seen = {}
        x = start
        while x is not None and x in succ and x not in seen:
            seen[x] = len(path)
            path.append(x)
            x = succ[x]
            if x is not None and x not in succ and x not in seen:
                # holder is correct-order (not in todo) — chain ends at outsider
                path.append(x)
                break
        if x is not None and x in seen:
            cyc = path[seen[x] :]
            cycles.append(cyc)
            visited.update(path)
        else:
            chains.append(path)
            visited.update(path)

    print("cycles", len(cycles), Counter(len(c) for c in cycles))
    print("chains", len(chains), Counter(len(c) for c in chains))
    for i, c in enumerate(cycles[:5]):
        print(f"cycle {i} len {len(c)}")
        for oid in c[:8]:
            it = by_oid.get(oid) or {"name": "?", "cur": "?", "exp": "?"}
            if oid not in by_oid:
                # outsider
                print(f"  OUTSIDER {oid}")
            else:
                print(f"  {it['name']} {oid} has={it['cur']} wants={it['exp']}")

    # Test: can we modify 김규연 to a FREE temp?
    target = next(it for it in todo if it["name"] == "김규연")
    temp = free[0]
    print("\nTEST modify", target["name"], target["cur"], "-> temp", temp)
    res = page.evaluate(
        """async (args) => {
          const [payload] = args;
          const m = document.cookie.match(/(?:^|;\\s*)XSRF-TOKEN=([^;]+)/);
          const xsrf = m ? decodeURIComponent(m[1]) : '';
          const headers = {
            'Content-Type': 'application/json;charset=UTF-8',
            'Accept': 'application/json, text/plain, */*',
            'X-Requested-With': 'XMLHttpRequest',
            'X-XSRF-TOKEN': xsrf,
          };
          const v = await fetch('/tenants/sfl-portal/delivery/management/update/validate/normal', {
            method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
          });
          const vt = await v.text();
          let vj; try{vj=JSON.parse(vt)}catch(e){vj=vt.slice(0,500)}
          const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true', {
            method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
          });
          const at = await a.text();
          let aj; try{aj=JSON.parse(at)}catch(e){aj=at.slice(0,500)}
          return {validate:{status:v.status,body:vj}, apply:{status:a.status,body:aj}};
        }""",
        [
            [
                {
                    "orderId": int(target["orderId"]),
                    "shipmentBoxId": target["box"],
                    "deliverCode": target["deliverCode"],
                    "deliverName": target["deliverName"],
                    "invoiceNumber": temp,
                    "plannedShippingDate": None,
                    "splitItems": [],
                }
            ]
        ],
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))

    (ROOT / "tmp_cycle_plan.json").write_text(
        json.dumps({"cycles": cycles, "chains": chains[:20], "free": free[:50], "todo": len(todo)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
