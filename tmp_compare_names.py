# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

import openpyxl

d = json.loads(Path(r"c:\Users\user\OneDrive\Desktop\blog\tmp_intercepted_data.json").read_text("utf-8"))
names = set()
for item in d.get("api_data", []):
    body = json.dumps(item.get("body", item), ensure_ascii=False)
    for m in re.finditer(r'"memberName":\s*"([^"]+)"', body):
        names.add(m.group(1))

wb = openpyxl.load_workbook(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx", read_only=True)
ws = wb.active
excel = {str(r[19]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[19]}
wb.close()

overlap = names & excel
print("API names:", len(names), "Excel names:", len(excel), "Overlap:", len(overlap))
print("Overlap sample:", sorted(overlap)[:20])
