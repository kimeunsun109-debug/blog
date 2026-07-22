# -*- coding: utf-8 -*-
"""Replace POSTS_DB idea 2 with Z Fold 8 template."""
from pathlib import Path

path = Path(__file__).resolve().parent / "scripts" / "blog_posts_templates_1_4.py"
text = path.read_text(encoding="utf-8")
start = text.index("    2: {")
end = text.index("    3: {")
new_block = r'''    2: {
        "title": "Z폴드8 사전예약·가격 루머 — 사이트별 장단점 정리",
        "slug": "Z폴드8_사전예약_사이트별장단점",
        "image_mode": "iphone_real",
        "images": [
            {"file": "blog_zfold8_01_hero.png", "alt": "Z폴드8", "prompt": "Samsung foldable phone on wooden desk Korean apartment, candid iPhone photo, soft daylight", "shot": "hero"},
            {"file": "blog_zfold8_02_unpacked.png", "alt": "언팩 일정", "prompt": "person watching smartphone livestream on sofa with notebook checklist, evening lamp", "shot": "lifestyle"},
            {"file": "blog_zfold8_03_preorder.png", "alt": "사전예약", "prompt": "hands comparing shopping apps on phone for phone preorder, messy cafe table", "shot": "use"},
            {"file": "blog_zfold8_04_sites.png", "alt": "구매 사이트 비교", "prompt": "laptop and phone side by side showing shopping cart screens, home desk snapshot", "shot": "compare"},
            {"file": "blog_zfold8_05_tradein.png", "alt": "트레이드인", "prompt": "old smartphone and new foldable box on table for trade-in comparison, imperfect framing", "shot": "detail"},
            {"file": "blog_zfold8_06_closing.png", "alt": "구매 준비", "prompt": "person smiling looking at foldable phone open on desk, warm night lamp phone photo", "shot": "closing"},
        ],
        "tags": "#Z폴드8 #갤럭시Z폴드8 #사전예약 #언팩 #삼성닷컴 #쿠팡 #이통사 #가전덕후 #SuN #폴더블",
        "must_include": {
            "must_keywords": ["사전예약", "가격", "사이트"],
            "require_pros": True,
            "require_cons": True,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
저도 <b style="color:#2B6DE5;">Z폴드8</b> 출시만 기다리고 있었거든요. ㅋㅋㅋㅋ<br>
언팩·사전예약·가격 루머가 한꺼번에 쏟아지니까… 헐, 어디서 사야 이득인지부터 헷갈리더라고요.<br>
오늘은 <b>사전예약 혜택·가격 루머</b>, 그리고 <b>구매 사이트별 장단점</b>을 SuN 기준으로 길게 정리해볼게요.<br>
(공식 확정 전 정보는 보도·루머 기준이라, 결제 전엔 꼭 재확인하세요!)
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_01_hero.png" alt="Z폴드8" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📅 지금 잡힌 일정 (보도 기준)</p>
<p style="{body}">
보도에 따르면 대략 이 흐름이에요.<br>
• <b>언팩</b>: 2026-07-22 (런던) — 스펙·공식 가격 공개 예정<br>
• <b>국내 사전예약</b>: 7/28~8/3 전후<br>
• <b>사전개통</b>: 8/4 전후<br>
• <b>정식 출시</b>: 8/7 전후<br><br>
와.. 좋은데?? 싶어도, 날짜는 유통·통신사별로 하루 이틀 밀릴 수 있어요. 흠... 캘린더에 알림만 먼저 걸어두세요.
</p>

<p style="{sub}">💰 가격 루머 — 어디까지 믿을까</p>
<div style="{box}">
언론·유통가에서 거론되는 숫자(256GB 기준, 확정 아님):<br>
• Z폴드8(와이드형 등 라인업 재편 언급) — 약 220만 원대~ 보도도 있고, 달러 환산으론 더 높게 나오는 글도 있음<br>
• Z폴드8 울트라 — 약 250만 원대~ , 일부에선 300만 원대 관측도<br>
• Z플립8 — 약 160만 원대 전후 인상 루머<br><br>
<b style="color:#2B6DE5;">SuN 해석</b> — 숫자는 “감”만 잡고, 언팩 당일 공식 출고가를 기준으로 다시 계산하세요.<br>
트레이드인·카드·이통 공시지원금이 붙으면 체감가가 확 달라지거든요 ㅎㅎ
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_02_unpacked.png" alt="언팩" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🎁 사전예약에서 보통 챙기는 것</p>
<p style="{body}">
해마다 구성은 바뀌지만, 보통 이런 걸 비교해요.<br>
1️⃣ <b>예약 사은품</b>（케이스·크레딧·워치 할인 등） — 사이트마다 다름<br>
2️⃣ <b>트레이드인 추가 보상</b> — 구폰 기종·등급에 따라 편차 큼<br>
3️⃣ <b>카드 즉시할인 / 무이자</b><br>
4️⃣ <b>이통사 선택약정·공시지원</b>（자급제 vs 통신사）<br>
5️⃣ <b>배송·개통 일정</b> — 빨리 받는 게 혜택인 사람도 있어요<br><br>
저는 예전에 사은품만 보고 결제했다가… 카드 할인이 더 컸던 적 있음. 대박 반성 ㅋㅋ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_03_preorder.png" alt="사전예약" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✅ 사이트별 장점 / ❌ 단점</p>
<p style="{body}">
<b>① 삼성닷컴（자급제）</b><br>
장점: 공식 구성·예약 혜택이 깔끔, 멤버십/트레이드인 연동, AS 동선이 익숙<br>
단점: 통신 공시지원은 별도, 재고·색상 경쟁이 세면 새로고침 전쟁<br><br>
<b>② 이통사 공식몰 / 대리점（SK·KT·LGU+）</b><br>
장점: 선택약정·공시지원·결합할인으로 월 통신비까지 같이 설계 가능<br>
단점: 약정·위약금·부가서비스 끼워넣기 주의. 스펙표보다 약관이 중요<br><br>
<b>③ 쿠팡·오픈마켓·대형마트 온라인</b><br>
장점: 카드·로켓/빠른배송·프로모션 타이밍이 좋으면 체감가 ↓<br>
단점: 판매자·구성품·개봉폰/스크래치 이슈 확인 필수. 예약 혜택이 공식과 다를 수 있음<br><br>
<b>④ 오프라인 매장（삼성스토어·이통 매장）</b><br>
장점: 실물 두께·힌지·한손 그립 확인, 상담·당일 개통<br>
단점: 발품·대기, 온라인 즉시할인보다 비쌀 때도
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_04_sites.png" alt="사이트 비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧠 SuN이 고르는 순서（실사용처럼）</p>
<p style="{body}">
1️⃣ 자급제 vs 이통 — 약정 쓸지부터<br>
2️⃣ 구폰 트레이드인 견적 조회（기종·외관）<br>
3️⃣ 삼성닷컴 / 이통 / 오픈마켓 최종가만 표로 비교<br>
4️⃣ 사은품 시세 환산（안 쓰면 0원）<br>
5️⃣ 색상·용량 재고 확인 후 결제<br><br>
와.. 좋은데?? 하는 순간이 제일 위험해요. 24시간만 식히면 카드값이 울어요… 엉엉
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_05_tradein.png" alt="트레이드인" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 사전예약이 무조건 이득이에요?</b><br>
A. 사은품·조기 수령이면 이득인 경우 많아요. 근데 공식가·할인이 열린 뒤가 더 싼 해도 있어요.<br><br>
<b>Q. 자급제 vs 이통 뭐가 나아?</b><br>
A. 약정 부담 싫으면 자급제, 통신비까지 묶을 거면 이통. 정답은 가계부예요 ㅎㅎ<br><br>
<b>Q. 가격 루머 믿어도 돼?</b><br>
A. 감만. <b style="color:#2B6DE5;">언팩 당일 공식 출고가</b>가 기준입니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_zfold8_06_closing.png" alt="마무리" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
Z폴드8은 「빨리 사는 사람」보다 <b style="color:#2B6DE5;">표 만들어서 비교하는 사람</b>이 이깁니다.<br>
사전예약 혜택은 보너스고, 본체 출고가·트레이드인·약정이 본진이에요.<br>
여러분은 자급제파예요, 이통파예요? 댓글로 구폰 기종만 알려주시면 비교 포인트 같이 볼게요 👍
</p>

<p style="{tags}">{tagline}</p>
""",
    },
'''
path.write_text(text[:start] + new_block + text[end:], encoding="utf-8")
print("replaced idea 2, bytes", path.stat().st_size)
