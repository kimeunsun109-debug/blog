"""이웃 댓글 문장 선택 — 제목 우선·엄격 매칭으로 주제 불일치 방지.

짧은 키워드(맛, 만들, 아이 등)가 본문에만 걸려
강의·건강 글에 요리 댓글이 달리는 사고를 막는다.
"""

from __future__ import annotations

import random
import re

# 본문만으로 주제 확정하면 위험한 상황 (제목 증거가 있어야 함)
STRICT_SITUATIONS = frozenset({
    "요리·레시피",
    "맛집·여행",
    "육아·반려",
    "반려동물",
    "운동·건강",
    "책·영화",
    "사진·감성",
    "생활·잡담",
})

# 단독으로는 주제를 정하지 못하는 약한 힌트
WEAK_HINTS = frozenset({
    "팁", "방법", "정리", "사진", "추천", "후기", "사용", "앱", "리뷰",
    "구매", "제품", "다음", "비교", "스펙", "장단점", "만들", "맛",
    "아이", "엄마", "아빠", "하루", "일상", "소개", "안녕", "반가",
    "폰", "돈", "책", "코스", "시리즈",
})

# 제목 키워드 → 상황 부스트 (엑셀 hints 보강)
TITLE_SITUATION_BOOSTS: list[tuple[tuple[str, ...], str, int]] = [
    (("강의", "강연", "수업", "교육", "세미나", "커리큘럼", "이론", "교재", "수강"), "강의·교육", 6),
    (("증상", "병원", "디스크", "치료", "수술", "마취", "질환", "진단", "후유증",
      "용종", "동맥", "통풍", "처방", "환자", "의료"), "건강·의료", 6),
    (("레시피", "요리법", "만드는법", "쿠킹", "베이킹", "밑반찬"), "요리·레시피", 6),
    (("맛집", "카페", "여행", "맛집추천", "브런치", "호텔"), "맛집·여행", 5),
    (("육아", "임신", "신생아", "유아", "출산"), "육아·반려", 6),
    (("강아지", "고양이", "반려견", "반려묘", "반려동물"), "반려동물", 6),
    (("주식", "재테크", "금리", "환율", "경제", "대출", "적금"), "재테크·경제", 5),
    (("아이폰", "갤럭시", "스마트폰", "원UI", "iOS"), "스마트폰", 5),
    (("노트북", "데스크탑", "벤치마크", "CPU", "GPU"), "노트북·PC", 5),
    (("스마트홈", "IoT", "스마트싱스", "홈어시스턴트"), "스마트홈·IoT", 5),
]

SAFE_SITUATIONS = frozenset({
    "마무리·응원",
    "인사·첫방문",
    "강의·교육",
    "건강·의료",
    "정보·꿀팁",
})

MIN_TOPIC_SCORE = 4


def _hint_tokens(hints: str) -> list[str]:
    return [h.strip() for h in re.split(r"[,，/|]", hints or "") if h.strip()]


def _contains(blob: str, hint: str) -> bool:
    """짧은 힌트는 단독 문자 오탐을 줄이기 위해 최소 길이 검사."""
    if not hint or not blob:
        return False
    if len(hint) <= 1:
        return False
    return hint in blob


def score_comment_item(
    title: str,
    body_snippet: str,
    item: dict,
) -> tuple[int, bool]:
    """(점수, 제목에서_비자약힌트_매칭여부) 반환."""
    title = title or ""
    body = body_snippet or ""
    situation = item.get("situation", "")
    if situation.startswith("랜덤"):
        return 0, False

    score = 0
    title_strong = False
    for hint in _hint_tokens(item.get("hints", "")):
        weak = hint in WEAK_HINTS or len(hint) <= 1
        in_title = _contains(title, hint)
        in_body = _contains(body, hint)
        if in_title:
            if weak:
                score += 1
            else:
                score += 4
                title_strong = True
        elif in_body and not weak:
            # 본문 강힌트는 약하게만 (오탐 방지)
            score += 1

    # 제목 기반 상황 부스트
    for keys, sit, pts in TITLE_SITUATION_BOOSTS:
        if sit == situation and any(k in title for k in keys):
            score += pts
            title_strong = True

    if situation.startswith("마무리") and score == 0:
        score = 1

    return score, title_strong


def _is_strict(situation: str) -> bool:
    return any(situation.startswith(s) or s in situation for s in STRICT_SITUATIONS)


def _safe_pool(pool: list[dict]) -> list[dict]:
    safe = [
        c for c in pool
        if c.get("situation") in SAFE_SITUATIONS
        or str(c.get("situation", "")).startswith("마무리")
        or str(c.get("situation", "")).startswith("인사")
    ]
    return safe or [c for c in pool if not str(c.get("situation", "")).startswith("랜덤")]


def pick_comment(title: str, body_snippet: str, pool: list[dict]) -> str:
    """글 제목·본문에 맞는 이웃 댓글 문장 선택.

    주제 확신이 없으면 마무리/인사 등 안전한 범용 문장만 고른다.
    """
    if not pool:
        return "좋은 글 잘 읽고 갑니다. 감사합니다!"

    scored: list[tuple[int, bool, dict]] = []
    for item in pool:
        if str(item.get("situation", "")).startswith("랜덤"):
            continue
        score, title_strong = score_comment_item(title, body_snippet, item)
        situation = item.get("situation", "")
        if _is_strict(situation) and not title_strong:
            # 엄격 상황은 제목 증거 없으면 탈락
            continue
        if score > 0:
            scored.append((score, title_strong, item))

    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    top = scored[0][0] if scored else 0

    # 주제 점수가 낮으면 안전한 범용만
    if top < MIN_TOPIC_SCORE:
        candidates = _safe_pool(pool)
        # 마무리만 우선 (인사 키워드가 제목에 있을 때만 인사 포함)
        generics = [
            c for c in candidates
            if str(c.get("situation", "")).startswith("마무리")
            or str(c.get("situation", "")).startswith("인사")
        ]
        pick_from = generics or candidates
        return random.choice(pick_from)["text"]

    top_items = [it for sc, _ts, it in scored if sc == top]
    # 같은 점수면 제목 강한 매칭 우선
    strong = [it for sc, ts, it in scored if sc == top and ts]
    candidates = strong or top_items

    non_q = [c for c in candidates if c.get("situation") != "질문형"]
    if non_q and random.random() > 0.15:
        candidates = non_q

    return random.choice(candidates)["text"]


def situations_for(title: str, body_snippet: str, pool: list[dict]) -> list[str]:
    """테스트용: 선택 가능한 상위 상황 목록."""
    scored = []
    for item in pool:
        if str(item.get("situation", "")).startswith("랜덤"):
            continue
        score, title_strong = score_comment_item(title, body_snippet, item)
        if _is_strict(item.get("situation", "")) and not title_strong:
            continue
        if score >= MIN_TOPIC_SCORE:
            scored.append((score, item["situation"]))
    scored.sort(reverse=True)
    return [s for _, s in scored]
