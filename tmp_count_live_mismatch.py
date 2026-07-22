# -*- coding: utf-8 -*-
"""Count live DELIVERING mismatches vs Excel."""
import json, re
from datetime import date, timedelta
from pathlib import Path
import openpyxl
from playwright.sync_api import sync_playwright

XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
end, start = date.today(), date.today() - timedelta(days=30)

FETCH = """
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

def norm_name(s): return re.sub(r"\s+", " ", str(s or "").strip())
def norm_addr(s):
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def addr_score(a, b):
    a, b = norm_addr(a), norm_addr(b)
    if not a or not b: return 0
    if a == b or a in b or b in a: return 0.9
    aw, bw = set(a.split()), set(b.split())
    return len(aw & bw) / max(len(aw), len(bw)) if aw and bw else 0

wb = openpyxl.load_workbook(XLSX, read_only=True)
ws = wb.active
excel = []
for row in ws.iter_rows(min_row=2, values_only=True):
    name = norm_name(row[NAME_COL])
    addr = str(row[ADDR_COL] or "")
    tr = row[TRACK_COL]
    tracking = str(int(tr)) if tr else ""
    if name and tracking:
        excel.append({"name": name, "addr": addr, "addr_norm": norm_addr(addr), "tracking": tracking})
wb.close()
dedup = {}
for e in excel:
    dedup[f"{e['name']}|{e['addr_norm']}"] = e["tracking"]
excel = list(dedup.items())

def match_excel(name, addr):
    n, a = norm_name(name), norm_addr(addr)
    key = f"{n}|{a}"
    if key in dedup:
        return dedup[key], 1.0
    cands = [(dedup[k], addr_score(addr, k.split("|",1)[1])) for k in dedup if k.startswith(n+"|")]
    if not cands: return None, 0
    cands.sort(key=lambda x: -x[1])
    if len(cands) > 1 and cands[0][1] - cands[1][1] < 0.05 and cands[0][1] < 0.9:
        return None, 0  # ambiguous
    return (cands[0][0], cands[0][1]) if cands[0][1] >= 0.35 else (None, 0)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    all_o, next_id = [], None
    for _ in range(50):
        batch = page.evaluate(FETCH, ["DELIVERING", start.isoformat(), end.isoformat(), next_id])
        if not batch: break
        all_o.extend(batch)
        if len(batch) < 50: break
        next_id = batch[-1]["shipmentBoxId"]

    ok, mm, skip = 0, [], 0
    for o in all_o:
        addr = f"{o.get('addr1','')} {o.get('addr2','')}"
        cur = re.sub(r"\D", "", str(o.get("invoiceNumber") or ""))
        exp, sc = match_excel(o.get("receiverName",""), addr)
        if not exp:
            skip += 1
            continue
        if cur == exp:
            ok += 1
        else:
            mm.append({"orderId": str(o["orderId"]), "name": o.get("receiverName"), "cur": cur, "exp": exp, "score": sc})

    print(f"DELIVERING total={len(all_o)} ok={ok} mismatch={len(mm)} skip={skip}")
    for m in mm[:10]:
        print(f"  {m['name']} | {m['orderId']} | {m['cur']} -> {m['exp']} (score={m['score']:.2f})")
