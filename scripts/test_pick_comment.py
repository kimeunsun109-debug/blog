#!/usr/bin/env python3
"""이웃 댓글 pick_comment 주제 적합성 테스트."""

from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from comment_picker import pick_comment  # noqa: E402

# 실제 엑셀과 동일한 형태의 풀 (테스트 독립성)
POOL = [
    {"situation": "요리·레시피", "text": "레시피 간단한데 맛있어 보여요! 주말에 따라 해볼게요 😋",
     "hints": "레시피,요리법,만드는법,베이킹"},
    {"situation": "맛집·여행", "text": "사진 보니까 저도 가보고 싶어지네요~ 메뉴 추천 감사합니다!",
     "hints": "맛집,카페투어,맛집추천"},
    {"situation": "육아·반려", "text": "육아 글은 공감 포인트가 많네요 ㅠㅋㅋ 힘내세요!",
     "hints": "육아,신생아,출산,임신"},
    {"situation": "반려동물", "text": "강아지(고양이)가 너무 귀여워요!! 엄마미소짓고 갑니다.",
     "hints": "강아지,고양이,반려견,반려묘"},
    {"situation": "강의·교육", "text": "강의 내용 정리해주셔서 이해가 한결 쉬워졌어요. 감사합니다!",
     "hints": "강의,강연,수업,교육,세미나,수강"},
    {"situation": "건강·의료", "text": "증상 정리해 주셔서 참고가 많이 됐어요. 좋은 정보 감사합니다.",
     "hints": "증상,병원,디스크,치료,후유증,질환"},
    {"situation": "운동·건강", "text": "꾸준히 하시는 게 대단해요! 저도 자극 받고 갑니다 💪",
     "hints": "헬스장,다이어트식단,운동루틴,홈트"},
    {"situation": "재테크·경제", "text": "요즘 경제 글 많이 보는데 정리가 명확해서 좋았어요",
     "hints": "재테크,주식,금리,환율,대출"},
    {"situation": "스마트홈·IoT", "text": "스마트홈은 막상 연동할 때 삽질 많은데… 팁 공유해주셔서 감사해요",
     "hints": "스마트홈,IoT,스마트싱스"},
    {"situation": "IT·가전 리뷰", "text": "저도 비슷한 거 고민 중이었는데, 정리 잘해주셨네요^^",
     "hints": "내돈내산,사용기,가전"},
    {"situation": "마무리·응원", "text": "좋은 글 감사합니다~ 다음 글도 기대할게요!", "hints": ""},
    {"situation": "마무리·응원", "text": "오늘도 좋은 정보 얻고 갑니다. 행복한 하루 되세요!", "hints": ""},
    {"situation": "마무리·응원", "text": "유익한 내용이었어요. 공유해주셔서 감사합니다!", "hints": ""},
    {"situation": "인사·첫방문", "text": "안녕하세요~! 유용한 글이네요. 감사히 잘 읽고 가요😊",
     "hints": "첫방문,인사드려"},
]

FOOD_COMMENTS = {
    "레시피 간단한데 맛있어 보여요! 주말에 따라 해볼게요 😋",
    "사진 보니까 저도 가보고 싶어지네요~ 메뉴 추천 감사합니다!",
}
PET_COMMENTS = {
    "육아 글은 공감 포인트가 많네요 ㅠㅋㅋ 힘내세요!",
    "강아지(고양이)가 너무 귀여워요!! 엄마미소짓고 갑니다.",
}


class PickCommentRelevanceTests(unittest.TestCase):
    def setUp(self) -> None:
        random.seed(42)

    def _many(self, title: str, body: str, n: int = 40) -> list[str]:
        return [pick_comment(title, body, POOL) for _ in range(n)]

    def test_medical_post_never_gets_food_comment(self) -> None:
        title = "목디스크 초기증상, 손 저림이 반복된다면 놓치기 쉬운 신호"
        body = (
            "목디스크는 잘못된 자세로 만들어지는 경우가 많다. "
            "스트레칭 방법을 정리하고 사진도 첨부했다. "
            "맛있게 저녁 먹고 난 뒤에도 통증이 있다면 병원 상담을."
        )
        picks = self._many(title, body)
        for p in picks:
            self.assertNotIn(p, FOOD_COMMENTS)
            self.assertNotIn(p, PET_COMMENTS)
        # 건강·의료 또는 안전한 마무리여야 함
        allowed_prefix = ("증상 정리", "좋은 글", "오늘도 좋은", "유익한 내용", "안녕하세요")
        for p in picks:
            self.assertTrue(any(p.startswith(a) or a in p for a in allowed_prefix), p)

    def test_lecture_post_never_gets_delicious_comment(self) -> None:
        title = "진지한 파이썬 기초 강의 후기 정리"
        body = (
            "오늘 수업에서 클래스를 만드는 법을 배웠다. "
            "교재 사진도 남기고 맛있는 간식도 먹었다. "
            "아이 키우듯 차근차근 복습 추천."
        )
        picks = self._many(title, body)
        for p in picks:
            self.assertNotIn(p, FOOD_COMMENTS)
            self.assertNotIn("맛있어", p)
        self.assertTrue(any("강의" in p or "핵심" in p or "유익" in p or "감사" in p for p in picks))

    def test_recipe_title_can_get_food_comment(self) -> None:
        title = "초간단 김치찌개 레시피 만드는법"
        body = "재료는 김치와 돼지고기. 보글보글 끓이면 끝!"
        picks = self._many(title, body, n=30)
        self.assertTrue(any(p in FOOD_COMMENTS or "레시피" in p or "재료" in p for p in picks))

    def test_car_mat_review_not_parenting(self) -> None:
        title = "청소는 쉽게, 스타일은 살리게! 메이튼 TPE 카매트 후기"
        body = "아이 카시트 아래에도 깔아봤는데 청소가 편하다. 엄마들도 좋아할 만."
        picks = self._many(title, body)
        for p in picks:
            self.assertNotIn(p, PET_COMMENTS)
            self.assertNotIn(p, FOOD_COMMENTS)

    def test_samsung_stock_not_recipe(self) -> None:
        title = "삼성 파운드리 관련주 2나노 수주전 본격화"
        body = "시장이 만드는 기회. 사진 자료와 정리. 추천 종목은 아님."
        picks = self._many(title, body)
        for p in picks:
            self.assertNotIn(p, FOOD_COMMENTS)

    def test_chat_gpt_post_not_recipe(self) -> None:
        title = "ChatGPT Work와 일반 대화, 무엇이 다를까?"
        body = "프롬프트를 만드는 팁을 정리했다. 사진 없음."
        picks = self._many(title, body)
        for p in picks:
            self.assertNotIn(p, FOOD_COMMENTS)


if __name__ == "__main__":
    unittest.main()
