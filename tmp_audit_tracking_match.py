# -*- coding: utf-8 -*-
"""Audit mismatched plan items vs Hanjin + reprint excel uniqueness."""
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
HANJIN = "https://focus.hanjin.com/track/customertrack"
DESK = Path(r"C:\Users\user\OneDrive\Desktop")
ROOT = Path(__file__).resolve().parent

API_STATUSES = ("INSTRUCT", "DEPARTURE", "DELIVERING")
TRACKING_RE = re.compile(r"^46287283\d{4}$")


def digits(s):
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def norm_name(s):
    return re.sub(r"\s+", " ", str(s or "").strip())


def norm_addr(s):
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def addr_score(a, b):
    a, b = norm_addr(a), norm_addr(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.9
    aw, bw = set(a.split()), set(b.split())
    if not aw or not bw:
        return 0.0
    return len(aw & bw) / max(len(aw), len(bw))


def load_reprint():
    path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)), None)
    rows = []
    if not path:
        return path, rows
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        name, addr, tr = norm_name(row[19]), norm_addr(str(row[26] or "")), digits(row[3])
        if name and tr:
            rows.append({"name": name, "addr": addr, "tracking": tr, "raw_addr": str(row[26] or "")})
    wb.close()
    return path, rows


def main():
    path, reprint = load_reprint()
    print("reprint", path.name if path else None, "rows", len(reprint))

    # 이도현 entries in reprint
    for r in reprint:
        if "이도현" in r["name"]:
            print("reprint 이도현", r)

    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in b.contexts[0].pages if "wing.coupang.com" in pg.url),
            b.contexts[0].pages[0],
        )
        page.goto(WING, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        # Build wing index: tracking -> orders, and name+addr candidates
        wing_by_inv = {}
        wing_orders = []
        end, start = date.today(), date.today() - timedelta(days=30)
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
                    oid = digits(raw.get("orderId"))
                    inv = digits(raw.get("invoiceNumber"))
                    name = raw.get("receiverName") or ""
                    addr = f"{raw.get('addr1','')} {raw.get('addr2','')}".strip()
                    item = {
                        "orderId": oid,
                        "name": name,
                        "addr": addr,
                        "tracking": inv,
                        "status": status,
                        "box": raw.get("shipmentBoxId"),
                    }
                    wing_orders.append(item)
                    if inv:
                        wing_by_inv.setdefault(inv, []).append(item)
                if len(batch) < 50:
                    break
                next_id = batch[-1].get("shipmentBoxId")

        print("wing orders", len(wing_orders), "with invoice", sum(1 for x in wing_orders if x["tracking"]))

        # For each wing order, find reprint candidates by name+addr
        # Flag: missing invoice, or invoice not in reprint for that name, or invoice belongs to different reprint name
        reprint_by_tr = {}
        for r in reprint:
            reprint_by_tr.setdefault(r["tracking"], []).append(r)

        problems = []
        ok = 0
        for w in wing_orders:
            # candidates for this recipient
            cands = []
            for r in reprint:
                if r["name"] != norm_name(w["name"]):
                    continue
                sc = addr_score(w["addr"], r["addr"])
                if sc >= 0.5:
                    cands.append((r, sc))
            cands.sort(key=lambda x: -x[1])

            if not cands:
                # no reprint match - skip unless missing tracking
                if not w["tracking"]:
                    problems.append({**w, "issue": "missing_no_reprint"})
                continue

            best_tr = cands[0][0]["tracking"]
            best_sc = cands[0][1]
            ambiguous = len(cands) > 1 and best_sc < 0.9 and best_sc - cands[1][1] < 0.08

            # Check if current tracking is among candidates
            cand_trs = {r["tracking"] for r, _ in cands}
            cur_in_cands = w["tracking"] in cand_trs

            # Check if best_tr already used by another wing order
            owners = [o for o in wing_by_inv.get(best_tr, []) if o["orderId"] != w["orderId"]]

            if ambiguous:
                problems.append({**w, "issue": "ambiguous", "best": best_tr, "score": best_sc, "cands": [(c[0]["tracking"], c[1]) for c in cands[:3]]})
            elif not w["tracking"]:
                if owners:
                    problems.append({**w, "issue": "missing_but_best_taken", "best": best_tr, "owners": owners})
                else:
                    problems.append({**w, "issue": "missing", "best": best_tr, "score": best_sc})
            elif cur_in_cands:
                ok += 1
            elif owners:
                # best already taken - maybe current is wrong but can't steal; check if current tracking's reprint name matches
                rcur = reprint_by_tr.get(w["tracking"], [])
                problems.append(
                    {
                        **w,
                        "issue": "wrong_but_best_taken",
                        "best": best_tr,
                        "score": best_sc,
                        "owners": [{"orderId": o["orderId"], "name": o["name"]} for o in owners],
                        "cur_reprint": [{"name": x["name"], "addr": x["addr"][:40]} for x in rcur],
                    }
                )
            else:
                problems.append({**w, "issue": "wrong", "best": best_tr, "score": best_sc, "cands": [(c[0]["tracking"], c[1]) for c in cands[:3]]})

        print("ok_current_in_cands", ok, "problems", len(problems))
        by_issue = {}
        for p in problems:
            by_issue[p["issue"]] = by_issue.get(p["issue"], 0) + 1
        print("by_issue", by_issue)

        # Sample wrong ones
        wrongs = [p for p in problems if p["issue"] == "wrong"]
        print("\nWRONG sample (first 15):")
        for p in wrongs[:15]:
            print(f"  {p['status']} {p['name']} {p['orderId']} {p['tracking']} -> {p['best']} score={p['score']}")

        taken = [p for p in problems if "taken" in p["issue"]]
        print("\nTAKEN sample (first 10):")
        for p in taken[:10]:
            print(f"  {p['issue']} {p['name']} {p['orderId']} cur={p['tracking']} best={p.get('best')} owners={p.get('owners')}")

        missing = [p for p in problems if p["issue"] == "missing"]
        print("\nMISSING:", len(missing))
        for p in missing:
            print(f"  {p['status']} {p['name']} {p['orderId']} -> {p['best']}")

        out = {
            "ok": ok,
            "by_issue": by_issue,
            "problems": problems,
        }
        (ROOT / "tmp_tracking_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print("wrote tmp_tracking_audit.json")

        # Hanjin check for a few wrong cases - open focus page
        # Use public hanjin tracking URL instead if focus needs login
        samples = wrongs[:5]
        hanjin_results = []
        if samples:
            ctx = b.contexts[0]
            hpage = ctx.new_page()
            for p in samples:
                for tr in [p["tracking"], p["best"]]:
                    url = f"https://www.hanjin.co.kr/kor/CMS/DeliveryMgr/WaybillResult.do?mCode=MN038&wblnumText2={tr}&schLang=KR"
                    try:
                        hpage.goto(url, wait_until="domcontentloaded", timeout=30000)
                        time.sleep(1.5)
                        body = hpage.inner_text("body")[:1500]
                        # try extract recipient-ish lines
                        hanjin_results.append({"tracking": tr, "forOrder": p["orderId"], "wingName": p["name"], "snippet": body[:500]})
                    except Exception as e:
                        hanjin_results.append({"tracking": tr, "error": str(e)[:120]})
            hpage.close()
            (ROOT / "tmp_hanjin_check.json").write_text(json.dumps(hanjin_results, ensure_ascii=False, indent=2), encoding="utf-8")
            print("hanjin samples written", len(hanjin_results))


if __name__ == "__main__":
    main()
