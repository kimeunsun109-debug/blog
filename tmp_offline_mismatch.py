# -*- coding: utf-8 -*-
import json, re
from pathlib import Path
import openpyxl

XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
INTERCEPT = Path(__file__).parent / "tmp_intercepted_data.json"
NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3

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
    if not a or not b: return 0
    if a == b or a in b or b in a: return 0.9
    aw, bw = set(a.split()), set(b.split())
    return len(aw & bw) / max(len(aw), len(bw)) if aw and bw else 0

wb = openpyxl.load_workbook(XLSX, read_only=True)
ws = wb.active
excel = []
for row in ws.iter_rows(min_row=2, values_only=True):
    excel.append({"name": norm_name(row[NAME_COL]), "addr": str(row[ADDR_COL] or ""), "tracking": str(int(row[TRACK_COL])) if row[TRACK_COL] else ""})
wb.close()

data = json.loads(INTERCEPT.read_text(encoding="utf-8"))
orders = []
for block in data.get("api_data", []):
    for item in block.get("body", []):
        if item.get("deliveryStatusCode") in ("DEPARTURE", "DELIVERING"):
            orders.append(item)

mismatches = []
no_match = []
for item in orders:
    name = norm_name(item.get("receiverName", ""))
    addr = f"{item.get('addr1','')} {item.get('addr2','')}"
    cur = re.sub(r"\D", "", str(item.get("invoiceNumber", "") or ""))
    cands = [e for e in excel if e["name"] == name]
    if not cands:
        no_match.append(name)
        continue
    if len(cands) == 1:
        ex = cands[0]
    else:
        ex = max(cands, key=lambda e: addr_score(addr, e["addr"]))
    if cur != ex["tracking"]:
        mismatches.append({"name": name, "orderId": item["orderId"], "cur": cur, "exp": ex["tracking"], "addr": addr[:40]})

print(f"orders: {len(orders)}, mismatches: {len(mismatches)}, no excel name: {len(set(no_match))}")
for m in mismatches[:15]:
    print(f"  {m['name']} | {m['orderId']} | {m['cur']} -> {m['exp']}")
