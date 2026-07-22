# -*- coding: utf-8 -*-
"""
Wing 운송장 일괄 수정 — 엑셀 송장수정 업로드.

대상: 상품준비중(INSTRUCT) / 배송지시(DEPARTURE) / 배송중(DELIVERING)
정답: Desktop/재출력관리_합포장_*.xlsx (수취인+주소) + 운송장수정_v2 (주문번호)

  python tmp_fix_tracking_upload.py --plan-only
  python tmp_fix_tracking_upload.py
  python tmp_fix_tracking_upload.py --limit 10
"""
from __future__ import annotations

import json
import re
import shutil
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
OUT_XLSX = DESK / "운송장수정_auto_upload.xlsx"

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
    if isinstance(s, float):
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


def find_form_template() -> Path:
    for p in sorted(DESK.glob("*v2*.xlsx"), key=lambda x: -x.stat().st_mtime):
        return p
    for p in sorted(DESK.glob("formV4.xlsx"), key=lambda x: -x.stat().st_mtime):
        return p
    for p in sorted(DESK.glob("*20260720*.xlsx"), key=lambda x: -x.stat().st_mtime):
        wb = openpyxl.load_workbook(p, read_only=True)
        ws = wb.active
        row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), None)
        wb.close()
        if row and len(row) >= 15:
            return p
    raise FileNotFoundError("form template xlsx not found on Desktop")


def find_reprint() -> Path | None:
    for p in sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime):
        return p
    for p in sorted(DESK.glob("*.xlsx"), key=lambda x: -x.stat().st_mtime):
        try:
            wb = openpyxl.load_workbook(p, read_only=True)
            ws = wb.active
            row = next(ws.iter_rows(min_row=2, max_row=2, values_only=True), None)
            wb.close()
            if row and len(row) > 26 and digits(row[3]):
                return p
        except Exception:
            continue
    return None


def load_form_oid_map() -> dict[str, str]:
    out: dict[str, str] = {}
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
    log(f"reprint: {path.name} → {len(buckets)} keys")
    return {k: v[-1] for k, v in buckets.items()}


def resolve_expected(oid: str, name: str, addr: str, oid_map: dict, reprint: dict):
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
    oid_map = load_form_oid_map()
    reprint = load_reprint_map()
    log(f"oid maps: {len(oid_map)}")
    items, skipped, ok_n = [], [], 0
    for api_status, ui_status in API_STATUSES:
        orders = api_fetch_all(page, api_status)
        log(f"  API {ui_status}/{api_status}: {len(orders)}")
        for raw in orders:
            oid = digits(raw.get("orderId"))
            name = raw.get("receiverName") or ""
            addr = f"{raw.get('addr1','')} {raw.get('addr2','')}".strip()
            cur = digits(raw.get("invoiceNumber"))
            expected, score, reason = resolve_expected(oid, name, addr, oid_map, reprint)
            if not expected or not TRACKING_RE.match(expected):
                skipped.append({"orderId": oid, "name": name, "reason": reason, "tracking": cur})
                continue
            if cur == expected:
                ok_n += 1
                continue
            items_raw = raw.get("items") or []
            vendor_item_id = ""
            if items_raw:
                vendor_item_id = str(items_raw[0].get("vendorItemId") or items_raw[0].get("optionSrl") or "")
            deliver = raw.get("deliverName") or "한진택배"
            if deliver in ("NONE", "", None):
                deliver = "한진택배"
            items.append({
                "orderId": oid,
                "shipmentBoxId": str(raw.get("shipmentBoxId") or ""),
                "recipient": name,
                "address": addr,
                "tracking": cur,
                "expected": expected,
                "status": ui_status,
                "apiStatus": api_status,
                "deliverName": deliver,
                "vendorItemId": vendor_item_id,
                "matchScore": score,
                "matchReason": reason,
                "problem": "missing" if not cur else "wrong",
            })
    by = {}
    for it in items:
        by[it["orderId"]] = it
    items = sorted(by.values(), key=lambda x: x["orderId"])
    if LIMIT:
        items = items[:LIMIT]
    plan = {
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "toFix": len(items),
        "alreadyOk": ok_n,
        "skipped": len(skipped),
        "missing": sum(1 for x in items if x["problem"] == "missing"),
        "wrong": sum(1 for x in items if x["problem"] == "wrong"),
        "byStatus": {s: sum(1 for x in items if x["status"] == s) for _, s in API_STATUSES},
        "items": items,
        "skippedSample": skipped[:20],
    }
    return plan


def write_upload_xlsx(items: list[dict]) -> Path:
    tpl = find_form_template()
    log(f"template: {tpl.name}")
    shutil.copy2(tpl, OUT_XLSX)
    wb = openpyxl.load_workbook(OUT_XLSX)
    ws = wb.active
    # clear old data rows
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row - 1)
    for i, it in enumerate(items, 1):
        # columns based on 운송장수정 form
        # 0번호 1묶음배송번호 2주문번호 3택배사 4운송장번호 ... 14옵션ID
        row = [None] * 39
        row[0] = i
        row[1] = it["shipmentBoxId"]
        row[2] = it["orderId"]
        row[3] = it.get("deliverName") or "한진택배"
        row[4] = it["expected"]
        row[5] = "N"
        if it.get("vendorItemId"):
            row[14] = it["vendorItemId"]
        ws.append(row)
    wb.save(OUT_XLSX)
    log(f"upload file: {OUT_XLSX.name} ({len(items)} rows)")
    return OUT_XLSX


def dismiss(page) -> None:
    try:
        page.evaluate(
            "()=>{[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click());}"
        )
        time.sleep(0.3)
    except Exception:
        pass


def click_btn(page, text: str) -> bool:
    return bool(
        page.evaluate(
            "(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false;}",
            text,
        )
    )


def upload_excel(page, xlsx: Path) -> dict:
    dismiss(page)
    if "delivery/management" not in page.url:
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
    dismiss(page)
    if not click_btn(page, "엑셀 송장수정"):
        return {"ok": False, "error": "no_excel_button"}
    time.sleep(2.5)

    file_input = page.locator("input[type=file]").first
    file_input.set_input_files(str(xlsx))
    time.sleep(1.5)
    log(f"file set: {xlsx.name}")

    if DRY_RUN:
        dismiss(page)
        return {"ok": True, "dryRun": True}

    if not click_btn(page, "등록하기"):
        return {"ok": False, "error": "no_register_button"}
    log("등록하기 clicked — waiting result...")

    result_text = ""
    for _ in range(40):
        time.sleep(0.5)
        texts = page.evaluate(
            """() => [...document.querySelectorAll('*')].filter(el=>{
              const s=getComputedStyle(el);
              return el.offsetWidth>0 && (el.getAttribute('role')==='dialog' || (s.position==='fixed' && parseInt(s.zIndex||0)>200));
            }).map(el=>(el.innerText||'').trim()).filter(t =>
              t.includes('성공')||t.includes('실패')||t.includes('등록')||t.includes('선택물품')||t.includes('Upload')||t.includes('건')
            )"""
        )
        if texts:
            result_text = "\n---\n".join(texts)[:2000]
            break
    dismiss(page)
    return {"ok": True, "result": result_text}


def audit(page, plan_items: list[dict]) -> dict:
    end, start = date.today(), date.today() - timedelta(days=30)
    fetch_one = """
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
      const data = await (await fetch(url,{credentials:'include'})).json();
      return Array.isArray(data) && data[0] ? data[0].invoiceNumber : null;
    }
    """
    ok, bad = 0, []
    for it in plan_items:
        inv = digits(page.evaluate(fetch_one, [it["orderId"], start.isoformat(), end.isoformat()]))
        if inv == it["expected"]:
            ok += 1
        else:
            bad.append({**it, "currentAfter": inv})
        time.sleep(0.05)
    return {"matched": ok, "mismatches": len(bad), "items": bad[:40]}


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = next((pg for pg in browser.contexts[0].pages if "wing.coupang.com" in pg.url), browser.contexts[0].pages[0])
        page.goto(WING_URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(4)
        dismiss(page)

        log("=== PLAN ===")
        plan = build_plan(page)
        PLAN_FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        log(
            f"toFix={plan['toFix']} missing={plan['missing']} wrong={plan['wrong']} "
            f"alreadyOk={plan['alreadyOk']} skipped={plan['skipped']}"
        )
        log(f"byStatus={plan['byStatus']}")
        if PLAN_ONLY or not plan["items"]:
            log(f"saved {PLAN_FILE}")
            return 0

        xlsx = write_upload_xlsx(plan["items"])
        log("\n=== UPLOAD ===")
        up = upload_excel(page, xlsx)
        log(f"upload: {up}")

        log("\n=== AUDIT (sample verify) ===")
        # verify up to 30 fixed items via API
        sample = plan["items"][: min(30, len(plan["items"]))]
        aud = audit(page, sample)
        log(f"verified OK {aud['matched']}/{len(sample)} remaining mismatches in sample={aud['mismatches']}")

        LOG_FILE.write_text(
            json.dumps({"plan": plan, "upload": up, "audit": aud}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        log(f"log: {LOG_FILE}")
        return 0 if aud["mismatches"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
