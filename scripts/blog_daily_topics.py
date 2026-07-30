#!/usr/bin/env python3
"""매일 dual용 주제 2편 선정 — 공모전/체험단/정책을 번갈아, 최근 반복 방지."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
POOL = DATA / "daily_topic_pool.json"
USED = DATA / "used_daily_topics.json"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def load_pool() -> list[dict]:
    data = _load_json(POOL, {})
    return list(data.get("topics", []))


def load_used_state() -> dict:
    return _load_json(USED, {"used": [], "history": [], "updated": None})


def save_used_state(state: dict) -> None:
    state["updated"] = date.today().isoformat()
    USED.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _recent_ids(state: dict, n: int = 8) -> set[str]:
    hist = state.get("history") or []
    ids: list[str] = []
    for row in reversed(hist):
        for tid in row.get("topic_ids", []):
            ids.append(tid)
        if len(ids) >= n:
            break
    return set(ids[:n])


def pick_daily_topics(count: int = 2, *, force_ids: list[str] | None = None) -> list[dict]:
    """서로 다른 type 우선, 최근 사용한 id는 뒤로."""
    pool = load_pool()
    if not pool:
        raise SystemExit("daily_topic_pool.json 비어 있음")

    by_id = {t["id"]: t for t in pool}
    if force_ids:
        picked = []
        for tid in force_ids:
            if tid not in by_id:
                raise SystemExit(f"알 수 없는 topic id: {tid}")
            picked.append(dict(by_id[tid]))
        return picked[:count]

    state = load_used_state()
    recent = _recent_ids(state, n=max(6, count * 3))
    today = date.today().isoformat()

    # 같은 날 이미 고른 적 있으면 재사용 (재실행 시 동일 조합)
    for row in state.get("history") or []:
        if row.get("date") == today and row.get("topics"):
            return [dict(by_id[t["id"]]) for t in row["topics"] if t["id"] in by_id][:count]

    # 점수: 최근 사용↓, 타입 다양성↑, 요일 시드
    dow = date.today().weekday()  # 0=월
    preferred_order = ["contest", "experience", "policy"]
    # 요일마다 시작 타입을 살짝 바꿈
    start = dow % len(preferred_order)
    type_order = preferred_order[start:] + preferred_order[:start]

    remaining = [dict(t) for t in pool]
    picked: list[dict] = []
    used_types: set[str] = set()

    for want_type in type_order:
        if len(picked) >= count:
            break
        candidates = [t for t in remaining if t.get("type") == want_type]
        if not candidates:
            continue
        candidates.sort(key=lambda t: (t["id"] in recent, t["id"]))
        choice = candidates[0]
        picked.append(choice)
        used_types.add(choice["type"])
        remaining = [t for t in remaining if t["id"] != choice["id"]]

    while len(picked) < count and remaining:
        remaining.sort(key=lambda t: (t["type"] in used_types, t["id"] in recent, t["id"]))
        choice = remaining.pop(0)
        picked.append(choice)
        used_types.add(choice["type"])

    return picked[:count]


def commit_daily_topics(topics: list[dict]) -> None:
    state = load_used_state()
    today = date.today().isoformat()
    hist = [h for h in (state.get("history") or []) if h.get("date") != today]
    hist.append(
        {
            "date": today,
            "topic_ids": [t["id"] for t in topics],
            "topics": [
                {"id": t["id"], "type": t["type"], "title": t.get("title", "")} for t in topics
            ],
        }
    )
    # 최근 60일만 유지
    hist = hist[-60:]
    used = list(state.get("used") or [])
    for t in topics:
        if t["id"] not in used:
            used.append(t["id"])
    # 풀 한 바퀴 돌면 리셋 여지
    pool_ids = {t["id"] for t in load_pool()}
    if pool_ids and set(used) >= pool_ids:
        used = [t["id"] for t in topics]
    state["used"] = used
    state["history"] = hist
    save_used_state(state)


if __name__ == "__main__":
    topics = pick_daily_topics(2)
    for t in topics:
        print(f"{t['type']}: {t['id']} — {t['title']}")
