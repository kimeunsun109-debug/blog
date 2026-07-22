# -*- coding: utf-8 -*-
"""
Wing 운송장 수정 — 전체 목록 로드 후 인라인 수정.

상태: 상품준비중(INSTRUCT) / 배송지시(DEPARTURE) / 배송중(DELIVERING)
정답: 재출력관리_합포장 엑셀 (수취인+주소) + 운송장수정_v2 (주문번호)

  python tmp_fix_tracking_inline_all.py --plan-only
  python tmp_fix_tracking_inline_all.py
  python tmp_fix_tracking_inline_all.py --limit 10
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
            items.append({
                "orderId": oid,
                "recipient": name,
                "address": addr,
                "tracking": cur,
                "expected": expected,
                "status": ui_status,
                "apiStatus": api_status,
                "matchScore": score,
                "matchReason": reason,
                "problem": "missing" if not cur else "wrong",
            })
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


def dismiss(page):
    try:
        page.evaluate(
            "()=>{[...document.querySelectorAll('button')].forEach(b=>{const t=(b.innerText||'').trim(); if(['닫기','취소','확인'].includes(t)) b.click();});}"
        )
        time.sleep(0.25)
    except Exception:
        pass


def click_btn(page, text: str) -> bool:
    return bool(
        page.evaluate(
            "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null || b.getClientRects().length).find(b=>(b.innerText||'').trim()===t && !b.disabled); if(b){b.click();return true;} return false;}",
            text,
        )
    )


def setup_status(page, ui_status: str):
    dismiss(page)
    if "delivery/management" not in page.url:
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)
    dismiss(page)
    click_btn(page, "초기화")
    time.sleep(0.8)
    dismiss(page)
    click_btn(page, "지난 30일")
    time.sleep(0.2)
    page.evaluate(
        "(s)=>{const el=[...document.querySelectorAll('label,span')].find(e=>(e.innerText||'').trim()===s && e.childElementCount===0); if(el) el.click();}",
        ui_status,
    )
    time.sleep(0.2)
    click_btn(page, "검색")
    time.sleep(4)
    dismiss(page)
    # try set 50 per page via any select containing 개씩
    page.evaluate(
        """() => {
          const sel=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>(o.text||'').includes('개씩')));
          if(!sel) return false;
          const opt=[...sel.options].find(o=>o.value==='50' || (o.text||'').includes('50'));
          if(!opt) return false;
          sel.value=opt.value;
          sel.dispatchEvent(new Event('change',{bubbles:true}));
          return true;
        }"""
    )
    time.sleep(2)


def load_all_rows(page) -> list[dict]:
    for i in range(60):
        more = page.evaluate(
            """() => {
              const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='더 불러오기' && !b.disabled);
              if(!b) return false;
              b.scrollIntoView(); b.click(); return true;
            }"""
        )
        if not more:
            break
        time.sleep(2.2)
        if i % 5 == 4:
            dismiss(page)
    return page.evaluate(
        """() => [...document.querySelectorAll('table tbody tr')].map(tr => {
          const tds=[...tr.querySelectorAll('td')];
          if (tds.length < 8) return null;
          const oid=(tds[1]?.innerText||'').replace(/\\D/g,'');
          if (!oid) return null;
          const span=tds[4]?.querySelector('.inline-field-value');
          return {
            orderId: oid,
            tracking: span ? span.innerText.replace(/\\D/g,'') : (tds[4]?.innerText||'').replace(/\\D/g,''),
            recipient: (tds[7]?.innerText||'').split('\\n')[0].trim(),
            hasIcon: !!(tds[4]?.querySelector('i')),
          };
        }).filter(Boolean)"""
    )


def fix_row(page, order_id: str, new_tracking: str) -> dict:
    dismiss(page)
    page.evaluate(
        "()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}"
    )
    time.sleep(0.15)
    ok = page.evaluate(
        """(oid) => {
          const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
          if(!row) return false;
          row.scrollIntoView({block:'center'});
          const cb=row.querySelector('input[type=checkbox]');
          if(cb && !cb.checked) cb.click();
          return true;
        }""",
        order_id,
    )
    if not ok:
        return {"orderId": order_id, "error": "row_not_visible"}
    time.sleep(0.3)
    page.evaluate(
        """(oid) => {
          const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
          const td=row && [...row.querySelectorAll('td')][4];
          const icon=td && (td.querySelector('i.wing-web-component') || td.querySelector('i'));
          if(icon) icon.click();
          else if(td) td.click();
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
                  const [oid, tracking]=args;
                  const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));
                  const inp=row && row.querySelector('td input[type=text]');
                  if(!inp) return false;
                  inp.focus();
                  const native=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
                  native.call(inp, tracking);
                  inp.dispatchEvent(new Event('input',{bubbles:true}));
                  inp.dispatchEvent(new Event('change',{bubbles:true}));
                  return true;
                }""",
                [order_id, new_tracking],
            )
        )
    if not filled:
        return {"orderId": order_id, "error": "no_input"}
    if DRY_RUN:
        return {"orderId": order_id, "ok": True, "dryRun": True, "expected": new_tracking}

    time.sleep(0.4)
    if not click_btn(page, "선택 송장수정"):
        return {"orderId": order_id, "error": "save_unavailable"}
    time.sleep(3.5)
    dismiss(page)

    current = digits(
        page.evaluate(
            """async (oid) => {
              const end=new Date().toISOString().slice(0,10);
              const start=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
              const condition={nextShipmentBoxId:null,startDate:start,endDate:end,deliveryStatus:null,
                deliveryMethod:null,detailConditionKey:'ORDER_ID',detailConditionValue:oid,
                selectedComplexConditionKey:null,deliverCode:null,storePickupStatus:null,
                isEsdToday:false,isEsdIn5d:false,isEsdTmr:null,countPerPage:50,page:1,shipmentType:null};
              const url='/tenants/sfl-portal/delivery/management/dashboard/search?condition='
                +encodeURIComponent(JSON.stringify(condition))+'&mockingTestMode=false';
              const data=await (await fetch(url,{credentials:'include'})).json();
              return data&&data[0]?data[0].invoiceNumber:null;
            }""",
            order_id,
        )
    )
    ok = current == new_tracking
    return {
        "orderId": order_id,
        "expected": new_tracking,
        "currentAfter": current,
        "ok": ok,
        "error": None if ok else "verify_failed",
    }


def execute(page, plan: dict) -> list[dict]:
    results = []
    remaining = {it["orderId"]: it for it in plan["items"]}

    for api_status, ui_status in API_STATUSES:
        pending = {oid: it for oid, it in remaining.items() if it["status"] == ui_status}
        if not pending:
            continue
        log(f"\n== {ui_status}: {len(pending)}건 ==")
        setup_status(page, ui_status)
        rows = load_all_rows(page)
        log(f"DOM rows loaded: {len(rows)}")
        hits = [r for r in rows if r["orderId"] in pending]
        log(f"plan hits on DOM: {len(hits)}")

        for i, r in enumerate(hits, 1):
            item = pending[r["orderId"]]
            if r["tracking"] == item["expected"]:
                results.append({**item, "ok": True, "note": "already_ok_dom"})
                remaining.pop(r["orderId"], None)
                continue
            log(
                f"[{i}/{len(hits)}] {item['recipient']} {r['orderId']} "
                f"{r['tracking'] or '(없음)'} -> {item['expected']}"
            )
            try:
                res = fix_row(page, r["orderId"], item["expected"])
            except Exception as exc:
                res = {"orderId": r["orderId"], "error": str(exc)[:200]}
            if not res.get("ok") and res.get("error") == "no_input":
                dismiss(page)
                time.sleep(0.5)
                try:
                    res = fix_row(page, r["orderId"], item["expected"])
                except Exception as exc2:
                    res = {"orderId": r["orderId"], "error": str(exc2)[:200]}
            results.append({**item, **res})
            log(f"    -> {'OK' if res.get('ok') else 'FAIL'} {res.get('currentAfter','')} {res.get('error') or ''}")
            if res.get("ok"):
                remaining.pop(r["orderId"], None)
            time.sleep(0.5)

        # mark not found
        for oid, it in list(pending.items()):
            if oid in remaining and not any(r.get("orderId") == oid for r in results):
                results.append({**it, "ok": False, "error": "not_found_in_ui"})
                remaining.pop(oid, None)
                log(f"  NOT FOUND: {oid} {it['recipient']}")

    return results


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next(
            (pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url),
            browser.contexts[0].pages[0],
        )
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(3)
        dismiss(page)

        log("=== PLAN ===")
        plan = build_plan(page)
        PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        log(
            f"toFix={plan['toFix']} missing={plan['missing']} wrong={plan['wrong']} "
            f"ok={plan['alreadyOk']} skipped={plan['skipped']} by={plan['byStatus']}"
        )
        if PLAN_ONLY or not plan["items"]:
            return 0

        log("=== EXECUTE ===")
        results = execute(page, plan)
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
