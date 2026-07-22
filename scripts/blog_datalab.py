"""네이버 데이터랩(쇼핑인사이트)에서 SuN이 쓸 만한 검색어 추출.

API Scope 없이도 datalab.naver.com AJAX로 카테고리별 인기 키워드를 가져옵니다.
https://datalab.naver.com/
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"
DATA = ROOT / "data"
USED_TRENDS = DATA / "used_trends.json"

UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://datalab.naver.com/shoppingInsight/sCategory.naver",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}

# 가전·생활·디지털 위주 (SuN 블로그 톤에 맞는 카테고리)
CATEGORY_IDS = {
    "디지털가전": "50000003",
    "가구인테리어": "50000004",
    "생활건강": "50000008",
    "여가생활": "50000009",
}

# 너무 먹거리·패션 위주면 스킵
BLOCK_SUBSTR = [
    "쌀",
    "닭",
    "수박",
    "복숭아",
    "감자",
    "매실",
    "블루베리",
    "옥수수",
    "오메가",
    "원피스",
    "바지",
    "운동화",
    "화장품",
    "립스틱",
]

# SuN 블로그에 쓰기 좋은 힌트 (가산점)
BOOST_SUBSTR = [
    "선풍",
    "제습",
    "정수",
    "냉장",
    "에어",
    "냉난",
    "로봇",
    "청소",
    "가습",
    "공기",
    "식기",
    "건조",
    "비데",
    "멀티탭",
    "안마",
    "창문",
    "음식물",
    "스마트",
    "노트북",
    "태블릿",
    "이어폰",
    "충전",
    "배터리",
    "전기",
    "와이파이",
    "공유기",
    "모니터",
    "키보드",
    "도어락",
    "조명",
    "건조대",
    "텀블러",
    "모기",
    "냉감",
    "이불",
]


def _load_used() -> set[str]:
    if not USED_TRENDS.exists():
        return set()
    try:
        data = json.loads(USED_TRENDS.read_text(encoding="utf-8"))
        return set(data.get("used", []))
    except Exception:
        return set()


def save_used_trend(keyword: str) -> None:
    used = _load_used()
    used.add(keyword.strip())
    DATA.mkdir(parents=True, exist_ok=True)
    USED_TRENDS.write_text(
        json.dumps(
            {"used": sorted(used), "updated": date.today().isoformat()},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _fetch_ranks(cid: str, start: str, end: str) -> list[dict]:
    payload = urllib.parse.urlencode(
        {
            "cid": cid,
            "timeUnit": "date",
            "startDate": start,
            "endDate": end,
            "age": "",
            "gender": "",
            "device": "",
        }
    ).encode()
    req = urllib.request.Request(
        "https://datalab.naver.com/shoppingInsight/getCategoryKeywordRank.naver",
        data=payload,
        headers=UA,
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        body = json.loads(r.read().decode("utf-8"))
    return list(body.get("ranks") or [])


def _score(keyword: str, rank: int) -> float:
    kw = keyword.strip()
    if len(kw) < 2:
        return -999
    for b in BLOCK_SUBSTR:
        if b in kw:
            return -999
    score = 100 - rank  # 1위가 높음
    for b in BOOST_SUBSTR:
        if b in kw:
            score += 25
            break
    # 너무 브랜드+모델명 긴 건 글감으로 별로
    if len(kw) > 14:
        score -= 10
    return score


def fetch_trend_candidates(*, days: int = 30, top_n: int = 40) -> list[dict]:
    """카테고리별 인기 검색어 + 점수."""
    end = date.today()
    start = end - timedelta(days=days)
    start_s, end_s = start.isoformat(), end.isoformat()
    used = _load_used()
    pooled: dict[str, dict] = {}

    for cat_name, cid in CATEGORY_IDS.items():
        try:
            ranks = _fetch_ranks(cid, start_s, end_s)
        except Exception as e:
            print(f"[데이터랩] {cat_name} 실패: {e}")
            continue
        for row in ranks[:25]:
            kw = str(row.get("keyword") or "").strip()
            rank = int(row.get("rank") or 99)
            sc = _score(kw, rank)
            if sc < 0:
                continue
            if kw in used:
                sc -= 40
            prev = pooled.get(kw)
            if not prev or sc > prev["score"]:
                pooled[kw] = {
                    "keyword": kw,
                    "rank": rank,
                    "category": cat_name,
                    "score": sc,
                    "used_before": kw in used,
                }
        time.sleep(0.5)

    ranked = sorted(pooled.values(), key=lambda x: (-x["score"], x["rank"], x["keyword"]))
    return ranked[:top_n]


def pick_trend_keyword(*, prefer_fresh: bool = True) -> dict | None:
    """내일/오늘 글감으로 쓸 검색어 1개."""
    cands = fetch_trend_candidates()
    if not cands:
        return None
    if prefer_fresh:
        fresh = [c for c in cands if not c.get("used_before")]
        if fresh:
            return fresh[0]
    return cands[0]


def save_trend_brief(picked: dict, candidates: list[dict]) -> Path:
    LOGS.mkdir(parents=True, exist_ok=True)
    path = LOGS / f"datalab_trends_{date.today().isoformat()}.json"
    path.write_text(
        json.dumps(
            {
                "date": date.today().isoformat(),
                "picked": picked,
                "candidates": candidates[:20],
                "source": "https://datalab.naver.com/shoppingInsight/sCategory.naver",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"[데이터랩] 저장 {path.name} → 선택: {picked.get('keyword')}")
    return path


def slugify_keyword(keyword: str) -> str:
    s = re.sub(r"[^\w가-힣]+", "_", keyword).strip("_")
    return s[:40] or "트렌드"


if __name__ == "__main__":
    cands = fetch_trend_candidates()
    picked = pick_trend_keyword()
    if picked:
        save_trend_brief(picked, cands)
        print("PICK", picked)
    else:
        print("후보 없음")
