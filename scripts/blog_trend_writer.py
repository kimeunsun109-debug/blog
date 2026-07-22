"""데이터랩 트렌드 키워드 → SuN 말투 트렌드 글 1편 생성."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from blog_datalab import pick_trend_keyword, save_trend_brief, save_used_trend, slugify_keyword, fetch_trend_candidates
from blog_post_quality import infer_image_mode
from blog_styles import BODY, BOX, HL, SUBHEAD, TAGS
from blog_voice import apply_emphasis_quotes

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
IMAGES = ROOT / "images"


def _image_prompts(keyword: str, mode: str) -> list[dict]:
    slug = slugify_keyword(keyword)
    day = date.today().strftime("%m%d")
    base = f"blog_trend_{day}_{slug}"
    if mode == "bear":
        scenes = [
            ("01_hero", "hero", f"teddy bear staring at shopping search chart about {keyword}"),
            ("02_store", "use", f"teddy bear comparing {keyword} products in a mart aisle"),
            ("03_home", "lifestyle", f"teddy bear bringing {keyword} into a cozy Korean apartment"),
            ("04_tip", "detail", f"teddy bear holding a tip sticky note next to {keyword}"),
            ("05_fail", "compare", f"teddy bear making a funny mistake while using {keyword}"),
            ("06_bye", "closing", f"teddy bear waving after finally choosing a {keyword}"),
        ]
    else:
        scenes = [
            ("01_hero", "hero", f"{keyword} in a real Korean living room, candid iPhone photo"),
            ("02_hands", "use", f"hands checking {keyword} label or remote, messy home table"),
            ("03_detail", "detail", f"close-up of {keyword} texture buttons ports, phone snapshot"),
            ("04_life", "lifestyle", f"family daily life with {keyword} quietly in background"),
            ("05_tip", "compare", f"two {keyword} options side by side on floor, imperfect framing"),
            ("06_night", "closing", f"evening apartment with {keyword} on, warm lamp, phone photo"),
        ]
    out = []
    for suffix, shot, prompt in scenes:
        out.append(
            {
                "file": f"{base}_{suffix}.png",
                "alt": keyword,
                "prompt": prompt,
                "shot": shot,
                "image_mode": mode,
            }
        )
    return out


def build_trend_spec(keyword: str, *, category: str = "") -> dict:
    mode = infer_image_mode(title=keyword, prompt=keyword)
    # 가전·생활템은 대부분 실사
    if any(x in keyword for x in ("선풍", "제습", "정수", "냉장", "에어", "청소", "비데", "건조", "텀블")):
        mode = "iphone_real"
    imgs = _image_prompts(keyword, mode)
    cat_bit = f"（{category}）" if category else ""
    title = f"{keyword} 왜 이렇게 검색 많지? — 데이터랩 훑고 우리 집 기준으로 정리{cat_bit}"
    tags = (
        f"#{keyword} #네이버데이터랩 #검색트렌드 #가전덕후 #SuN "
        f"#생활가전 #실사용후기 #여름가전 #스마트홈 #솔직후기"
    )
    k = keyword
    html = f"""
<p style="{{body}}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
요즘 네이버 데이터랩 보니까 <b style="color:{HL};">{k}</b> 검색이 은근 불타더라고요.<br>
저도 또 충동구매 각인가 싶어서 ㅋㅋㅋㅋ 일단 장바구니 넣기 전에 정리해보기로 했어요.<br>
오늘은 <b>왜 뜨는지</b>, <b>살 때 뭐 보면 되는지</b>, <b>안 사도 되는 사람</b>까지 — 자조적으로, 편하게 풀어볼게요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[0]['file']}" alt="{k}" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">🔥 왜 지금 {k} 이야긴가?</p>
<p style="{{body}}">
데이터랩 쇼핑 인사이트에서 관련 카테고리 인기 검색어를 보면, {k}가 상위권에 자주 보여요.<br>
헐… 남들도 나랑 같은 고민 하는 거였어? 싶은 그 기분 ㅋㅋ<br><br>
솔직히 말하면 — 저는 트렌드 보고 와.. 좋은데?? 하고 바로 결제했다가,<br>
며칠 뒤에 흠... 우리 집엔 과했나 하고 반성하는 타입이에요. 엉엉 울고싶다… (카드값)<br><br>
그래서 이번엔 <b style="color:{HL};">검색량 = 구매 신호</b>로만 보지 말고, <b>우리 집 환경</b>에 맞는지부터 볼게요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[1]['file']}" alt="{k} 고르기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">🧠 {k} 고르기 전에 체크할 3가지</p>
<div style="{{box}}">
<b style="color:{HL};">1) 공간·소음</b><br>
우리 집 평수·층간소음·창문 방향 — 스펙표보다 이게 먼저예요.<br><br>
<b style="color:{HL};">2) 전기요금·유지비</b><br>
싸게 산 다음에 전기세 맞으면… 엥? 이게 맞나? 싶거든요 ㅎㅎ<br><br>
<b style="color:{HL};">3) AS·필터·소모품</b><br>
대박 저렴이 함정 — 필터값이 본체 따라잡는 경우가 있어요.
</div>

<p style="{{body}}">
직접 매장 가서 만져보면 「사진이랑 느낌이 다른」 제품이 꼭 한두 개 나와요.<br>
온라인 리뷰만 믿다가 낭패 본 적, SuN도 있어요. 반성문 쓸 뻔 ㅋㅋ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[2]['file']}" alt="{k} 일상" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">✅ 장점 / ❌ 단점 (솔직 버전)</p>
<p style="{{body}}">
<b>장점</b> — 검색이 많은 건 이유가 있어요. 계절·라이프스타일 이슈랑 잘 맞을 때 체감이 큼.<br>
<b>단점</b> — 유행 타면 옵션이 너무 많아서 선택 장애… 저 같은 고민러에겐 지옥이에요 ㅋㅋㅋ<br>
<b>주의</b> — 「인기 = 우리 집 정답」은 아님. 원룸이랑 대단지는 필요 조건이 완전 달라요.<br><br>
<b>SuN 팁</b> — 장바구니에 넣고 <b style="color:{HL};">24시간만 식히기</b>. 그사이에 리뷰·전기세·크기 다시 보면 충동이 좀 가라앉아요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[3]['file']}" alt="팁" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">🛠️ 실사용처럼 쓰는 방법</p>
<p style="{{body}}">
1️⃣ 지금 불편한 점이 뭔지 한 줄로 적기 (더움? 습함? 물맛? 청소? 위생?)<br>
2️⃣ {k}가 그 불편을 <b>직접</b> 해결하는지 확인 — 「있으면 멋짐」은 보류<br>
3️⃣ 비슷 제품 2개만 남겨서 비교 (5개 넘기면 멘탈 나감… 경험자 인증)<br>
4️⃣ 할인·카드·멤버십보다 <b style="color:{HL};">반품·설치비·추가자재</b> 먼저<br>
5️⃣ 사면 첫 주에 소음·누수·냄새·발열 체크 — 이상하면 바로 AS<br><br>
와.. 좋은데?? 싶어도, 설치 공간 사진 한 장 찍어두고 줄자 대보면<br>
「어? 문 안 열려」 하는 날이 옵니다. 저만 그런 거 아니죠? ㅋㅋㅋ<br><br>
그리고 리뷰는 <b>최근 3개월</b>만 보세요. 예전에 잘 나던 제품이 펌웨어·부품 바뀌는 경우도 있어요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[4]['file']}" alt="실수" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">😅 SuN의 자조 포인트 (공감 환영)</p>
<p style="{{body}}">
저는 트렌드 키워드 보면 일단 설레요. 그다음 장바구니. 그다음 야식. 그다음 후회.<br>
완벽한 소비자가 아니라서… 그래서 이 글도 <b>저에게 하는 잔소리</b>에 가깝습니다 ㅎㅎ<br><br>
「남들 많이 찾아 = 나도 사야지」는 쇼핑 앱이 제일 좋아하는 문장이에요.<br>
우린 반대로 가면 됩니다. <b style="color:{HL};">검색은 관심, 결제는 필요</b>. 이 한 줄만 기억해도 충동이 좀 줄어요.<br><br>
대박 할인해도 안 쓰는 물건은 그냥 자리만 차지하더라고요. 집 평수는 안 늘어나는데 물건만 늘어나는 마법… 엉엉.
</p>

<p style="{{sub}}">❓ 자주 묻는 질문</p>
<p style="{{body}}">
<b>Q. 지금 안 사면 손해예요?</b><br>
A. 계절 가전이면 타이밍이 있긴 해요. 근데 「품절임박」 문구에 흔들리진 마세요 ㅋㅋ 저도 속아봤습니다.<br><br>
<b>Q. 저가 vs 중가 뭐가 나아?</b><br>
A. 매일 쓰는 거면 중가가 정신건강에 이득인 경우 많아요. 가끔 쓰는 건 저가도 OK.<br><br>
<b>Q. 데이터랩 상위면 무조건 사도 돼?</b><br>
A. 아니요. 검색은 「관심」이지 「우리 집 적합」이 아니에요. 헐 당연한 소린데 자꾸 잊어요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="{imgs[5]['file']}" alt="마무리" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{{sub}}">📌 SuN 추가 메모</p>
<p style="{{body}}">
트렌드 글은 「남들 살 때 같이 사기」용이 아니라, <b style="color:{HL};">충동을 한 박자 늦추는</b> 용으로 쓰려고요.<br>
여러분 집은 {k} 고민 중이세요? 평수·가족 구성 알려주시면 댓글로 같이 골라볼게요 👍<br><br>
비슷한 검색어 더 뜨면 다음에도 데이터랩 기준으로 풀어볼게요. 오늘은 여기까지~
</p>

<p style="{{body}}">
<b>SuN 한마디 더</b> — 이 글은 정답 강의가 아니라 <b>우리 집 기준 메모</b>예요.<br>
제품·가격·정책은 하루아침에 바뀌니까, 결제 전엔 공식 스펙 한 번 더 보세요 😊<br>
저는 또 장바구니에서 밤새 고민하다 아침에 「흠...」 하고 비우는 중일지도… ㅋㅋ
</p>

<p style="{{sub}}">💡 SuN의 솔직 한줄평</p>
<p style="{{body}}">
{k} — 지금 검색 많은 건 맞아요. 근데 <b style="color:{HL};">유행 따라 사면 집이 전시장</b> 됩니다.<br>
필요→공간→유지비 순으로 보면, 의외로 「안 사도 되는 날」이 더 편할 수도 있어요 ㅎㅎ<br><br>
다음에 또 데이터랩에서 불타는 키워드 있으면 들고 올게요. 즐독~ 👋
</p>

<p style="{{tags}}">{{tagline}}</p>
"""
    return {
        "title": title,
        "slug": f"트렌드_{slugify_keyword(keyword)}",
        "images": imgs,
        "image_mode": mode,
        "tags": tags,
        "html": html,
        "trend_keyword": keyword,
        "must_include": {"must_keywords": [keyword]},
    }


def make_today_trend_spec() -> dict | None:
    cands = fetch_trend_candidates()
    picked = pick_trend_keyword()
    if not picked:
        return None
    save_trend_brief(picked, cands)
    return build_trend_spec(picked["keyword"], category=picked.get("category", ""))


def finalize_trend_html(spec: dict) -> str:
    body = spec["html"].format(body=BODY, sub=SUBHEAD, box=BOX, tags=TAGS, tagline=spec["tags"])
    return apply_emphasis_quotes(body)


if __name__ == "__main__":
    spec = make_today_trend_spec()
    if not spec:
        raise SystemExit("트렌드 키워드 없음")
    print(spec["title"])
    print([i["file"] for i in spec["images"]])
    print("mode", spec["image_mode"])
