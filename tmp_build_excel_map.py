# -*- coding: utf-8 -*-
"""Build name+address -> tracking map from Excel."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import openpyxl

XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
OUT = Path(__file__).parent / "tmp_excel_map_by_address.json"

NAME, ADDR, TRACK = 19, 26, 3


def norm_addr(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:40]


def norm_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip())


def main() -> None:
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    by_key: dict[str, list[str]] = defaultdict(list)
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        name = norm_name(row[NAME])
        addr = norm_addr(row[ADDR])
        tr = row[TRACK]
        tracking = str(int(tr)) if tr else ""
        if not name or not tracking:
            continue
        key = f"{name}|{addr}"
        by_key[key].append(tracking)
        rows.append({"name": name, "addr": addr, "addr_raw": str(row[ADDR] or "")[:80], "tracking": tracking})

    wb.close()

    # For each key, if multiple trackings use latest (reprint row)
    mapping: dict[str, str] = {}
    conflicts = []
    for key, tracks in by_key.items():
        uniq = list(dict.fromkeys(tracks))
        if len(uniq) == 1:
            mapping[key] = uniq[0]
        else:
            mapping[key] = uniq[-1]
            conflicts.append({"key": key, "trackings": uniq})

    dup_names = defaultdict(list)
    for key in mapping:
        name = key.split("|", 1)[0]
        dup_names[name].append(key)

    same_name = {k: v for k, v in dup_names.items() if len(v) > 1}

    out = {
        "mapping": mapping,
        "conflicts_resolved": conflicts,
        "same_name_different_address": same_name,
        "total_rows": len(rows),
        "unique_keys": len(mapping),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("keys:", len(mapping), "same-name groups:", len(same_name), "conflicts:", len(conflicts))
    for name, keys in list(same_name.items())[:5]:
        print(f"  {name}: {len(keys)} addresses")


if __name__ == "__main__":
    main()
