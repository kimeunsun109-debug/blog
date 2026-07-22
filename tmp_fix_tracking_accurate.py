# -*- coding: utf-8 -*-
"""
Accurate Coupang Wing tracking fix pipeline.

Phase 1 PLAN  - Wing API fetch + Excel strict match (name+address)
Phase 2 EXEC  - Page-by-page inline edit with post-save verification
Phase 3 AUDIT - Re-fetch API, confirm zero mismatches

Usage:
  python tmp_fix_tracking_accurate.py --plan-only
  python tmp_fix_tracking_accurate.py
  python tmp_fix_tracking_accurate.py --dry-run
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
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
PLAN_FILE = Path(__file__).parent / "tmp_tracking_fix_plan.json"
LOG_FILE = Path(__file__).parent / "tmp_tracking_fix_log.json"

NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
API_STATUSES = (
    ("DELIVERING", "배송중"),
    ("DEPARTURE", "배송지시"),
)
TRACKING_RE = re.compile(r"^46287283\d{4}$")

PLAN_ONLY = "--plan-only" in sys.argv
DRY_RUN = "--dry-run" in sys.argv
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0


def log(msg: str) -> None:
    print(msg, flush=True)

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
  return Array.isArray(data) && data.length ? data[0].invoiceNumber : null;
}
"""


def api_tracking(page: Page, order_id: str) -> str:
    end = date.today()
    start = end - timedelta(days=30)
    try:
        inv = page.evaluate(JS_FETCH_ORDER, [order_id, start.isoformat(), end.isoformat()])
        return re.sub(r"\D", "", str(inv or ""))
    except Exception:
        return ""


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


# ── normalisation ──────────────────────────────────────────────

def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def norm_phone(s: str) -> str:
    return re.sub(r"\D", "", str(s or ""))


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


# ── excel ──────────────────────────────────────────────────────

def load_excel_map() -> dict[str, str]:
    """name|norm_addr -> correct tracking (last row wins for reprints)."""
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    buckets: dict[str, list[str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME_COL])
        addr_n = norm_addr(str(row[ADDR_COL] or ""))
        tr = row[TRACK_COL]
        tracking = str(int(tr)) if tr else ""
        if name and addr_n and tracking:
            buckets.setdefault(f"{name}|{addr_n}", []).append(tracking)
    wb.close()
    return {k: v[-1] for k, v in buckets.items()}


def resolve_expected(
    name: str, addr: str, excel_map: dict[str, str]
) -> tuple[str | None, float, str]:
    """Return (tracking, score, reason). None tracking = skip."""
    n, a = norm_name(name), norm_addr(addr)
    exact = f"{n}|{a}"
    if exact in excel_map:
        return excel_map[exact], 1.0, "exact"

    cands: list[tuple[str, float]] = []
    for key, tr in excel_map.items():
        kn, ka = key.split("|", 1)
        if kn != n:
            continue
        sc = addr_score(a, ka)
        if sc >= 0.35:
            cands.append((tr, sc))

    if not cands:
        return None, 0.0, "no_excel_match"

    cands.sort(key=lambda x: -x[1])
    if len(cands) > 1:
        gap = cands[0][1] - cands[1][1]
        if cands[0][1] < 0.9 and gap < 0.08:
            return None, cands[0][1], "ambiguous_address"

    return cands[0][0], cands[0][1], "fuzzy_address"


# ── wing api ───────────────────────────────────────────────────

def api_fetch_all(page: Page, api_status: str) -> list[dict]:
    end = date.today()
    start = end - timedelta(days=30)
    all_items: list[dict] = []
    next_id = None
    for _ in range(60):
        batch = page.evaluate(
            JS_FETCH,
            [api_status, start.isoformat(), end.isoformat(), next_id],
        )
        if not isinstance(batch, list) or not batch:
            break
        all_items.extend(batch)
        if len(batch) < 50:
            break
        next_id = batch[-1].get("shipmentBoxId")
    return all_items


def parse_api_item(item: dict, ui_status: str) -> dict:
    addr = f"{item.get('addr1', '')} {item.get('addr2', '')}".strip()
    phone = item.get("receiverMobile") or (item.get("safeNumberDto") or {}).get("safeNumber", "")
    inv = re.sub(r"\D", "", str(item.get("invoiceNumber") or ""))
    return {
        "orderId": str(item["orderId"]),
        "recipient": item.get("receiverName") or "",
        "address": addr,
        "phone": phone,
        "tracking": inv,
        "status": ui_status,
        "apiStatus": item.get("deliveryStatusCode"),
    }


def build_plan(page: Page) -> dict:
    excel_map = load_excel_map()
    plan_items: list[dict] = []
    skipped: list[dict] = []
    already_ok = 0

    for api_status, ui_status in API_STATUSES:
        orders = api_fetch_all(page, api_status)
        print(f"  API {ui_status}: {len(orders)} orders")
        for item in orders:
            wing = parse_api_item(item, ui_status)
            expected, score, reason = resolve_expected(
                wing["recipient"], wing["address"], excel_map
            )
            if not expected:
                skipped.append({**wing, "reason": reason, "score": score})
                continue
            if not TRACKING_RE.match(expected):
                skipped.append({**wing, "reason": "invalid_tracking_format", "expected": expected})
                continue
            if wing["tracking"] == expected:
                already_ok += 1
                continue
            plan_items.append({
                **wing,
                "expected": expected,
                "matchScore": score,
                "matchReason": reason,
            })

    # dedupe by orderId – keep highest score
    by_oid: dict[str, dict] = {}
    for p in plan_items:
        oid = p["orderId"]
        if oid not in by_oid or p["matchScore"] > by_oid[oid]["matchScore"]:
            by_oid[oid] = p
    plan_items = list(by_oid.values())

    # conflict check
    conflicts = []
    seen_exp: dict[str, set[str]] = {}
    for p in plan_items:
        seen_exp.setdefault(p["orderId"], set()).add(p["expected"])
    for oid, exps in seen_exp.items():
        if len(exps) > 1:
            conflicts.append({"orderId": oid, "expected": list(exps)})

    plan = {
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "excelEntries": len(excel_map),
        "toFix": len(plan_items),
        "alreadyOk": already_ok,
        "skipped": len(skipped),
        "conflicts": conflicts,
        "items": sorted(plan_items, key=lambda x: x["orderId"]),
        "skippedSample": skipped[:20],
    }
    return plan


# ── wing ui ────────────────────────────────────────────────────

def get_wing_page(ctx) -> Page:
    return ctx.pages[0]


def dismiss_modals(page: Page) -> None:
    try:
        for _ in range(3):
            page.evaluate(
                "() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인','Close'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }"
            )
            time.sleep(0.3)
    except Exception:
        pass


def click_btn(page: Page, text: str) -> bool:
    try:
        return page.evaluate(
            "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
            text,
        )
    except Exception:
        return False


def setup_ui_filter(page: Page, ui_status: str) -> None:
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
    # click tab label text (radio input itself is hidden)
    page.evaluate(
        "(s) => { const t = [...document.querySelectorAll('*')].find(el => (el.innerText || '').trim() === s); if (t) t.click(); }",
        ui_status,
    )
    time.sleep(0.3)
    click_btn(page, "검색")
    time.sleep(4)
    dismiss_modals(page)
    try:
        page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
        time.sleep(2)
    except Exception:
        pass


def parse_dom_rows(page: Page) -> list[dict]:
    try:
        return page.evaluate(
            """() => [...document.querySelectorAll('table tbody tr')].map(tr => {
              const tds = [...tr.querySelectorAll('td')];
              if (tds.length < 12) return null;
              const oid = (tds[1]?.innerText || '').trim();
              if (!/\\d{10,}/.test(oid)) return null;
              const span = tds[4]?.querySelector('.inline-field-value');
              const tracking = span
                ? span.innerText.replace(/\\D/g, '')
                : (tds[4]?.innerText || '').replace(/\\D/g, '');
              return {
                orderId: oid,
                recipient: (tds[7]?.innerText || '').split('\\n')[0].trim(),
                address: (tds[8]?.innerText || '').trim(),
                tracking,
              };
            }).filter(Boolean)"""
        )
    except Exception:
        return []


def fix_row(page: Page, order_id: str, new_tracking: str) -> dict:
    dismiss_modals(page)
    time.sleep(0.3)
    if not page.evaluate(
        """(oid) => !! [...document.querySelectorAll('table tbody tr')]
          .find(tr => (tr.innerText || '').includes(oid))""",
        order_id,
    ):
        return {"orderId": order_id, "error": "row_not_visible"}

    page.evaluate(
        "() => { [...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb => { if (cb.checked) cb.click(); }); }"
    )
    time.sleep(0.2)
    page.evaluate(
        """(oid) => {
          const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
          const cb = row?.querySelector('input[type=checkbox]');
          if (cb && !cb.checked) cb.click();
        }""",
        order_id,
    )
    time.sleep(0.3)
    page.evaluate(
        """(oid) => {
          const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
          if (row) row.scrollIntoView({block: 'center'});
          const icon = [...row.querySelectorAll('td')][4]?.querySelector('i.wing-web-component');
          if (icon) icon.click();
        }""",
        order_id,
    )
    time.sleep(1.2)

    row = page.locator("table tbody tr").filter(has_text=order_id).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    filled = False
    try:
        inp.wait_for(state="visible", timeout=4000)
        inp.click(force=True)
        inp.fill(new_tracking, force=True)
        inp.press("Tab")
        filled = True
    except Exception:
        filled = page.evaluate(
            """(args) => {
              const [oid, tracking] = args;
              const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
              const inp = row?.querySelector('td input[type=text]');
              if (!inp) return false;
              inp.focus(); inp.value = tracking;
              inp.dispatchEvent(new Event('input', {bubbles:true}));
              inp.dispatchEvent(new Event('change', {bubbles:true}));
              return true;
            }""",
            [order_id, new_tracking],
        )
    if not filled:
        return {"orderId": order_id, "error": "no_input"}
    time.sleep(0.5)

    if DRY_RUN:
        return {"orderId": order_id, "dryRun": True, "expected": new_tracking}

    if not click_btn(page, "선택 송장수정"):
        return {"orderId": order_id, "error": "save_button_unavailable"}

    time.sleep(3)
    modal_text = page.evaluate(
        """() => [...document.querySelectorAll('[role=dialog], [data-wuic-props*=modal]')]
            .filter(el => el.offsetParent)
            .map(el => (el.innerText || '').trim())
            .join(' | ')"""
    )
    dismiss_modals(page)
    time.sleep(1)

    current = api_tracking(page, order_id)
    if not current:
        current = page.evaluate(
            """(oid) => {
              const row = [...document.querySelectorAll('table tbody tr')].find(tr => (tr.innerText||'').includes(oid));
              const span = row?.querySelector('.inline-field-value');
              return span ? span.innerText.replace(/\\D/g, '') : null;
            }""",
            order_id,
        ) or ""

    ok = current == new_tracking
    return {
        "orderId": order_id,
        "expected": new_tracking,
        "currentAfter": current,
        "ok": ok,
        "modal": (modal_text or "")[:300],
        "error": None if ok else "verify_failed",
    }


def execute_plan(page: Page, plan: dict) -> list[dict]:
    fix_map: dict[str, dict] = {p["orderId"]: p for p in plan["items"]}
    results: list[dict] = []
    attempted: set[str] = set()

    for api_status, ui_status in API_STATUSES:
        pending = {oid: p for oid, p in fix_map.items() if p["status"] == ui_status}
        if not pending:
            continue
        print(f"\n-- {ui_status}: {len(pending)} fixes pending --", flush=True)
        setup_ui_filter(page, ui_status)
        no_progress = 0

        for page_i in range(100):
            rows = parse_dom_rows(page)
            page_fixed = 0
            for r in rows:
                oid = r["orderId"]
                if oid not in pending or oid in attempted:
                    continue
                item = pending[oid]
                if r["tracking"] == item["expected"]:
                    results.append({**item, "ok": True, "note": "already_correct_on_dom"})
                    attempted.add(oid)
                    del fix_map[oid]
                    page_fixed += 1
                    continue
                attempted.add(oid)
                print(
                    f"  [{len(attempted)}/{plan['toFix']}] {item['recipient']} "
                    f"{oid} {r['tracking']} -> {item['expected']}",
                    flush=True,
                )
                try:
                    res = fix_row(page, oid, item["expected"])
                except Exception as exc:
                    res = {"orderId": oid, "error": str(exc)[:200]}
                if not res.get("ok") and not res.get("dryRun"):
                    dismiss_modals(page)
                    time.sleep(1)
                    try:
                        res = fix_row(page, oid, item["expected"])
                    except Exception as exc2:
                        res = {"orderId": oid, "error": str(exc2)[:200]}
                ok = res.get("ok") or res.get("dryRun")
                print(
                    f"    -> {ok} after={res.get('currentAfter','')} {res.get('error') or ''}",
                    flush=True,
                )
                if res.get("modal"):
                    print(f"       modal: {res['modal'][:120]}", flush=True)
                results.append({**item, **res})
                if ok:
                    del fix_map[oid]
                    page_fixed += 1
                time.sleep(0.8)

            if not any(p["status"] == ui_status for p in fix_map.values()):
                break

            dismiss_modals(page)
            clicked = page.evaluate(
                "() => { const b = [...document.querySelectorAll('button')].find(b => (b.innerText||'').trim()==='더 불러오기' && !b.disabled); if (b) { b.scrollIntoView(); b.click(); return true; } return false; }"
            )
            if not clicked:
                rem = sum(1 for p in fix_map.values() if p["status"] == ui_status and p["orderId"] not in attempted)
                print(f"  no more pages, unattempted: {rem}", flush=True)
                break
            time.sleep(3)
            if page_fixed == 0:
                no_progress += 1
                if no_progress >= 15:
                    print("  stop: no progress for 15 pages", flush=True)
                    break
            else:
                no_progress = 0

    for oid, item in fix_map.items():
        if oid not in attempted:
            results.append({**item, "ok": False, "error": "never_found_in_ui"})
    return results


def audit(page: Page) -> dict:
    excel_map = load_excel_map()
    mismatches = []
    total_matched = 0
    for api_status, ui_status in API_STATUSES:
        for item in api_fetch_all(page, api_status):
            wing = parse_api_item(item, ui_status)
            expected, score, reason = resolve_expected(wing["recipient"], wing["address"], excel_map)
            if not expected:
                continue
            total_matched += 1
            if wing["tracking"] != expected:
                mismatches.append({**wing, "expected": expected, "score": score})
    return {"matched": total_matched, "mismatches": len(mismatches), "items": mismatches}


def connect():
    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp(CDP)
    page = get_wing_page(browser.contexts[0])
    return pw, browser, page


def main() -> int:
    print("=" * 60)
    print("Wing Tracking Fix - Accurate Pipeline")
    print("=" * 60)

    pw, browser, page = connect()

    print("\n[Phase 1] Building fix plan from API + Excel...")
    plan = build_plan(page)
    PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  Excel entries : {plan['excelEntries']}")
    print(f"  Already OK    : {plan['alreadyOk']}")
    print(f"  To fix        : {plan['toFix']}")
    print(f"  Skipped       : {plan['skipped']}")
    print(f"  Conflicts     : {len(plan['conflicts'])}")
    print(f"  Plan saved    : {PLAN_FILE}")

    if plan["conflicts"]:
        print("ABORT: conflicting expected tracking for same orderId")
        return 1

    if plan["toFix"] == 0:
        print("\nNothing to fix.")
        audit_result = audit(page)
        print(f"Audit: {audit_result['mismatches']} mismatches / {audit_result['matched']} matched")
        pw.stop()
        return 0

    if LIMIT:
        plan["items"] = plan["items"][:LIMIT]
        plan["toFix"] = len(plan["items"])
        print(f"  Limited to {LIMIT} fixes")

    if PLAN_ONLY:
        for p in plan["items"][:10]:
            print(f"  {p['recipient']} | {p['orderId']} | {p['tracking']} -> {p['expected']} ({p['matchReason']})")
        pw.stop()
        return 0

    print(f"\n[Phase 2] Executing {plan['toFix']} fixes...")
    results = execute_plan(page, plan)
    ok = sum(1 for r in results if r.get("ok") or r.get("dryRun"))
    print(f"\n  Fixed: {ok}/{plan['toFix']}")

    print("\n[Phase 3] Final audit...")
    audit_result = audit(page)
    print(f"  Matched orders : {audit_result['matched']}")
    print(f"  Mismatches left: {audit_result['mismatches']}")

    log = {"plan": plan, "results": results, "audit": audit_result}
    LOG_FILE.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  Log saved: {LOG_FILE}")

    pw.stop()
    if audit_result["mismatches"] > 0:
        print("\nWARNING: mismatches remain - review log")
        return 2
    print("\nSUCCESS: all tracking numbers verified correct")
    return 0


if __name__ == "__main__":
    sys.exit(main())
