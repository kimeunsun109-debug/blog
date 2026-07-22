"""POSTS_DB 템플릿 — 아이디어 1~4 (Premium v3)"""

POSTS_DB_1_4: dict[int, dict] = {
    1: {
        "title": "LG전자, 역대 최대 실적은 어떻게 나왔을까? — 숫자 뒤에 숨은 이유 쉽게 풀어봤어요",
        "slug": "LG전자_역대최대실적_분석",
        "images": [
            {"file": "blog_lg_01_tv_showroom.png", "alt": "LG전자 TV 전시", "prompt": "LG OLED TV display in electronics store showroom, customer browsing, soft indoor lighting", "shot": "hero"},
            {"file": "blog_lg_02_earnings.png", "alt": "실적 기사", "prompt": "person reading earnings news on tablet at home desk, coffee mug, morning window light", "shot": "use"},
            {"file": "blog_lg_03_appliance.png", "alt": "생활가전", "prompt": "modern kitchen with LG style refrigerator and washer, Korean apartment interior, lived-in feel", "shot": "lifestyle"},
            {"file": "blog_lg_04_vehicle.png", "alt": "전장·배터리", "prompt": "EV battery pack and automotive electronics components on workshop table, tech blogger hands", "shot": "detail"},
            {"file": "blog_lg_05_compare.png", "alt": "사업부 비교", "prompt": "handwritten bar chart comparing business segments on notebook, pen and calculator on wooden desk", "shot": "compare"},
            {"file": "blog_lg_06_closing.png", "alt": "거실 TV 시청", "prompt": "family watching TV in cozy living room evening, warm lamp light, casual smartphone photo feel", "shot": "closing"},
        ],
        "tags": "#LG전자 #실적 #OLED #가전 #전장 #배터리 #가전덕후 #SuN #주식 #IT #생활가전 #CES",
        "must_include": {"must_keywords": ["왜"], "min_list_items": 3},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
뉴스 틀면 LG전자 「역대 최대 실적」 기사가 자주 보이더라고요. 솔직히 처음엔 「또 올랐구나」 정도로만 넘겼는데, 막상 우리 집에 LG TV·세탁기가 있는 입장에서 궁금해졌어요.<br>
<b>숫자는 좋아 보이는데, 도대체 어디서 돈이 나온 걸까?</b> 가전만 잘 팔린 건지, 다른 사업도 끼어 있는지 — 오늘은 뉴스 말투 말고 SuN이 이해한 대로 풀어볼게요!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_01_tv_showroom.png" alt="LG TV 전시" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📊 「역대 최대 실적」 — 뭘 의미하나요?</p>
<p style="{body}">
실적 발표에서 자주 나오는 말이에요. 보통 <b>매출</b>이든 <b>영업이익</b>이든 과거 분기·연간 기록을 갈아치웠다는 뜻이죠.<br><br>
LG전자는 TV·냉장고 같은 <b>생활가전(H&A)</b>, <b>HE</b>(디스플레이·전자부품), <b>VS</b>(차량용 전장·배터리) 등 사업부가 여러 개예요. 그래서 「LG전자 실적 좋다」 한 줄로 끝내면, 실제로는 <b>어느 부문이 끌어올렸는지</b>를 봐야 감이 옵니다.<br>
저도 처음에는 헷갈렸는데, 분기 실적 요약표에서 사업부별 영업이익만이라도 한번 훑어보니 훨씬 이해가 빨라졌어요 ㅎㅎ
</p>

<p style="{sub}">📺 ① TV·OLED — 여전히 강한 프리미엄 축</p>
<p style="{body}">
거실 TV 고를 때 OLED vs QLED 비교해 보신 분 많으실 거예요. LG는 OLED 쪽에서 <b>프리미엄 시장</b>을 오래 밀어왔고, 고가 TV 비중이 높을수록 이익률에 도움이 됩니다.<br><br>
<b>체감 포인트</b><br>
• 대형·고급 TV 수요 — 65인치 이상, 게이밍·홈시어터 니즈<br>
• 패널·브랜드 프리미엄 — 「그냥 TV」가 아니라 「거실 중심」으로 파는 전략<br>
• 환율·원자재 — 이건 기업 입장에선 변수지만, 가격 전략과 같이 움직임<br><br>
우리 집도 OLED 쓰는데, 밝은 낮에는 유리 반사가 신경 쓰이긴 해도 <b>야간 영화 감상</b>은 생각보다 만족도가 높았어요. 실적 이야기랑 연결하면 「프리미엄 TV를 고르는 사람」이 줄지 않았다는 쪽으로 읽을 수 있죠.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_02_earnings.png" alt="실적 기사" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🏠 ② 생활가전 — 조용히, 꾸준히</p>
<p style="{body}">
TV보다 덜 화려해 보이지만, 냉장고·세탁기·건조기·식기세척기는 <b>교체 주기가 길어도 시장이 큽니다.</b><br>
• <b>프리미엄·스팀·AI 기능</b> — ThinQ 연동, 에너지 효율, 맞춤 세탁 같은 프리미엄 라인이 이익에 기여<br>
• <b>북미·유럽</b> — 해외 가전 시장에서 브랜드 인지도가 실적과 직결<br>
• <b>원가·물류</b> — 컨테이너·부품값이 안정되면 가전 이익이 한결 편해지는 편<br><br>
「AI 냉장고」 같은 말은 마케팅처럼 들리지만, 실제로는 <b>센서·카메라·앱 연동</b>이 붙으면서 고가 모델 비중이 늘어나는 흐름이랑 맞닿아 있어요. 다음 글에서 냉장고 AI도 따로 다룰 예정이에요!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_03_appliance.png" alt="생활가전" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🔋 ③ 전장·배터리 — 숫자를 바꾸는 변수</p>
<p style="{body}">
요즘 실적 기사에서 자주 등장하는 게 <b>전장(VS)</b> 쪽이에요. 전기차·하이브리드가 늘면 배터리·전자부품 수요도 같이 올라가죠.<br>
• 배터리·전력전자 — ESS(에너지 저장)까지 엮이면 「가전 회사」 이미지를 넘어섭니다<br>
• 자동차 OEM과의 관계 — 장기 계약·물량이 실적 변동성을 줄이는 경우도<br>
• 기술 전환 — LFP·4680 같은 배터리 트렌드는 뉴스만 봐도 어렵지만, 「전장이 성장 사업」이라는 큰 그림은 기억해 두면 좋아요<br><br>
가전덕후 입장에선 멀게 느껴질 수 있는데, <b>LG전자 주가·실적 얘기</b>를 들을 때 「TV만 보지 말 것」 정도로 알아두면 뉴스 읽기가 덜 허전합니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_04_vehicle.png" alt="전장·배터리" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 왜 지금 역대급이 나올 수 있었을까?</p>
<div style="{box}">
<b style="color:#E8837A;">프리미엄·고부가 제품 비중 ↑</b> — 싼 물량보다 마진 좋은 제품<br>
<b style="color:#E8837A;">사업 포트폴리오 분산</b> — TV 한 방이 아니라 전장·가전·부품이 같이 받쳐 줌<br>
<b style="color:#E8837A;">비용 구조 조정</b> — 생산·물류·재고 관리 (기업마다 시기는 다름)<br>
<b style="color:#E8837A;">환율·수요 사이클</b> — 해외 매출 비중 큰 회사는 환율이 체감에 크게 작용<br><br>
<b style="color:#8A8580;">주의</b> — 「역대 최대」는 <b>그 시점</b>의 기록이에요. 다음 분기에 원자재·수요가 바뀌면 달라질 수 있습니다. 투자 판단은 뉴스 한 줄로 끝내기보다 공시·사업부별 숫자를 보는 게 안전해요.
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_05_compare.png" alt="사업부 비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🛒 우리 소비자한테는 뭐가 달라지나?</p>
<p style="{body}">
실적이 좋다고 내일 TV가 싸지진 않아요 ㅋㅋ 다만 이런 연결은 있어요.<br>
• <b>R&D·신제품</b> — OLED·무드업·AI 가전 같은 신기능 출시 속도<br>
• <b>A/S·펌웨어</b> — 장기적으로 OS·ThinQ 업데이트를 얼마나 밀어줄지<br>
• <b>프로모션</b> — 분기 말·연말에 세일 폭이 달라질 수 있음<br><br>
<b>추천</b> — 실적 뉴스 볼 때 「어떤 사업부가 좋았는지」만 체크해 두고, 내가 살 가전은 <b>우리 집 사용 환경</b> 기준으로 고르세요. SuN은 여전히 스펙表보다 <b>실사용 후기·A/S 후기</b>를 더 믿는 편이에요.
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 실적 좋으면 주식만 보면 되나요?</b><br>
A. 투자는 개인 판단이에요. 실적은 참고 자료 중 하나일 뿐, 전망·valuation·리스크도 봐야 합니다.<br><br>
<b>Q. 삼성전자랑 뭐가 다르게 읽나요?</b><br>
A. 사업 구조가 달라요. 반도체 비중·가전·디스플레이 비중이 회사마다 다르니 같은 「최대 실적」이라도 원인 분석이 달라집니다.<br><br>
<b>Q. 가전 살 때 실적 뉴스 참고할 만한가요?</b><br>
A. 「회사가 버티고 R&D를 밀어주는지」 정도의 간접 신호로는 OK. 모델 선택은 여전히 리뷰·매장 시연·우리 집 설치 조건이 우선!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_lg_06_closing.png" alt="거실 TV" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
LG전자 역대 최대 실적은 <b>TV만 잘 팔린 게 아니라</b>, 프리미엄 가전·전장·부품이 겹치면서 나온 그림에 가깝다고 이해했어요.<br>
뉴스 헤드라인만 보면 멀게 느껴지는데, 사업부별로 한번 쪼개 보면 「아, 우리 거실 TV랑도 연결되네」 싶더라고요.<br><br>
집에 LG 가전 뭐 쓰고 계세요? TV인지 세탁기인지 댓글로 알려주시면, 그 제품 위주로 후기도 이어서 써볼게요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
    2: {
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
와.. 좋은데?? 하는 순간이 제일 위험해요. 24시간만 식히면 카드값이 울어요… 엉엉<br><br>
직접 표로 적어보면 생각보다 단순해져요. 저도 처음엔 앱 다섯 개 열어놓고 멘탈 나갔는데,<br>
결국 <b style="color:#2B6DE5;">최종가 / 약정 / 수령일</b> 세 줄만 남기니까 결정이 빨라졌습니다.<br>
예약 오픈 전에는 구폰 외관 사진·IMEI·멤버십 포인트만 미리 준비해 두세요. 당일엔 손이 빨라야 하거든요 ㅋㅋ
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
    3: {
        "title": "가열식 가습기, 세균 없이 쓸 수 있을까? — 장단점 솔직 정리",
        "slug": "가열식가습기_장단점_세균",
        "images": [
            {"file": "blog_humid_01_winter.png", "alt": "겨울 거실", "prompt": "Korean living room winter dry air, humidifier steam visible, cozy blanket on sofa", "shot": "hero"},
            {"file": "blog_humid_02_boiling.png", "alt": "가열식 원리", "prompt": "heated humidifier boiling water chamber close-up, safe home appliance detail shot", "shot": "detail"},
            {"file": "blog_humid_03_clean.png", "alt": "세척", "prompt": "person cleaning humidifier water tank at kitchen sink, rubber gloves, realistic home", "shot": "use"},
            {"file": "blog_humid_04_ultrasonic.png", "alt": "초음파 vs 가열", "prompt": "two humidifiers side by side on table comparison, handwritten note labels", "shot": "compare"},
            {"file": "blog_humid_05_child.png", "alt": "아이 방", "prompt": "humidifier in child bedroom corner, soft night light, safety distance from bed", "shot": "lifestyle"},
            {"file": "blog_humid_06_meter.png", "alt": "습도계", "prompt": "digital hygrometer showing humidity percentage on desk near humidifier steam", "shot": "closing"},
        ],
        "tags": "#가습기 #가열식가습기 #초음파가습기 #세균 #겨울가전 #가전덕후 #SuN #건조 #아이방 #습도 #생활가전",
        "must_include": {"require_pros": True, "require_cons": True, "must_keywords": ["세균"]},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
겨울만 되면 「가습기 살균」「가열식이면 세균 없다」 광고가 많죠. 저도 아이 키울 때 초음파 가습기 백수오 이슈 보고 한동안 무섭게 굴러다녔거든요 ㅠㅠ<br>
그래서 <b>가열식 가습기</b>로 바꿨는데 — 「정말 세균 걱정 없나?」 「단점은 없나?」 궁금한 게 한가지가 아니더라고요.<br>
오늘은 <b>가열식 가습기 장단점</b>을 SuN이 직접 써본 기준으로, 세균·관리·전기세까지 솔직하게 정리해볼게요!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_01_winter.png" alt="겨울 거실" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💨 가열식 가습기 — 원리부터 알면 고르기 쉬워요</p>
<p style="{body}">
<b>초음파 가습기</b>는 물을 진동으로 안개처럼 뿜고, <b>가열식(가열가습)</b>은 물을 <b>끓여서</b> 수증기를 내보냅니다.<br><br>
끓이면 → <b>99% 이상 세균·바이러스가 사멸</b>한다는 설명을 많이 봤을 거예요. 실험실 조건과 실제 가정은 다를 수 있지만, 「차가운 물 그대로 분무」보다는 <b>위생 측면에서 유리한 편</b>인 건 맞아요.<br>
다만 「세균이 0」이 아니라 — <b>물탱크·출수구·주변 관리</b>를 소홀히 하면 여전히 문제 생깁니다. 「가열식이면 방치해도 된다」는 오해는 금물!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_02_boiling.png" alt="가열 원리" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✅ 장점 — SuN이 체감한 부분</p>
<div style="{box}">
<b style="color:#E8837A;">① 위생·안심감</b> — 아이·노약자 방에 쓸 때 심리적 부담이 줄어듦<br>
<b style="color:#E8837A;">② 따뜻한 수증기</b> — 겨울에 방 온도랑 같이 올라가 체감 습도↑ (전기세는 별개 ㅎㅎ)<br>
<b style="color:#E8837A;">③ 백수오·미세분말 걱정 ↓</b> — 초음파식 white dust 이슈 상대적으로 적음 (수질·모델 따라 다름)<br>
<b style="color:#E8837A;">④ 살균 모드·자동 전원</b> — 일부 모델은 가열 후 냉각까지 설계<br><br>
<b style="color:#8A8580;">SuN 경험</b> — 초음파 쓸 때보다 「물 갈아주기」 스트레스는 줄었어요. 그래도 <b>매일 잔수 버리기</b>는 합니다.
</div>

<p style="{sub}">😅 단점 — 광고에서 잘 안 말해 주는 것</p>
<p style="{body}">
<b>① 전기세</b> — 끓이니까 초음파보다 전력 많이 씀. 밤새 풀가동하면 고지서 체감<br>
<b>② 소음·뜸</b> — 끓는 소리, 가열 시간 동안 습도 올라가는 속도가 느림<br>
<b>③ 뜨거운 증기·화상</b> — 아이 방은 <b>거리·난간</b> 필수. 출수구 근처 손 대지 않게<br>
<b>④ 석회·물때</b> — 수돗물 쓰면 가열판·탱크에 하얀 때. 정수·정기 세척 필요<br>
<b>⑤ 가격·부피</b> — 같은 가습량이면 초음파보다 크고 무거운 편<br><br>
「세균 없음」 ≠ 「관리 없음」 — 이 한 줄만 기억해도 반은 성공입니다!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_03_clean.png" alt="세척" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🆚 초음파·가열식·기화식 — 한눈에 비교</p>
<div style="{box}">
<b style="color:#E8837A;">초음파</b> — 저렴·조용·습도 빠름 / 위생·white dust·관리 부담<br>
<b style="color:#E8837A;">가열식</b> — 위생·안심 / 전기·소음·느린 가습<br>
<b style="color:#E8837A;">기화식(자연기화)</b> — 필터로 증발·위생 중간 / 필터 교체 비용·속도<br><br>
<b style="color:#8A8580;">SuN 추천</b> — <b>아이·알레르기·위생 최우선</b> → 가열식 or 기화식 / <b>전기·예산</b> → 초음파+관리 철저 or 기화식
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_04_ultrasonic.png" alt="비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧼 세균 없이 쓰려면 — 관리 루틴 5가지</p>
<p style="{body}">
1️⃣ <b>매일 잔수 버리기</b> — 하루치 물만 쓰고 탱크 말리기<br>
2️⃣ <b>주 1~2회 세척</b> — 구연산·베이킹소다 or 전용 세정제 (제조사 권장)<br>
3️⃣ <b>정수·깨끗한 물</b> — 수돗물 그대로보다 정수기 물이 때 덜 남는 편<br>
4️⃣ <b>습도 40~60%</b> — 너무 높이면 곰팡이·진드기. <b>습도계</b> 필수!<br>
5️⃣ <b>여름엔 보관</b> — 안 쓸 땐 완전 건조 후 보관, 곰팡이 방지<br><br>
가열식이라도 <b>2주 방치한 물</b>은… SuN도 실험 안 합니다. 그냥 버리세요 😅
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_05_child.png" alt="아이 방" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🛒 구매 전 체크 · 전기세 감</p>
<p style="{body}">
• <b>가습량(ml/h)</b> — 방 크기(평수)에 맞게. 작으면 밤새 돌려도 건조<br>
• <b>저수조 용량</b> — 밤에 채울 양·보충 빈도<br>
• <b>타이머·습도 센서</b> — 과습·과전력 방지<br>
• <b>전기료</b> — 300~500W급 밤 8시간이면 월 수천~만 원대도 가능 (요금제·시간 따라)<br>
• <b>AS·부품</b> — 가열판·밸브 교체 가능 여부<br><br>
<b>전기세 아끼는 팁</b> — 습도 목표 도달하면 OFF, <b>가습+환기</b> 번갈아, 거실만 집중 가동
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_humid_06_meter.png" alt="습도계" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 가열식이면 백수오 걱정 없나요?</b><br>
A. 초음파 white dust 이슈는 상대적으로 적은 편. 수질·모델은 확인하세요.<br><br>
<b>Q. 에센셜 오일 넣어도 되나요?</b><br>
A. 제조사 금지 모델 많음. 가열판 막히면 AS 대상 — 설명서 따르기!<br><br>
<b>Q. 하루 종일 켜두나요?</b><br>
A. SuN은 취침 2~3시간 전 ON, 목표 습도 되면 타이머 OFF. 밤새 풀가동은 전기·과습 주의.
</p>
<p style="{sub}">🏠 우리 집 겨울 습도 — 실제 숫자로 보면</p>
<p style="{body}">
SuN은 <b>습도계</b>를 TV 옆에 두고 봤어요. 난방 풀가동이면 25%까지 떨어지더라고요.<br>
가열식 켜고 1시간 — 45% 전후. <b>과습(60%↑)</b>은 창문 5분 환기로 맞춥니다.<br>
아이 방은 <b>40~50%</b> 유지가 코·목 건조와 곰팡이 사이에서 무난했어요.
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
가열식 가습기는 「<b>세균 걱정 줄이는 선택</b>」으로는 충분히 값어치 있었어요. 대신 전기·소음·관리는 포기 못 합니다.<br>
「완전 무관리」는 없고, 「관리 부담 줄이기」에 가깝다고 보면 기대치 맞추기 좋아요.<br><br>
지금 가습기 뭐 쓰세요? 댓글로 알려주시면 같이 비교해볼게요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
    4: {
        "title": "스마트허브로 연동한 가전, 하나 해킹당하면 어떻게 될까? — 대응법까지",
        "slug": "스마트허브_해킹_대응",
        "images": [
            {"file": "blog_smarthub_01_home.png", "alt": "스마트홈 거실", "prompt": "Korean apartment living room smart speaker hub lights robot vacuum, evening ambient", "shot": "hero"},
            {"file": "blog_smarthub_02_security.png", "alt": "보안 설정", "prompt": "smartphone smart home app device list and security toggle, close-up hands on sofa", "shot": "use"},
            {"file": "blog_smarthub_03_network.png", "alt": "공유기", "prompt": "wifi router and mesh node on desk with ethernet cables, home office setup", "shot": "detail"},
            {"file": "blog_smarthub_04_camera.png", "alt": "카메라 해킹", "prompt": "doorbell camera and smart lock on apartment entrance, subtle security concern mood", "shot": "lifestyle"},
            {"file": "blog_smarthub_05_guest_wifi.png", "alt": "게스트 Wi-Fi", "prompt": "laptop showing router guest network settings page, sticky note with password", "shot": "compare"},
            {"file": "blog_smarthub_06_update.png", "alt": "펌웨어 업데이트", "prompt": "IoT devices firmware update notification on phone kitchen counter morning light", "shot": "closing"},
        ],
        "tags": "#스마트허브 #스마트홈 #IoT #해킹 #보안 #가전덕후 #SuN #홈자동화 #개인정보 #Matter #ThinQ",
        "must_include": {"require_solution_steps": True},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
조명·에어컨·로봇청소기·도어락까지 <b>스마트허브 하나로 연동</b>해 두면 진짜 편해요. 저도 「나갈게」 한마디에 불 끄는 게 익숙해졌거든요 ㅋㅋ<br>
근데 뉴스에서 IoT 해킹 얘기 나올 때마다 — <b>「그중 한 대만 뚫리면 우리 집 전체?」</b> 불안해지더라고요.<br>
오늘은 <b>실제로 어떤 일이 생길 수 있는지</b>, 그리고 <b>집에서 할 수 있는 예방·대응</b>까지 SuN 기준으로 길게 정리해볼게요!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_01_home.png" alt="스마트홈" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🏠 스마트허브 연동 — 왜 편한데 위험할까?</p>
<p style="{body}">
스마트허브(SmartThings, ThinQ, Google Home, Apple Home, 샤오미 등)는 여러 기기를 <b>한 앱·한 음성</b>으로 묶어줍니다.<br>
문제는 — 기기들이 <b>같은 Wi-Fi·같은 계정·같은 내부망</b>을 공유한다는 점이에요.<br><br>
<b>한 대가 뚫리면 생길 수 있는 일</b><br>
• 연동된 <b>다른 기기 제어</b> 시도 — 문·조명·카메라<br>
• <b>내부망 확산</b> — 약한 공유기 비번이면 PC·NAS까지<br>
• <b>계정 탈취</b> — 앱 전체 장악<br>
• <b>생활 패턴·영상</b> 유출 — CCTV·도어락 로그<br><br>
영화처럼 「로봇청소기가 스파이」는 드물지만, <b>기본 비밀번호·구형 펌웨어</b>에서 실제 사례가 나옵니다. SuN도 예전에 이름 모를 기기가 앱에 떠 있어서 바로 삭제한 적 있어요.
</p>

<p style="{sub}">🚨 해킹 의심될 때 — 해결 Step 1~6</p>
<div style="{box}">
<b style="color:#E8837A;">Step 1. 해당 기기 즉시 오프라인</b><br>
전원 OFF 또는 Wi-Fi 해제. 허브 앱에서 <b>삭제·비활성화</b><br><br>
<b style="color:#E8837A;">Step 2. 계정 비밀번호 전부 변경</b><br>
스마art홈 앱·이메일·공유기 관리자 PW. 다른 사이트와 <b>같은 비번 금지</b><br><br>
<b style="color:#E8837A;">Step 3. 2단계 인증(2FA) 켜기</b><br>
Google·Apple·삼성·LG 계정 모두 — 5분 투자 대비 효과 큼<br><br>
<b style="color:#E8837A;">Step 4. 펌웨어·앱 업데이트</b><br>
패치가 보안 구멍을 메우는 경우 많음. 오래된 IP카메라·저가 IoT가 특히 취약<br><br>
<b style="color:#E8837A;">Step 5. 게스트·IoT 전용 Wi-Fi 분리</b><br>
PC·폰과 가전 네트워크 분리. 공유기가 지원하면 SSID 따로<br><br>
<b style="color:#E8837A;">Step 6. 이상 로그 기록·고객센터</b><br>
「모르는 제어」·「새벽 알림」 스크린샷 남기기
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_02_security.png" alt="보안 설정" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🛡️ SuN이 미리 해두는 예방 습관</p>
<p style="{body}">
✅ <b>출고 기본 비번 변경</b> — admin/1234 그대로 두지 않기<br>
✅ <b>UPnP·포트포워딩</b> — 안 쓰면 OFF<br>
✅ <b>브랜드·업데이트 정책</b> — 단종·펌웨어 중단 기기 주의<br>
✅ <b>Matter·Thread</b> — 표준 보안·호환 개선 중. 새로 살 땐 표시 확인<br>
✅ <b>정기 점검</b> — 「최근 로그인 기기」·이름 모르는 기기 삭제<br>
✅ <b>카메라·마이크</b> — 안 쓰는 기기는 전원·렌즈 가리기<br><br>
저가 해외 직구 IoT는 가격은 싸도 <b>보안·AS</b>가 약할 수 있어요. 현관·카메라는 SuN이 특히 신뢰 브랜드 추천합니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_03_network.png" alt="공유기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📹 특히 조심할 기기 — 카메라·도어락·허브</p>
<p style="{body}">
<b>IP카메라</b> — 기본 포트·비번 그대로인 경우 해킹 검색에 노출된 적 있음<br>
<b>스마art 도어락</b> — 원격 문 열림 기능 + 계정 보안 = 같이 봐야 함<br>
<b>스마트 허브 본체</b> — 뚫리면 연동 전체가 위험<br><br>
「편해서」 원격 개방·음성 구매·자동화를 많이 켜두면, 사고 때 피해 범위도 커집니다. <b>필요한 자동화만</b> 남기는 게 SuN식 미니멀 보안이에요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_04_camera.png" alt="카메라" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 장점과 한계 — 스마트홈 포기할 필요는 없어요</p>
<p style="{body}">
<b>장점</b> — 분리·2FA·업데이트만 해도 위험 크게 ↓. 편의는 그대로 유지<br>
<b>한계</b> — 100% 해킹 불가능은 아님. 제로데이·피싱은 별개<br>
<b>주의</b> — 「보안 무시하고 편의만」 vs 「무서워서 전부 OFF」 — 둘 다 극단. 중간이 답<br><br>
<b>SuN 팁</b> — 새 기기 살 때마다 <b>5분 보안 체크</b> 루틴: 비번·2FA·게스트 Wi-Fi·펌웨어
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_05_guest_wifi.png" alt="게스트 Wi-Fi" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 허브 브랜드 하나로 통일해야 안전한가요?</b><br>
A. 필수는 아니지만, Matter 지원 기기면 브랜드 섞어도 관리는 수월해지는 편.<br><br>
<b>Q. Wi-Fi 끄면 해킹 안 당하나요?</b><br>
A. 오프라인 기능만 쓰면 원격 해킹은 줄지만, 로컬·물리 접근·구형 BLE 취약점은 별개.<br><br>
<b>Q. 스마트홈 포기하고 전부 일반 가전?</b><br>
A. SuN은 NO. 습관만 잡으면 편의 대비 리스크 관리 가능해요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_smarthub_06_update.png" alt="업데이트" style="max-width:100%; border-radius:12px;" />
</p>


<p style="{sub}">📋 보안 점검표 — 10분 루틴</p>
<p style="{body}">
월 1회 SuN이 하는 체크예요.<br>
□ 공유기 펌웨어·관리자 PW<br>
□ 스마트홈 앱 「연결 기기」 목록<br>
□ 카메라·도어락 원격 열림 권한<br>
□ 게스트 Wi-Fi 비번<br>
□ 안 쓰는 IoT 전원·삭제<br><br>
한번 해두면 「혹시…」 불안이 줄어요. 스마트홈은 <b>설치가 끝이 아니라 점검</b>이 이어지는 시스템이에요.
</p>


<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
스마트허브 연동은 <b>「한 대 뚫리면 집 전체」</b>라는 생각만 하면, 분리·업데이트·2FA가 습관이 됩니다 🛡️<br>
오늘 앱 열어서 <b>연동 기기 목록</b> 한번 훑어보세요. 이름 모르는 기기 있으면 바로 삭제!<br><br>
집에 스마트허브 뭐 쓰세요? 댓글로 알려주시면 브랜드별 보안 팁도 이어서 써볼게요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
}
