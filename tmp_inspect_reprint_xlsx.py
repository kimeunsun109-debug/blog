# -*- coding: utf-8 -*-
"""Inspect reprint excel columns + name uniqueness."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import openpyxl

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
DESK = Path(r"C:\Users\user\OneDrive\Desktop")


def main():
    path = next(iter(sorted(DESK.glob("*182231*.xlsx"), key=lambda x: -x.stat().st_mtime)))
    print("file", path)
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=1, max_row=5, values_only=True))
    header = rows[0]
    print("ncols", len(header))
    for i, h in enumerate(header):
        print(f"  [{i}] {h}")
    print("\nSample row2:")
    for i, v in enumerate(rows[1]):
        if v is not None and str(v).strip():
            print(f"  [{i}] {header[i] if i < len(header) else '?'}: {v}")

    # name uniqueness in col 19, tracking col 3
    names = []
    trackings = []
    masked = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) <= 26:
            continue
        name = str(row[19] or "").strip()
        tr = row[3]
        addr = str(row[26] or "")
        if name:
            names.append(name)
        if tr:
            trackings.append(str(tr))
        if "*" in addr:
            masked += 1
    wb.close()
    c = Counter(names)
    dups = {k: v for k, v in c.items() if v > 1}
    print("\nrows names", len(names), "unique", len(c), "dup names", len(dups), "masked addrs", masked)
    print("dup samples", list(dups.items())[:15])
    print("unique trackings", len(set(trackings)), "total", len(trackings))

    # other xlsx on desktop
    print("\nDesktop xlsx:")
    for p in sorted(DESK.glob("*.xlsx")):
        print(" ", p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
