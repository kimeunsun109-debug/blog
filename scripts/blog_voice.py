"""SuN 말투 — 친근한 대화체·사람 반응·중요문장 파란 굵게."""

from __future__ import annotations

import re

from blog_styles import HL

# 「중요문장」 → 굵은 파란색 (기계적 따옴표 기호 제거)
_QUOTE_RE = re.compile(r"「([^」]{1,80})」")


def hl(text: str) -> str:
    """템플릿에서 중요 문장용 헬퍼."""
    return f'<b style="color:{HL};">{text}</b>'


def apply_emphasis_quotes(html: str) -> str:
    """본문의 「…」 를 굵은 파란색으로 치환."""

    def _repl(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if not inner:
            return m.group(0)
        # 이미 태그 안이면 스킵하지 않음 — 단순 치환
        return f'<b style="color:{HL};">{inner}</b>'

    return _QUOTE_RE.sub(_repl, html)


# 검증용 — 사람 말투 패턴 (품질 체크)
CASUAL_VOICE_PATTERNS = [
    r"ㅋㅋ+",
    r"ㅎㅎ+",
    r"헐",
    r"대박",
    r"엥",
    r"와\.\.",
    r"좋은데\?\?",
    r"이게\s*맞나",
    r"엉엉",
    r"흠\.\.\.",
    r"ㅠㅠ+",
    r"😅|🙄|😊|👍|👋",
]


def count_casual_hits(plain: str) -> int:
    return sum(1 for p in CASUAL_VOICE_PATTERNS if re.search(p, plain))


# 트렌드/동적 글에 섞을 짧은 반응 (과하면 어색하니 소수만)
REACTION_BITS = [
    "ㅋㅋㅋㅋ",
    "ㅎㅎ",
    "헐…",
    "대박.",
    "엥?",
    "와.. 좋은데??",
    "흠...",
    "이게 맞나?",
    "엉엉 울고싶다",
    "진짜 사람 같아야지… 나도 가끔 AI 말투 나는 거 같아서 반성 중이에요 ㅋㅋ",
]
