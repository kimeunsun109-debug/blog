# -*- coding: utf-8 -*-
"""
Wing 운송장 수정 — API 직접 호출 (validate + apply isModify=true).

상태: 상품준비중(INSTRUCT) / 배송지시(DEPARTURE) / 배송중(DELIVERING)
정답: 재출력관리_합포장 엑셀 + 운송장수정_v2

  python tmp_fix_tracking_api.py --plan-only
  python tmp_fix_tracking_api.py --limit 3
  python tmp_fix_tracking_api.py
  python tmp_fix_tracking_api.py --dry-run
"""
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
WING_URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
DESK = Path(r"C:\Users\user\OneDrive\Desktop")
ROOT = Path(__file__).resolve().parent
PLAN_FILE = ROOT / "tmp_tracking_fix_plan.json"
LOG_FILE = ROOT / "tmp_tracking_fix_log.json"

API_STATUSES = (
    ("INSTRUCT", "상품준비중"),
    ("DEPARTURE", "배송지시"),
    ("DELIVERING", "배송중"),
)
TRACKING_RE = re.compile(r"^46287283\d{4}$")
PLAN_ONLY = "--plan-only" in sys.argv
DRY_RUN = "--dry-run" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0

VALIDATE_URL = "/tenants/sfl-portal/delivery/management/update/validate/normal"
APPLY_URL = "/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true"


def log(msg: str) -> None:
    print(msg, flush=True)


def digits(s) -> str:
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def norm_addr(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def addr_score(a: str, b: str) -> float:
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


def find_reprint() -> Path | None:
    for p in sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime):
        return p
    return None


def load_oid_map() -> dict[str, str]:
    out = {}
    for p in DESK.glob("*v2*.xlsx"):
        wb = openpyxl.load_workbook(p, read_only=True)
        ws = wb.active
        for row in ws.iter_rows(min_row=2, values_only=True):
            oid, tr = digits(row[2] if len(row) > 2 else ""), digits(row[4] if len(row) > 4 else "")
            if oid and tr:
                out[oid] = tr
        wb.close()
    return out


def load_reprint_map() -> dict[str, str]:
    path = find_reprint()
    if not path:
        return {}
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    buckets: dict[str, list[str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        name, addr, tr = norm_name(row[19]), norm_addr(str(row[26] or "")), digits(row[3])
        if name and addr and tr:
            buckets.setdefault(f"{name}|{addr}", []).append(tr)
    wb.close()
    log(f"reprint {path.name}: {len(buckets)}")
    return {k: v[-1] for k, v in buckets.items()}


def resolve_expected(oid, name, addr, oid_map, reprint):
    if oid in oid_map:
        return oid_map[oid], 1.0, "order_id"
    n, a = norm_name(name), norm_addr(addr)
    exact = f"{n}|{a}"
    if exact in reprint:
        return reprint[exact], 0.95, "exact"
    cands = []
    for key, tr in reprint.items():
        kn, ka = key.split("|", 1)
        if kn != n:
            continue
        sc = addr_score(a, ka)
        if sc >= 0.5:
            cands.append((tr, sc))
    if not cands:
        return None, 0.0, "no_match"
    cands.sort(key=lambda x: -x[1])
    if len(cands) > 1 and cands[0][1] < 0.9 and cands[0][1] - cands[1][1] < 0.08:
        return None, cands[0][1], "ambiguous"
    return cands[0][0], cands[0][1], "fuzzy"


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
  const r = await fetch(url, {credentials:'include'});
  if (!r.ok) throw new Error('API '+r.status);
  return await r.json();
}
"""

JS_ORDER = """
async (oid) => {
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
  return Array.isArray(data) && data[0] ? data[0] : null;
}
"""

JS_APPLY = """
async (args) => {
  const [payload, dryRun] = args;
  const headers = {'Content-Type':'application/json'};
  const validateUrl = '/tenants/sfl-portal/delivery/management/update/validate/normal';
  const applyUrl = '/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true';
  const v = await fetch(validateUrl, {method:'POST', credentials:'include', headers, body: JSON.stringify(payload)});
  const vText = await v.text();
  let vJson = null;
  try { vJson = JSON.parse(vText); } catch(e) { vJson = vText.slice(0,500); }
  if (!v.ok) return {ok:false, stage:'validate', status:v.status, body:vJson};
  if (dryRun) return {ok:true, stage:'validate', dryRun:true, body:vJson};
  const a = await fetch(applyUrl, {method:'POST', credentials:'include', headers, body: JSON.stringify(payload)});
  const aText = await a.text();
  let aJson = null;
  try { aJson = JSON.parse(aText); } catch(e) { aJson = aText.slice(0,500); }
  return {ok:a.ok, stage:'apply', status:a.status, validate:vJson, body:aJson};
}
"""


def api_fetch_all(page, status: str) -> list[dict]:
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


def build_plan(page) -> dict:
    oid_map, reprint = load_oid_map(), load_reprint_map()
    items, skipped, ok_n = [], [], 0
    for api_status, ui_status in API_STATUSES:
        orders = api_fetch_all(page, api_status)
        log(f"API {ui_status}: {len(orders)}")
        for raw in orders:
            oid = digits(raw.get("orderId"))
            name = raw.get("receiverName") or ""
            addr = f"{raw.get('addr1','')} {raw.get('addr2','')}".strip()
            cur = digits(raw.get("invoiceNumber"))
            expected, score, reason = resolve_expected(oid, name, addr, oid_map, reprint)
            if not expected or not TRACKING_RE.match(expected):
                skipped.append({"orderId": oid, "name": name, "reason": reason})
                continue
            if cur == expected:
                ok_n += 1
                continue
            items.append(
                {
                    "orderId": oid,
                    "shipmentBoxId": raw.get("shipmentBoxId"),
                    "recipient": name,
                    "address": addr,
                    "tracking": cur,
                    "expected": expected,
                    "deliverCode": raw.get("deliverCode") or "HANJIN",
                    "deliverName": raw.get("deliverName") or "한진택배",
                    "plannedShippingDate": raw.get("updatedPlannedShippingDate"),
                    "status": ui_status,
                    "apiStatus": api_status,
                    "matchScore": score,
                    "matchReason": reason,
                    "problem": "missing" if not cur else "wrong",
                }
            )
    by = {it["orderId"]: it for it in items}
    items = sorted(by.values(), key=lambda x: (x["status"], x["orderId"]))
    if LIMIT:
        items = items[:LIMIT]
    return {
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "toFix": len(items),
        "alreadyOk": ok_n,
        "skipped": len(skipped),
        "missing": sum(1 for x in items if x["problem"] == "missing"),
        "wrong": sum(1 for x in items if x["problem"] == "wrong"),
        "byStatus": {s: sum(1 for x in items if x["status"] == s) for _, s in API_STATUSES},
        "items": items,
    }


def make_payload(item: dict) -> list[dict]:
    return [
        {
            "orderId": int(item["orderId"]) if str(item["orderId"]).isdigit() else item["orderId"],
            "shipmentBoxId": item["shipmentBoxId"],
            "deliverCode": item.get("deliverCode") or "HANJIN",
            "deliverName": item.get("deliverName") or "한진택배",
            "invoiceNumber": item["expected"],
            "plannedShippingDate": item.get("plannedShippingDate"),
            "splitItems": [],
        }
    ]


def apply_one(page, item: dict) -> dict:
    payload = make_payload(item)
    if DRY_RUN:
        res = page.evaluate(JS_APPLY, [payload, True])
        return {
            "orderId": item["orderId"],
            "expected": item["expected"],
            "ok": bool(res.get("ok")),
            "dryRun": True,
            "api": res,
            "error": None if res.get("ok") else "validate_failed",
        }

    res = page.evaluate(JS_APPLY, [payload, False])
    time.sleep(0.4)
    after = page.evaluate(JS_ORDER, item["orderId"])
    current = digits((after or {}).get("invoiceNumber"))
    ok = current == item["expected"]
    return {
        "orderId": item["orderId"],
        "expected": item["expected"],
        "currentAfter": current,
        "ok": ok,
        "api": {
            "stage": res.get("stage"),
            "status": res.get("status"),
            "validate": _short(res.get("validate")),
            "body": _short(res.get("body")),
        },
        "error": None if ok else ("api_failed" if not res.get("ok") else "verify_failed"),
    }


def _short(obj):
    if obj is None:
        return None
    s = json.dumps(obj, ensure_ascii=False, default=str)
    return json.loads(s) if len(s) < 1500 else s[:1500]


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        log("=== PLAN ===")
        plan = build_plan(page)
        PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        log(
            f"toFix={plan['toFix']} missing={plan['missing']} wrong={plan['wrong']} "
            f"ok={plan['alreadyOk']} skipped={plan['skipped']} by={plan['byStatus']}"
        )
        if PLAN_ONLY or not plan["items"]:
            return 0

        log("=== EXECUTE via API ===")
        results = []
        for i, item in enumerate(plan["items"], 1):
            log(
                f"[{i}/{plan['toFix']}] {item['status']} {item['recipient']} {item['orderId']} "
                f"{item['tracking'] or '(없음)'} -> {item['expected']}"
            )
            try:
                res = apply_one(page, item)
            except Exception as exc:
                res = {"orderId": item["orderId"], "ok": False, "error": str(exc)[:200]}
            results.append({**item, **res})
            log(
                f"    -> {'OK' if res.get('ok') else 'FAIL'} "
                f"after={res.get('currentAfter','')} {res.get('error') or ''}"
            )
            time.sleep(0.25)

        ok_n = sum(1 for r in results if r.get("ok"))
        log(f"\nDONE OK {ok_n}/{len(results)}")
        LOG_FILE.write_text(
            json.dumps({"plan": plan, "results": results}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(f"log: {LOG_FILE}")
        return 0 if ok_n == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
