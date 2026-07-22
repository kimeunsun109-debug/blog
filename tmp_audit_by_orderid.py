# -*- coding: utf-8 -*-
"""Match Wing orders to reprint by 주문번호1 / postal code."""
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
DESK = Path(r"C:\Users\user\OneDrive\Desktop")
ROOT = Path(__file__).resolve().parent
API_STATUSES = ("INSTRUCT", "DEPARTURE", "DELIVERING")


def digits(s):
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def main():
    path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)))
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    by_oid = {}
    by_name_zip = {}
    samples = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 45:
            continue
        tr = digits(row[3])
        name = str(row[19] or "").strip()
        zipc = digits(row[25])
        oid1 = digits(row[45])
        oid2 = digits(row[52]) if len(row) > 52 else ""
        rec = {"tracking": tr, "name": name, "zip": zipc, "oid1": oid1, "oid2": oid2}
        if len(samples) < 5:
            samples.append(rec)
        if oid1:
            by_oid[oid1] = rec
        if oid2:
            by_oid[oid2] = rec
        if name and zipc:
            by_name_zip.setdefault(f"{name}|{zipc}", []).append(rec)
    wb.close()
    print("reprint by_oid", len(by_oid), "name_zip keys", len(by_name_zip))
    print("samples", json.dumps(samples, ensure_ascii=False, indent=2))

    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url),
            b.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        end, start = date.today(), date.today() - timedelta(days=30)
        wing = []
        for status in API_STATUSES:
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
                for raw in batch:
                    wing.append(
                        {
                            "orderId": digits(raw.get("orderId")),
                            "name": raw.get("receiverName") or "",
                            "zip": digits(raw.get("postCode")),
                            "tracking": digits(raw.get("invoiceNumber")),
                            "status": status,
                            "box": raw.get("shipmentBoxId"),
                            "deliverCode": raw.get("deliverCode") or "HANJIN",
                            "deliverName": raw.get("deliverName") or "한진택배",
                            "addr": f"{raw.get('addr1','')} {raw.get('addr2','')}".strip(),
                        }
                    )
                if len(batch) < 50:
                    break
                next_id = batch[-1].get("shipmentBoxId")

        print("wing", len(wing))

        # Match stats
        oid_hit = oid_miss = 0
        wrong = []
        missing = []
        ok = 0
        no_reprint = []
        for w in wing:
            rec = by_oid.get(w["orderId"])
            if not rec:
                # try name+zip unique
                key = f"{w['name']}|{w['zip']}"
                cands = by_name_zip.get(key, [])
                if len(cands) == 1:
                    rec = cands[0]
                    match = "name_zip"
                else:
                    no_reprint.append(w)
                    oid_miss += 1
                    continue
            else:
                match = "order_id"
                oid_hit += 1

            exp = rec["tracking"]
            if not w["tracking"]:
                missing.append({**w, "expected": exp, "match": match})
            elif w["tracking"] == exp:
                ok += 1
            else:
                wrong.append({**w, "expected": exp, "match": match, "reprint_name": rec["name"]})

        print(f"oid_hit={oid_hit} oid_miss/no_reprint={len(no_reprint)} ok={ok} wrong={len(wrong)} missing={len(missing)}")
        print("\nWRONG:")
        for w in wrong[:30]:
            print(f"  {w['status']} {w['name']} {w['orderId']} {w['tracking']} -> {w['expected']} ({w['match']})")
        print("\nMISSING:")
        for w in missing:
            print(f"  {w['status']} {w['name']} {w['orderId']} -> {w['expected']}")
        print("\nNO REPRINT sample:")
        for w in no_reprint[:10]:
            print(f"  {w['status']} {w['name']} {w['orderId']} zip={w['zip']} inv={w['tracking']}")

        # Check if expected already on another order
        inv_owner = {w["tracking"]: w for w in wing if w["tracking"]}
        conflicts = []
        for w in wrong + missing:
            owner = inv_owner.get(w["expected"])
            if owner and owner["orderId"] != w["orderId"]:
                conflicts.append(
                    {
                        "orderId": w["orderId"],
                        "name": w["name"],
                        "expected": w["expected"],
                        "ownerId": owner["orderId"],
                        "ownerName": owner["name"],
                        "ownerInv": owner["tracking"],
                    }
                )
        print(f"\nconflicts (expected taken): {len(conflicts)}")
        for c in conflicts[:15]:
            print(f"  {c['name']} wants {c['expected']} held by {c['ownerName']} {c['ownerId']}")

        out = {
            "ok": ok,
            "wrong": wrong,
            "missing": missing,
            "no_reprint": no_reprint,
            "conflicts": conflicts,
        }
        (ROOT / "tmp_tracking_oid_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print("wrote tmp_tracking_oid_audit.json")


if __name__ == "__main__":
    main()
