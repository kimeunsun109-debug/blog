# -*- coding: utf-8 -*-
import json, re, sys
sys.path.insert(0, r"c:\Users\user\OneDrive\Desktop\blog")
from tmp_fix_tracking_hanjin import load_excel_entries, find_excel_match, parse_wing_item

excel = load_excel_entries()
data = json.loads(open(r"c:\Users\user\OneDrive\Desktop\blog\tmp_intercepted_data.json", encoding="utf-8").read())
items = []
for block in data["api_data"]:
    items.extend(block["body"])

matched = 0
for item in items[:20]:
    w = parse_wing_item(item, "배송지시")
    ex = find_excel_match(w, excel)
    print(w["recipient"], "->", ex["tracking"] if ex else None)
    if ex: matched += 1
print("matched", matched, "/ 20")
