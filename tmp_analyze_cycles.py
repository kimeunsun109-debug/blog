# -*- coding: utf-8 -*-
"""Analyze tracking permutation cycles and test temp reassignment."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "tmp_tracking_audit.json").read_text(encoding="utf-8"))

# Rebuild desired map from problems + we need full mapping
# Load audit problems that have best
problems = data["problems"]
# For cycle analysis use wrong_but_best_taken + wrong + missing*
nodes = []
for p in problems:
    if not p.get("best"):
        continue
    nodes.append(p)

# Map orderId -> current, desired
cur = {p["orderId"]: p.get("tracking") or "" for p in nodes}
des = {p["orderId"]: p["best"] for p in nodes}
name = {p["orderId"]: p["name"] for p in nodes}

# Also need inverse: tracking -> order currently holding it (among all problems + owners)
holder = {}
for p in nodes:
    if p.get("tracking"):
        holder[p["tracking"]] = p["orderId"]

# desired tracking -> which order wants it
wanter = {p["best"]: p["orderId"] for p in nodes}

print("problem nodes", len(nodes))
print("unique current", len(set(cur.values()) - {""}), "unique desired", len(set(des.values())))

# Build graph: order -> order who currently holds my desired tracking (if in set)
succ = {}
for oid, want in des.items():
    who = holder.get(want)
    if who and who != oid:
        succ[oid] = who
    elif who == oid:
        pass  # already correct somehow
    else:
        succ[oid] = None  # free or outside

# Find cycles
visited = set()
cycles = []
chains = []
for start in succ:
    if start in visited:
        continue
    path = []
    seen = {}
    x = start
    while x is not None and x not in seen:
        if x in visited:
            break
        seen[x] = len(path)
        path.append(x)
        x = succ.get(x)
    if x is not None and x in seen:
        cyc = path[seen[x] :]
        cycles.append(cyc)
        for n in path:
            visited.add(n)
    else:
        chains.append(path)
        for n in path:
            visited.add(n)

print("cycles", len(cycles), "chains", len(chains))
for i, c in enumerate(cycles[:20]):
    print(f"\ncycle[{i}] len={len(c)}")
    for oid in c:
        print(f"  {name[oid]} {oid} has={cur[oid]} wants={des[oid]} (held_by={name.get(holder.get(des[oid]),'?')})")

# How many are simple swaps / long cycles
from collections import Counter
print("\ncycle length dist", Counter(len(c) for c in cycles))
print("chain lengths", Counter(len(c) for c in chains))

# Free desired? (desired not currently on any problem order - but owners said taken)
free_desired = [oid for oid, want in des.items() if want not in holder]
print("desired free (not in holder map)", len(free_desired))

(ROOT / "tmp_tracking_cycles.json").write_text(
    json.dumps(
        {
            "cycles": [
                [
                    {
                        "orderId": oid,
                        "name": name[oid],
                        "has": cur[oid],
                        "wants": des[oid],
                    }
                    for oid in c
                ]
                for c in cycles
            ],
            "chains": [
                [
                    {
                        "orderId": oid,
                        "name": name[oid],
                        "has": cur[oid],
                        "wants": des[oid],
                    }
                    for oid in c
                ]
                for c in chains
            ],
        },
        ensure_ascii=False,
        indent=2,
    ),
    encoding="utf-8",
)
print("wrote tmp_tracking_cycles.json")
