# -*- coding: utf-8 -*-
"""
Coupang Wing 운송장 수정 (주문번호 매칭).

대상 상태: 상품준비중(ACCEPT) / 배송지시(DEPARTURE) / 배송중(DELIVERING)
정답 송장: Desktop/운송장수정_v2_20260720.xlsx (주문번호 → 운송장번호)
보조: Desktop/재출력관리_합포장_*.xlsx (수취인+주소 → 운송장)

사용:
  python tmp_fix_tracking_by_order.py --plan-only
  python tmp_fix_tracking_by_order.py
  python tmp_fix_tracking_by_order.py --limit 5
"""
from __future__ import annotations

import json
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import openpyxl
from playwright.sync_api import Page, sync_playwright

CDP = "http://127.0.0.1:9233"
WING_URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
DESK = Path(r"C:\Users\user\OneDrive\Desktop")
ROOT = Path(__file__).resolve().parent
PLAN_FILE = ROOT / "tmp_tracking_fix_plan.json"
LOG_FILE = ROOT / "tmp_tracking_fix_log.json"

# form excel: 주문번호(2), 운송장번호(4) — Desktop에서 최신 파일 자동 탐색
FORM_XLSX: Path | None = None
# reprint excel fallback: name(19), addr(26), track(3)
REPRINT_XLSX: Path | None = None


def _find_desktop_xlsx(*needles: str) -> Path | None:
    cands = []
    for p in DESK.glob("*.xlsx"):
        name = p.name
        # Windows console/locale may mojibake Korean; also match ASCII parts
        if all(n in name for n in needles):
            cands.append(p)
    if not cands:
        return None
    cands.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    return cands[0]


def _find_form_excel() -> Path | None:
    # Prefer newest *v2*20260720*.xlsx / *v2*.xlsx with 주문번호+운송장 columns
    cands = sorted(DESK.glob("*v2*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    cands += sorted(DESK.glob("*20260720*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    seen = set()
    for p in cands:
        if p in seen:
            continue
        seen.add(p)
        try:
            wb = openpyxl.load_workbook(p, read_only=True)
            ws = wb.active
            row1 = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), None)
            row2 = next(ws.iter_rows(min_row=2, max_row=2, values_only=True), None)
            wb.close()
            if not row1 or len(row1) < 5:
                continue
            # form template: col2 orderId-like, col4 tracking-like
            if row2 and digits(row2[2]) and digits(row2[4]):
                return p
        except Exception:
            continue
    return None


def _find_reprint_excel() -> Path | None:
    cands = sorted(DESK.glob("*합포장*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    cands += sorted(DESK.glob("*재출력*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    cands += sorted(DESK.glob("*182231*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    seen = set()
    for p in cands:
        if p in seen:
            continue
        seen.add(p)
        try:
            wb = openpyxl.load_workbook(p, read_only=True)
            ws = wb.active
            row2 = next(ws.iter_rows(min_row=2, max_row=2, values_only=True), None)
            wb.close()
            if row2 and len(row2) > 26 and digits(row2[3]):
                return p
        except Exception:
            continue
    return None


def resolve_excels() -> tuple[Path | None, Path | None]:
    return _find_form_excel(), _find_reprint_excel()

API_STATUSES = (
    ("ACCEPT", "상품준비중"),
    ("DEPARTURE", "배송지시"),
    ("DELIVERING", "배송중"),
)
TRACKING_RE = re.compile(r"^46287283\d{4}$")

PLAN_ONLY = "--plan-only" in sys.argv
DRY_RUN = "--dry-run" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0


def log(msg: str) -> None:
    print(msg, flush=True)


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


def digits(s) -> str:
    if s is None:
        return ""
    if isinstance(s, float):
        s = int(s)
    return re.sub(r"\D", "", str(s))


def load_form_map() -> dict[str, str]:
    """orderId -> correct tracking (last row wins)."""
    global FORM_XLSX
    path = FORM_XLSX if FORM_XLSX and FORM_XLSX.exists() else _find_form_excel()
    FORM_XLSX = path
    if path is None or not path.exists():
        log("[warn] form excel missing (운송장수정*.xlsx)")
        return {}
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    out: dict[str, str] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        oid = digits(row[2])
        tr = digits(row[4])
        if oid and tr:
            out[oid] = tr
    wb.close()
    log(f"form excel: {path.name} → {len(out)} orderId maps")
    return out


def load_reprint_map() -> dict[str, str]:
    """name|addr -> tracking (last wins)."""
    global REPRINT_XLSX
    path = REPRINT_XLSX if REPRINT_XLSX and REPRINT_XLSX.exists() else _find_reprint_excel()
    REPRINT_XLSX = path
    if path is None or not path.exists():
        log("[warn] reprint excel missing")
        return {}
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    buckets: dict[str, list[str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        name = norm_name(row[19])
        addr = norm_addr(str(row[26] or ""))
        tr = digits(row[3])
        if name and addr and tr:
            buckets.setdefault(f"{name}|{addr}", []).append(tr)
    wb.close()
    out = {k: v[-1] for k, v in buckets.items()}
    log(f"reprint excel: {path.name} → {len(out)} name+addr maps")
    return out


def resolve_expected(
    order_id: str,
    name: str,
    addr: str,
    form_map: dict[str, str],
    reprint_map: dict[str, str],
) -> tuple[str | None, float, str]:
    if order_id in form_map:
        return form_map[order_id], 1.0, "order_id"
    n, a = norm_name(name), norm_addr(addr)
    exact = f"{n}|{a}"
    if exact in reprint_map:
        return reprint_map[exact], 0.95, "exact_name_addr"
    cands: list[tuple[str, float]] = []
    for key, tr in reprint_map.items():
        kn, ka = key.split("|", 1)
        if kn != n:
            continue
        sc = addr_score(a, ka)
        if sc >= 0.5:
            cands.append((tr, sc))
    if not cands:
        return None, 0.0, "no_match"
    cands.sort(key=lambda x: -x[1])
    if len(cands) > 1 and cands[0][1] - cands[1][1] < 0.08 and cands[0][1] < 0.9:
        return None, cands[0][1], "ambiguous"
    return cands[0][0], cands[0][1], "fuzzy_address"


JS_FETCH = """
async (args) => {
  const [status, startDate, endDate, nextId] = args;
  const condition = {
    nextShipmentBoxId: nextId, startDate, endDate,
    deliveryStatus: status,
    deliveryMethod: null, detailConditionKey: "NAME", detailConditionValue: null,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const r = await fetch(url, {credentials: 'include'});
  if (!r.ok) throw new Error('API ' + r.status);
  return await r.json();
}
"""

JS_FETCH_ORDER = """
async (args) => {
  const [oid, startDate, endDate] = args;
  const condition = {
    nextShipmentBoxId: null, startDate, endDate, deliveryStatus: null,
    deliveryMethod: null, detailConditionKey: "ORDER_ID", detailConditionValue: oid,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const r = await fetch(url, {credentials: 'include'});
  if (!r.ok) return null;
  const data = await r.json();
  return Array.isArray(data) && data.length ? data[0] : null;
}
"""


def api_fetch_all(page: Page, api_status: str) -> list[dict]:
    end = date.today()
    start = end - timedelta(days=30)
    all_items: list[dict] = []
    next_id = None
    for _ in range(80):
        batch = page.evaluate(JS_FETCH, [api_status, start.isoformat(), end.isoformat(), next_id])
        if not isinstance(batch, list) or not batch:
            break
        all_items.extend(batch)
        if len(batch) < 50:
            break
        next_id = batch[-1].get("shipmentBoxId")
    return all_items


def api_order(page: Page, order_id: str) -> dict | None:
    end = date.today()
    start = end - timedelta(days=30)
    try:
        return page.evaluate(JS_FETCH_ORDER, [order_id, start.isoformat(), end.isoformat()])
    except Exception:
        return None


def parse_api_item(item: dict, ui_status: str) -> dict:
    addr = f"{item.get('addr1', '')} {item.get('addr2', '')}".strip()
    phone = item.get("receiverMobile") or (item.get("safeNumberDto") or {}).get("safeNumber", "")
    return {
        "orderId": digits(item.get("orderId")),
        "recipient": item.get("receiverName") or "",
        "address": addr,
        "phone": phone,
        "tracking": digits(item.get("invoiceNumber")),
        "status": ui_status,
        "apiStatus": item.get("deliveryStatusCode"),
        "shipmentBoxId": str(item.get("shipmentBoxId") or ""),
    }


def build_plan(page: Page) -> dict:
    form_map = load_form_map()
    reprint_map = load_reprint_map()
    items: list[dict] = []
    skipped: list[dict] = []
    already_ok = 0

    for api_status, ui_status in API_STATUSES:
        orders = api_fetch_all(page, api_status)
        log(f"  API {ui_status}: {len(orders)}건")
        for raw in orders:
            wing = parse_api_item(raw, ui_status)
            expected, score, reason = resolve_expected(
                wing["orderId"], wing["recipient"], wing["address"], form_map, reprint_map
            )
            if not expected:
                skipped.append({**wing, "reason": reason, "score": score})
                continue
            if not TRACKING_RE.match(expected):
                skipped.append({**wing, "reason": "bad_format", "expected": expected})
                continue
            if wing["tracking"] == expected:
                already_ok += 1
                continue
            items.append({
                **wing,
                "expected": expected,
                "matchScore": score,
                "matchReason": reason,
                "problem": "missing" if not wing["tracking"] else "wrong",
            })

    by_oid: dict[str, dict] = {}
    for p in items:
        oid = p["orderId"]
        if oid not in by_oid or p["matchScore"] > by_oid[oid]["matchScore"]:
            by_oid[oid] = p
    items = sorted(by_oid.values(), key=lambda x: (x["status"], x["orderId"]))
    if LIMIT:
        items = items[:LIMIT]

    plan = {
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "toFix": len(items),
        "alreadyOk": already_ok,
        "skipped": len(skipped),
        "missing": sum(1 for x in items if x["problem"] == "missing"),
        "wrong": sum(1 for x in items if x["problem"] == "wrong"),
        "byStatus": {
            s: sum(1 for x in items if x["status"] == s)
            for _, s in API_STATUSES
        },
        "items": items,
        "skippedSample": skipped[:30],
    }
    return plan


def dismiss_modals(page: Page) -> None:
    try:
        page.evaluate(
            "() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인','Close'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }"
        )
        time.sleep(0.25)
    except Exception:
        pass


def click_btn(page: Page, text: str) -> bool:
    try:
        return bool(
            page.evaluate(
                "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
                text,
            )
        )
    except Exception:
        return False


def search_order_ui(page: Page, order_id: str, ui_status: str) -> bool:
    """Filter by status + order ID so the target row is visible."""
    dismiss_modals(page)
    if "delivery/management" not in page.url:
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
    dismiss_modals(page)
    click_btn(page, "초기화")
    time.sleep(0.8)
    dismiss_modals(page)
    click_btn(page, "지난 30일")
    time.sleep(0.3)
    page.evaluate(
        "(s) => { const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s); if(t) t.click(); }",
        ui_status,
    )
    time.sleep(0.2)

    setup = page.evaluate(
        """(oid) => {
            const sel = [...document.querySelectorAll('select')].find(s =>
              [...s.options].some(o => (o.text||'').includes('주문번호'))
            );
            if (!sel) return {error:'no_select'};
            const opt = [...sel.options].find(o => (o.text||'').includes('주문번호'));
            sel.value = opt.value;
            sel.dispatchEvent(new Event('change', {bubbles:true}));
            let inp = null;
            let p = sel.parentElement;
            for (let i=0; i<8 && p; i++) {
              inp = [...p.querySelectorAll('input[type=text]')].find(el => el.offsetParent);
              if (inp) break;
              p = p.parentElement;
            }
            if (!inp) {
              const inputs = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent);
              inp = inputs.find(i => !(i.placeholder||'').includes('검색어')) || inputs[0];
            }
            if (!inp) return {error:'no_input'};
            inp.focus();
            inp.value = oid;
            inp.dispatchEvent(new Event('input', {bubbles:true}));
            inp.dispatchEvent(new Event('change', {bubbles:true}));
            return {ok:true, value: inp.value};
        }""",
        order_id,
    )
    if not setup or setup.get("error"):
        return False
    click_btn(page, "검색")
    time.sleep(3.5)
    dismiss_modals(page)
    return page.evaluate(
        "(oid) => !![...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid))",
        order_id,
    )


def fix_row(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)
    time.sleep(0.2)
    page.evaluate(
        "() => { [...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb => { if (cb.checked) cb.click(); }); }"
    )
    time.sleep(0.15)
    page.evaluate(
        """(oid) => {
          const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
          if (!row) return false;
          row.scrollIntoView({block:'center'});
          const cb = row.querySelector('input[type=checkbox]');
          if (cb && !cb.checked) cb.click();
          return true;
        }""",
        order_id,
    )
    time.sleep(0.35)
    page.evaluate(
        """(oid) => {
          const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
          const td = row && [...row.querySelectorAll('td')][4];
          const icon = td && (td.querySelector('i.wing-web-component') || td.querySelector('i') || td.querySelector('[class*=edit]'));
          if (icon) { icon.click(); return 'icon'; }
          if (td) { td.click(); return 'td'; }
          return null;
        }""",
        order_id,
    )
    time.sleep(1.0)

    filled = False
    try:
        row = page.locator("table tbody tr").filter(has_text=order_id).first
        inp = row.locator("td").nth(4).locator("input[type=text]")
        inp.wait_for(state="visible", timeout=4000)
        inp.click(force=True)
        inp.fill("")
        inp.fill(new_tracking, force=True)
        inp.press("Tab")
        filled = True
    except Exception:
        filled = bool(
            page.evaluate(
                """(args) => {
                  const [oid, tracking] = args;
                  const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
                  const inp = row && row.querySelector('td input[type=text]');
                  if (!inp) return false;
                  inp.focus();
                  inp.value = tracking;
                  inp.dispatchEvent(new Event('input', {bubbles:true}));
                  inp.dispatchEvent(new Event('change', {bubbles:true}));
                  return true;
                }""",
                [order_id, new_tracking],
            )
        )
    if not filled:
        return {"orderId": order_id, "error": "no_input"}

    if DRY_RUN:
        return {"orderId": order_id, "dryRun": True, "expected": new_tracking, "ok": True}

    time.sleep(0.4)
    if not click_btn(page, "선택 송장수정"):
        return {"orderId": order_id, "error": "save_button_unavailable"}

    time.sleep(3.2)
    modal = page.evaluate(
        """() => [...document.querySelectorAll('[role=dialog], [data-wuic-props*=modal], .modal')]
            .filter(el => el.offsetParent)
            .map(el => (el.innerText || '').trim())
            .join(' | ')"""
    )
    dismiss_modals(page)
    time.sleep(0.8)

    info = api_order(page, order_id)
    current = digits((info or {}).get("invoiceNumber"))
    ok = current == new_tracking
    return {
        "orderId": order_id,
        "expected": new_tracking,
        "currentAfter": current,
        "ok": ok,
        "modal": (modal or "")[:250],
        "error": None if ok else "verify_failed",
    }


def execute_plan(page: Page, plan: dict) -> list[dict]:
    results: list[dict] = []
    items = plan["items"]
    for i, item in enumerate(items, 1):
        oid = item["orderId"]
        expected = item["expected"]
        status = item["status"]
        log(
            f"[{i}/{len(items)}] {status} {item['recipient']} {oid} "
            f"{item.get('tracking') or '(없음)'} -> {expected} ({item['matchReason']})"
        )
        try:
            found = search_order_ui(page, oid, status)
            if not found:
                # try without relying on status radio if UI differs
                found = search_order_ui(page, oid, status)
            if not found:
                results.append({**item, "ok": False, "error": "not_found_in_ui"})
                log("    -> FAIL not_found_in_ui")
                continue
            res = fix_row(page, oid, expected)
            if not res.get("ok") and not res.get("dryRun") and res.get("error") == "no_input":
                dismiss_modals(page)
                time.sleep(0.5)
                search_order_ui(page, oid, status)
                res = fix_row(page, oid, expected)
            results.append({**item, **res})
            log(f"    -> {'OK' if res.get('ok') else 'FAIL'} after={res.get('currentAfter','')} {res.get('error') or ''}")
            if res.get("modal"):
                log(f"       modal: {res['modal'][:100]}")
        except Exception as exc:
            results.append({**item, "ok": False, "error": str(exc)[:200]})
            log(f"    -> EXC {exc}")
            dismiss_modals(page)
        time.sleep(0.6)
    return results


def audit(page: Page, form_map: dict[str, str], reprint_map: dict[str, str]) -> dict:
    mismatches = []
    matched = 0
    for api_status, ui_status in API_STATUSES:
        for raw in api_fetch_all(page, api_status):
            wing = parse_api_item(raw, ui_status)
            expected, score, reason = resolve_expected(
                wing["orderId"], wing["recipient"], wing["address"], form_map, reprint_map
            )
            if not expected or not TRACKING_RE.match(expected):
                continue
            if wing["tracking"] == expected:
                matched += 1
            else:
                mismatches.append({**wing, "expected": expected, "reason": reason})
    return {"matched": matched, "mismatches": len(mismatches), "items": mismatches[:50]}


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = next((pg for pg in ctx.pages if "wing.coupang.com" in pg.url), None)
        if page is None:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
        dismiss_modals(page)

        log("=== PLAN ===")
        plan = build_plan(page)
        PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        log(
            f"toFix={plan['toFix']} (missing={plan['missing']} wrong={plan['wrong']}) "
            f"alreadyOk={plan['alreadyOk']} skipped={plan['skipped']}"
        )
        log(f"byStatus={plan['byStatus']}")

        if PLAN_ONLY:
            log(f"plan saved: {PLAN_FILE}")
            return 0
        if not plan["items"]:
            log("수정할 건 없음")
            return 0

        log("\n=== EXECUTE ===")
        results = execute_plan(page, plan)
        ok_n = sum(1 for r in results if r.get("ok"))
        log(f"done: OK {ok_n}/{len(results)}")

        log("\n=== AUDIT ===")
        form_map = load_form_map()
        reprint_map = load_reprint_map()
        aud = audit(page, form_map, reprint_map)
        log(f"audit matched={aud['matched']} mismatches={aud['mismatches']}")

        LOG_FILE.write_text(
            json.dumps({"plan": plan, "results": results, "audit": aud}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(f"log: {LOG_FILE}")
        return 0 if aud["mismatches"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
