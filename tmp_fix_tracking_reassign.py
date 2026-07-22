# -*- coding: utf-8 -*-
"""
Wing 운송장 수정 — 이름+우편번호로 재출력 엑셀 매칭 후
점유 충돌은 임시번호로 순환/체인을 풀어 API(isModify)로 수정.

  python tmp_fix_tracking_reassign.py --plan-only
  python tmp_fix_tracking_reassign.py --limit 5
  python tmp_fix_tracking_reassign.py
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

API_STATUSES = ("INSTRUCT", "DEPARTURE", "DELIVERING")
TRACKING_RE = re.compile(r"^46287283\d{4}$")
PLAN_ONLY = "--plan-only" in sys.argv
DRY_RUN = "--dry-run" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0


def log(msg: str) -> None:
    print(msg, flush=True)


def digits(s) -> str:
    if s is None:
        return ""
    if isinstance(s, (int, float)):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def load_reprint_by_name_zip() -> tuple[dict[str, str], set[str]]:
    path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)), None)
    if not path:
        raise FileNotFoundError("reprint excel not found")
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    out: dict[str, str] = {}
    all_tr: set[str] = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        tr, name, zipc = digits(row[3]), str(row[19] or "").strip(), digits(row[25])
        if tr:
            all_tr.add(tr)
        if name and zipc and tr:
            key = f"{name}|{zipc}"
            if key in out and out[key] != tr:
                out[key] = ""  # ambiguous
            else:
                out[key] = tr
    wb.close()
    out = {k: v for k, v in out.items() if v}
    log(f"reprint {path.name}: keys={len(out)} trackings={len(all_tr)}")
    return out, all_tr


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
    deliveryMethod: null, detailConditionKey: 'ORDER_ID', detailConditionValue: String(oid),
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
async (payload) => {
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
  let vj; try { vj = JSON.parse(vt); } catch(e) { vj = vt.slice(0,800); }
  if (!v.ok) return {ok:false, stage:'validate', status:v.status, body:vj};
  const a = await fetch('/tenants/sfl-portal/delivery/management/update/apply/invoice?isModify=true', {
    method:'POST', credentials:'include', headers, body: JSON.stringify(payload)
  });
  const at = await a.text();
  let aj; try { aj = JSON.parse(at); } catch(e) { aj = at.slice(0,800); }
  const success = a.ok && Array.isArray(aj) && aj[0] && aj[0].success === true;
  return {ok:success, stage:'apply', status:a.status, validate:vj, body:aj};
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


def make_temps(used: set[str], desired: set[str], n: int = 30) -> list[str]:
    """Generate unused Hanjin-looking temps not in used/desired."""
    banned = set(used) | set(desired)
    temps = []
    # use high range unlikely to collide
    for i in range(9900, 10000):
        tr = f"46287283{i:04d}"
        if tr not in banned and TRACKING_RE.match(tr):
            temps.append(tr)
        if len(temps) >= n:
            break
    if len(temps) < n:
        for i in range(0, 9999):
            tr = f"46287289{i:04d}"
            if len(tr) == 12 and tr not in banned:
                temps.append(tr)
            if len(temps) >= n:
                break
    return temps


def build_items(page, reprint: dict[str, str]) -> list[dict]:
    items = []
    for status in API_STATUSES:
        for raw in api_fetch_all(page, status):
            oid = digits(raw.get("orderId"))
            name = raw.get("receiverName") or ""
            zipc = digits(raw.get("postCode"))
            cur = digits(raw.get("invoiceNumber"))
            exp = reprint.get(f"{name}|{zipc}")
            if not exp or not TRACKING_RE.match(exp):
                continue
            items.append(
                {
                    "orderId": oid,
                    "shipmentBoxId": raw.get("shipmentBoxId"),
                    "recipient": name,
                    "zip": zipc,
                    "tracking": cur,
                    "expected": exp,
                    "deliverCode": raw.get("deliverCode") or "HANJIN",
                    "deliverName": raw.get("deliverName") or "한진택배",
                    "status": status,
                    "problem": "missing" if not cur else ("wrong" if cur != exp else "ok"),
                }
            )
    return items


def build_ops(items: list[dict], temps: list[str]) -> list[dict]:
    """Return ordered list of {orderId, to} operations to reach expected."""
    by_oid = {it["orderId"]: it for it in items}
    todo = {it["orderId"]: it for it in items if it["problem"] != "ok"}
    holder = {it["tracking"]: it["orderId"] for it in items if it["tracking"]}

    # Live mutable state
    cur = {oid: it["tracking"] for oid, it in by_oid.items()}
    exp = {oid: it["expected"] for oid, it in todo.items()}

    def refresh_holder():
        h = {}
        for oid, tr in cur.items():
            if tr:
                h[tr] = oid
        return h

    ops = []
    temp_i = 0
    resolved = set()

    def assign(oid: str, new_tr: str, note: str):
        nonlocal holder
        old = cur.get(oid) or ""
        if old == new_tr:
            return
        ops.append(
            {
                "orderId": oid,
                "name": by_oid[oid]["recipient"],
                "from": old,
                "to": new_tr,
                "note": note,
                "box": by_oid[oid]["shipmentBoxId"],
                "deliverCode": by_oid[oid]["deliverCode"],
                "deliverName": by_oid[oid]["deliverName"],
                "finalExpected": exp.get(oid),
            }
        )
        # free old
        if old and holder.get(old) == oid:
            del holder[old]
        cur[oid] = new_tr
        if new_tr:
            holder[new_tr] = oid

    # Iteratively assign when desired is free
    changed = True
    guard = 0
    while todo and guard < 500:
        guard += 1
        changed = False
        holder = refresh_holder()
        for oid in list(todo):
            want = exp[oid]
            who = holder.get(want)
            if who is None:
                assign(oid, want, "free")
                resolved.add(oid)
                todo.pop(oid, None)
                changed = True
            elif who == oid:
                # already correct in state
                resolved.add(oid)
                todo.pop(oid, None)
                changed = True
        if changed:
            continue

        # Break a cycle or blocked chain with temp
        if not todo:
            break
        # Find cycle starting from any todo
        start = next(iter(todo))
        path = []
        seen = {}
        x = start
        holder = refresh_holder()
        while x is not None and x in todo and x not in seen:
            seen[x] = len(path)
            path.append(x)
            want = exp[x]
            x = holder.get(want)
        if x is not None and x in seen:
            cycle = path[seen[x] :]
            # break cycle
            if temp_i >= len(temps):
                raise RuntimeError("not enough temps")
            temp = temps[temp_i]
            temp_i += 1
            head = cycle[0]
            assign(head, temp, f"break_cycle_temp len={len(cycle)}")
            # now rotate: each wants previous's old; iteratively free should work next loop
            changed = True
            continue

        # Chain ending at outsider (correct order holding desired) — steal not allowed.
        # Move the blocked order? Can't. Mark as conflict.
        # Try: if chain ends at outsider, move outsider's number only if outsider is also wrong... 
        # For outsider correct: skip head with conflict note by parking head on temp and leave
        # Actually for shift chain A->B->C->outsider(correct with A's number?):
        # If outsider has what A wants and outsider is correct, excel says outsider should have that number — A matched wrong.
        # Mark remaining as conflicts and stop.
        break

    conflicts = []
    for oid, it in todo.items():
        conflicts.append(
            {
                "orderId": oid,
                "name": it["recipient"],
                "tracking": cur.get(oid),
                "expected": exp[oid],
                "holder": refresh_holder().get(exp[oid]),
            }
        )

    # Final pass: anyone on temp who still needs final expected
    holder = refresh_holder()
    for oid, it in by_oid.items():
        if oid not in exp:
            continue
        if cur.get(oid) != exp[oid] and holder.get(exp[oid]) is None:
            assign(oid, exp[oid], "final_from_temp")

    return ops, conflicts


def apply_op(page, op: dict) -> dict:
    payload = [
        {
            "orderId": int(op["orderId"]),
            "shipmentBoxId": op["box"],
            "deliverCode": op["deliverCode"],
            "deliverName": op["deliverName"],
            "invoiceNumber": op["to"],
            "plannedShippingDate": None,
            "splitItems": [],
        }
    ]
    if DRY_RUN:
        return {"ok": True, "dryRun": True, "op": op}
    res = page.evaluate(JS_APPLY, payload)
    time.sleep(0.35)
    after = page.evaluate(JS_ORDER, op["orderId"])
    current = digits((after or {}).get("invoiceNumber"))
    ok = current == op["to"] and res.get("ok")
    return {
        "ok": ok,
        "currentAfter": current,
        "api": res,
        "error": None if ok else (res.get("body") if not res.get("ok") else "verify_failed"),
    }


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(2)

        reprint, all_tr = load_reprint_by_name_zip()
        items = build_items(page, reprint)
        ok_n = sum(1 for it in items if it["problem"] == "ok")
        todo_items = [it for it in items if it["problem"] != "ok"]
        log(f"matched={len(items)} ok={ok_n} toFix={len(todo_items)}")

        used = {it["tracking"] for it in items if it["tracking"]}
        desired = {it["expected"] for it in items}
        temps = make_temps(used, desired, n=max(20, len(todo_items) // 2 + 5))
        log(f"temps available={len(temps)} sample={temps[:3]}")

        ops, conflicts = build_ops(items, temps)
        if LIMIT:
            # only first N final-target orders' ops — keep full ops for correctness; limit final unique orders
            pass

        plan = {
            "created": time.strftime("%Y-%m-%d %H:%M:%S"),
            "matched": len(items),
            "alreadyOk": ok_n,
            "toFix": len(todo_items),
            "ops": len(ops),
            "conflicts": conflicts,
            "items": todo_items,
            "operations": ops,
        }
        PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        log(f"ops={len(ops)} conflicts={len(conflicts)}")
        if conflicts:
            for c in conflicts[:10]:
                log(f"  CONFLICT {c['name']} {c['orderId']} want={c['expected']} held_by={c['holder']}")

        if PLAN_ONLY:
            return 0

        # Optionally limit number of ops for testing
        run_ops = ops[:LIMIT] if LIMIT else ops
        log(f"=== EXECUTE {len(run_ops)} ops ===")
        results = []
        for i, op in enumerate(run_ops, 1):
            log(f"[{i}/{len(run_ops)}] {op['name']} {op['orderId']} {op['from'] or '(없음)'} -> {op['to']} ({op['note']})")
            try:
                res = apply_op(page, op)
            except Exception as exc:
                res = {"ok": False, "error": str(exc)[:200]}
            results.append({**op, **res})
            log(f"    -> {'OK' if res.get('ok') else 'FAIL'} {res.get('currentAfter','')} {res.get('error') or ''}")
            if not res.get("ok"):
                # stop on failure to avoid deeper mess
                log("STOP on failure")
                break

        ok_ops = sum(1 for r in results if r.get("ok"))
        log(f"\nDONE OK {ok_ops}/{len(results)}")

        # Final audit
        items2 = build_items(page, reprint)
        still = [it for it in items2 if it["problem"] != "ok"]
        log(f"REAUDIT still wrong/missing={len(still)} ok={sum(1 for it in items2 if it['problem']=='ok')}")
        LOG_FILE.write_text(
            json.dumps({"plan": plan, "results": results, "still": still}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(f"log: {LOG_FILE}")
        return 0 if not still and ok_ops == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
