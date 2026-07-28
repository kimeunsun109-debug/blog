"""네이버 블로그 상위 수준 품질 검증·이미지 프롬프트 보강"""

from __future__ import annotations

import re

MIN_CHARS = 2000
TARGET_CHARS = 2500
MIN_IMAGES = 4
MAX_IMAGES = 8
MIN_SUBHEADINGS = 4

HUMAN_VOICE_PATTERNS = [
    r"해봤",
    r"써\s*봤",
    r"느꼈",
    r"생각보다",
    r"처음에는",
    r"직접\s*사용",
    r"의외",
    r"솔직",
    r"체감",
    r"저도",
    r"우리\s*집",
    r"ㅋㅋ+",
    r"ㅎㅎ+",
    r"헐",
    r"대박",
]

# 아이폰으로 찍은 듯한 리얼 스냅 (흔한 AI 스튜디오컷·저품질 폴백 금지)
IPHONE_REAL_SUFFIX = (
    "authentic candid photo as if shot on iPhone 15 Pro by a regular person, "
    "slightly imperfect framing, mild phone-camera noise, natural mixed lighting, "
    "real lived-in Korean apartment, everyday mess allowed, spontaneous snapshot vibe, "
    "sharp subject focus, natural skin and materials, high detail, "
    "NOT studio lighting, NOT stock photo, NOT CGI, NOT plastic skin, NOT oversaturated HDR, "
    "NOT perfect symmetry, NOT illustration, NOT 3D render, NOT low-res AI artifact, "
    "no text, no watermark, no logo, no UI overlay, 16:9 landscape"
)

# 추상·미래·개념 글용 — 맥락 있는 곰돌이 캐릭터
BEAR_CHARACTER_SUFFIX = (
    "cute fluffy teddy bear character mascot illustration for a Korean lifestyle blog, "
    "soft pastel webtoon style, expressive face, coherent story scene matching the topic, "
    "charming and slightly funny, warm lighting, clean composition, "
    "NOT photorealistic humans, NOT generic AI stock photo, NOT 3D uncanny valley, "
    "no text, no watermark, no logo, 16:9 landscape"
)

# 하위 호환
NATURAL_PHOTO_SUFFIX = IPHONE_REAL_SUFFIX

SHOT_ENHANCERS = {
    "hero": "wide establishing hero frame, inviting home atmosphere, strong subject focus",
    "use": "over-shoulder or hands-in-use daily scene, natural gesture, lived-in realism",
    "detail": "tight product/detail close-up, shallow DOF, tactile materials visible",
    "compare": "two clear subjects arranged on a wooden table, balanced side-by-side framing",
    "lifestyle": "candid living-room moment, cozy and believable, soft ambient light",
    "closing": "warm evening closing mood, calm and hopeful, gentle lamplight",
}

BEAR_SHOT_ENHANCERS = {
    "hero": "bear character entering the main scene, storytelling cover mood",
    "use": "bear character using or interacting with the topic object",
    "detail": "close-up of bear paws holding a related prop, cute focus",
    "compare": "bear character comparing two options with puzzled expression",
    "lifestyle": "bear character in cozy daily life moment related to the topic",
    "closing": "bear character waving goodbye, warm hopeful ending",
}

# 실사 스냅이 어색한 주제 키워드 → 곰돌이
ABSTRACT_HINTS = [
    "칩",
    "뇌",
    "치매",
    "우주",
    "사막",
    "윤리",
    "상상",
    "미래",
    "양자",
    "임플란트",
    "데이터센터",
    "해킹",
    "추론",
    "보관",
    "상장폐지",
    "시뮬",
    "chip",
    "brain",
    "space",
    "desert",
    "ethic",
    "future",
    "quantum",
]


def infer_image_mode(
    *,
    title: str = "",
    prompt: str = "",
    explicit: str | None = None,
) -> str:
    """iphone_real | bear — 명시값이 있으면 우선."""
    if explicit in ("iphone_real", "bear", "photo", "illustration"):
        if explicit == "photo":
            return "iphone_real"
        if explicit == "illustration":
            return "bear"
        return explicit
    blob = f"{title} {prompt}".lower()
    for h in ABSTRACT_HINTS:
        if h.lower() in blob:
            return "bear"
    return "iphone_real"


def enhance_image_prompt(
    prompt: str,
    shot: str = "lifestyle",
    *,
    image_mode: str = "iphone_real",
) -> str:
    mode = infer_image_mode(prompt=prompt, explicit=image_mode)
    base = prompt.strip().rstrip(",.")
    if mode == "bear":
        extra = BEAR_SHOT_ENHANCERS.get(shot, BEAR_SHOT_ENHANCERS["lifestyle"])
        # 프롬프트에 곰이 없으면 맥락 문장 앞에 붙임
        if "bear" not in base.lower() and "곰" not in base:
            base = f"cute teddy bear character in a scene about: {base}"
        return f"{base}, {extra}, {BEAR_CHARACTER_SUFFIX}"
    extra = SHOT_ENHANCERS.get(shot, SHOT_ENHANCERS["lifestyle"])
    return f"{base}, {extra}, {IPHONE_REAL_SUFFIX}"


def _strip_html(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()


def count_images(html: str) -> int:
    return len(re.findall(r"<img\s", html, re.I))


def count_subheadings(html: str) -> int:
    return len(re.findall(r'font-size:18pt;\s*font-weight:bold', html))


def validate_quality(html: str, *, min_chars: int = MIN_CHARS, min_images: int = MIN_IMAGES) -> list[str]:
    errors: list[str] = []
    plain = _strip_html(html)
    char_count = len(plain)

    if char_count < min_chars:
        errors.append(f"본문 분량 부족 (현재 {char_count}자, 최소 {min_chars}자)")

    img_count = count_images(html)
    if img_count < min_images:
        errors.append(f"이미지 부족 (현재 {img_count}장, 최소 {min_images}장)")

    sub_count = count_subheadings(html)
    if sub_count < MIN_SUBHEADINGS:
        errors.append(f"소제목 부족 (현재 {sub_count}개, 최소 {MIN_SUBHEADINGS}개)")

    human_hits = sum(1 for p in HUMAN_VOICE_PATTERNS if re.search(p, plain))
    if human_hits < 2:
        errors.append("사람이 쓴 느낌의 표현 부족 (경험·체감 문장 2개 이상 필요)")

    casual = sum(
        1
        for p in (r"ㅋㅋ+", r"ㅎㅎ+", r"헐", r"대박", r"엥", r"흠\.\.\.")
        if re.search(p, plain)
    )
    if casual < 1:
        errors.append("친근한 사람 말투(ㅋㅋ/ㅎㅎ/헐/대박 등)가 부족합니다")

    if not re.search(r"장점|단점|주의|팁|FAQ|자주\s*묻", plain):
        errors.append("장점/단점·주의사항·팁 중 하나 이상 필요")

    return errors
