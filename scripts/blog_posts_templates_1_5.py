"""POSTS_DB 템플릿 — 아이디어 1~5 (2026-07 큐)"""

POSTS_DB_1_5: dict[int, dict] = {
    1: {
        "title": "창문형에어컨 장단점 — 실제 설치 방법까지 SuN이 상세히",
        "slug": "창문형에어컨_장단점_설치",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_winac_01_hero.png",
                "alt": "창문형 에어컨",
                "prompt": "window air conditioner installed on Korean apartment sliding window, summer daylight candid iPhone photo",
                "shot": "hero",
            },
            {
                "file": "blog_winac_02_measure.png",
                "alt": "창문 실측",
                "prompt": "hands measuring window frame width with tape measure, notebook nearby, Korean home",
                "shot": "use",
            },
            {
                "file": "blog_winac_03_kit.png",
                "alt": "설치 키트",
                "prompt": "window AC installation kit foam panels screws and brackets laid on floor, close-up",
                "shot": "detail",
            },
            {
                "file": "blog_winac_04_install.png",
                "alt": "창문 고정",
                "prompt": "person carefully seating window AC unit into window opening from inside room, lived-in apartment",
                "shot": "lifestyle",
            },
            {
                "file": "blog_winac_05_compare.png",
                "alt": "벽걸이 비교",
                "prompt": "two photos idea: small room with window AC versus empty wall where wall AC would go, notebook sketch compare on table",
                "shot": "compare",
            },
            {
                "file": "blog_winac_06_closing.png",
                "alt": "시원한 방",
                "prompt": "person relaxing on bed under cool airflow from window AC evening lamp Korean room",
                "shot": "closing",
            },
        ],
        "tags": "#창문형에어컨 #에어컨설치 #셀프설치 #가전추천 #여름가전 #가전덕후 #SuN #원룸에어컨 #자취템 #냉방",
        "must_include": {
            "require_pros": True,
            "require_cons": True,
            "require_howto": True,
            "min_list_items": 5,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
원룸·고시원·벽걸이 설치가 어려운 집이면 검색창에 <b>창문형에어컨</b>이 바로 뜨죠. 저도 「공사 없이 시원해질까?」 하다가… 설치 영상만 열 번 돌려본 사람입니다 ㅋㅋ<br>
오늘은 <b style="color:#2B6DE5;">창문형에어컨 장단점</b>이랑, 광고에 잘 안 나오는 <b>실제 설치 방법</b>을 순서대로 길게 정리할게요. 「생각보다」 손맛 필요하고, 「생각보다」 시원해요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_winac_01_hero.png" alt="창문형 에어컨" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🪟 창문형에어컨이 뭐예요? — 벽걸이랑 뭐가 다르나</p>
<p style="{body}">
한 몸에 <b>실내기+실외기</b>가 들어 있고, 창문 틀에 끼워 밖으로는 열을 빼고 안으로는 찬바람을 보내는 방식이에요.<br>
벽걸이처럼 타공·실외기 앵커가 없어도 되고, 이동식처럼 호스가 방 한가운데를 차지하진 않아요.<br><br>
대신 <b>창문이 곧 설치 자리</b>예요. 창 형태(미닫이·여닫이)·가로 폭·난간이 안 맞으면 처음부터 막힙니다. 헐… 예쁜 제품 고르고 창 재보니 2cm 모자란 경험, 저도 있어요.<br>
이렇게 창 조건이 맞을 때만 사는 게 활용의 핵심입니다.
</p>

<p style="{sub}">⚖️ 장점 / 단점 — 광고 말고 현실 버전</p>
<p style="{body}">
<b>장점</b><br>
✅ <b>공사·타공 없이</b> 설치 가능 (집주인 허락 받기 쉬움)<br>
✅ 이동식보다 <b>호스·열기 누수</b>가 덜한 편<br>
✅ 원룸·고시원·단기 거주에서 <b>가성비 냉방</b><br>
✅ 이사 때 들고 가기 가능 (무게는 꽤 있음)<br><br>
<b>단점</b><br>
❌ <b>소음</b> — 실외기 팬이 창문 쪽에 붙어서 체감이 큼<br>
❌ <b>채광·환기</b> 일부 포기 (창 면적 차지)<br>
❌ 창 규격 안 맞으면 <b>틈새·진동·빗물</b> 이슈<br>
❌ 대형 평수·거실 전체 냉방은 벽걸이·스탠드가 유리<br>
❌ 여름철 전기세는 「작은 방 기준」으로 기대해야 함<br><br>
<b>SuN 체감</b> — 6~8평 자취방이면 「와.. 좋은데??」 수준이고, 거실+방은 욕심이에요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_winac_02_measure.png" alt="창문 실측" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📏 사기 전 체크 — 설치 실패하는 집의 공통점</p>
<div style="{box}">
<b style="color:#E8837A;">1) 창 가로·세로 실측</b> — 제품 지원 범위(예: 최소~최대 mm) 안에 드는지<br>
<b style="color:#E8837A;">2) 창 타입</b> — 가로 미닫이가 제일 흔함. 여닫이·시스템창은 키트 호환 확인<br>
<b style="color:#E8837A;">3) 난간·방충망</b> — 밖으로 돌출되는 모델은 난간 간섭 주의<br>
<b style="color:#E8837A;">4) 콘센트</b> — 전용 회로·멀티탭 과부하 금지. 가능하면 벽면 단독<br>
<b style="color:#E8837A;">5) 배수</b> — 자동증발형인지, 물통/호스 배수인지 설명서 먼저<br>
<b style="color:#E8837A;">6) 집주인·관리규약</b> — 외관 변경·소음 민원 가능성 미리 말하기
</div>

<p style="{sub}">🔧 실제 설치 방법 Step 1~8 (상세)</p>
<p style="{body}">
아래는 흔한 <b>미닫이 창 + 폼패널 키트</b> 기준이에요. 모델마다 부품 이름이 다르니 설명서를 옆에 두고 가세요.<br><br>
<b>Step 1. 자리 비우기</b><br>
커튼·방충망 분리, 창틀 먼지 청소. 바닥에 담요 깔아 스크래치 방지.<br><br>
<b>Step 2. 지지대·브래킷 조립</b><br>
창틀 하단에 지지대가 있으면 먼저 고정. 「대충 올려놓기」는 진동·추락 위험.<br><br>
<b>Step 3. 본체 들어 올리기</b><br>
무게 20kg 전후인 경우 많아요. <b>혼자 억지로 X</b>. 허리 말고 다리로, 창 밖으로 기울어지지 않게.<br><br>
<b>Step 4. 창짝과 본체 밀착</b><br>
슬라이딩 창짝을 본체 옆면에 밀어 틈을 줄입니다. 여기서 대충하면 나중에 바람·벌레 들어옴.<br><br>
<b>Step 5. 상부·측면 폼패널</b><br>
남는 창 공간을 키트 패널로 채움. 톱으로 자를 때 <b>너무 느슨/너무 빡빡</b> 둘 다 문제. 1~2mm 여유 후 폼·테이프로 마감하는 편이 안전.<br><br>
<b>Step 6. 잠금·흔들림 방지</b><br>
고정 나사·잠금 브래킷을 설명서대로. 손으로 흔들어 봐서 「덜그럭」하면 재조정.<br><br>
<b>Step 7. 전원·배수 확인</b><br>
플러그 연결 전 기울기(배수 방향) 확인. 시험 운전 10~15분, 물 새는지·이상한 소음인지 체크.<br><br>
<b>Step 8. 빗물·방충 마감</b><br>
바깥쪽 틈에 빗물 유입되면 실내 곰팡이·누전 위험. 방수 테이프·코킹은 제품 허용 범위 안에서만.<br><br>
처음에는 2시간 잡았는데… 폼 자르다 보면 반나절 갑니다. 엥, 시간이 어디로 갔.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_winac_03_kit.png" alt="설치 키트" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🛠️ 설치할 때 자주 하는 실수</p>
<p style="{body}">
• <b>창 실측 안 하고 구매</b> — 반품비·시간 날림<br>
• <b>폼만 끼우고 고정 생략</b> — 태풍·강풍에 위험<br>
• <b>멀티탭에 고출력 동시</b> — 차단기 내려감<br>
• <b>배수 방향 반대</b> — 실내 누수<br>
• <b>방충망을 억지로 재장착</b> — 틈새만 키움. 전용 방충 키트 검토<br><br>
<b>팁</b> — 첫 설치는 낮에, 비 안 오는 날. 유튜브 보면서 한 손으론 폰, 한 손으론 드라이버… 대박으로 힘듭니다. 삼각대나 태블릿 거치 추천.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_winac_04_install.png" alt="설치 중" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 전기세 얼마나 나와요?</b><br>
A. 소비전력·설정온도·단열에 갈립니다. 작은 방에서 취침 타이머 쓰면 체감이 괜찮았고, 하루 종일 18℃는… 카드값 울음 주의 ㅎㅎ<br><br>
<b>Q. 소음 때문에 못 자요?</b><br>
A. 모델 편차가 커요. 구매 전 <b>소음 dB·실사용 후기</b>를 보고, 침대가 창과 멀수록 유리합니다.<br><br>
<b>Q. 겨울엔 빼야 하나요?</b><br>
A. 빼면 채광·단열에 이득. 다만 재설치가 귀찮아서 폼 상태로 두는 분도 많아요. 결로·외풍이면 빼는 쪽 추천.<br><br>
<b>Q. 벽걸이랑 고민되면?</b><br>
A. 장기 거주+집주인 OK면 벽걸이, 단기·타공 불가면 창문형이 현실적이에요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_winac_05_compare.png" alt="비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
창문형에어컨은 「만능」이 아니라 <b>조건이 맞는 집을 위한 현실</b>이에요.<br>
장단점을 보고, 창 실측부터 한 다음에 사세요. 설치는 설명서+두 명이면 난이도가 확 내려갑니다.<br>
올여름 원룸 생존 템으로 고민 중이면, 창 사진이랑 가로 mm 댓글로 남겨주세요~ 같이 호환 여부 봐드릴게요 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
    2: {
        "title": "아이폰 20주년, 어떤 방식으로 나올까? — 19 미출시·가격·디자인 루머 정리",
        "slug": "아이폰20주년_루머_기대",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_ip20_01_hero.png",
                "alt": "아이폰 언박싱",
                "prompt": "person holding latest iPhone box on wooden desk Korean cafe light, candid iPhone photo of hands",
                "shot": "hero",
            },
            {
                "file": "blog_ip20_02_timeline.png",
                "alt": "연도 메모",
                "prompt": "notebook with handwritten iPhone anniversary timeline and question marks, pen coffee, desk",
                "shot": "use",
            },
            {
                "file": "blog_ip20_03_design.png",
                "alt": "디자인 스케치",
                "prompt": "close-up phone silhouette sketches on paper next to current smartphone, soft lamp",
                "shot": "detail",
            },
            {
                "file": "blog_ip20_04_price.png",
                "alt": "가격 고민",
                "prompt": "person looking at phone price tags on shopping notes calculator card, worried smile",
                "shot": "lifestyle",
            },
            {
                "file": "blog_ip20_05_compare.png",
                "alt": "모델 비교",
                "prompt": "two smartphones side by side on table comparing size and camera bumps, overhead candid shot",
                "shot": "compare",
            },
            {
                "file": "blog_ip20_06_closing.png",
                "alt": "밤 대기",
                "prompt": "person waiting for keynote stream on laptop with phone nearby evening Korean apartment",
                "shot": "closing",
            },
        ],
        "tags": "#아이폰20주년 #아이폰19 #애플루머 #아이폰가격 #스마트폰 #가전덕후 #SuN #IT소식 #애플이벤트 #기대작",
        "must_include": {
            "must_keywords": ["왜"],
            "require_pros": True,
            "require_cons": True,
            "min_list_items": 3,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
슬슬 검색량이 올라오더라고요. <b>아이폰 20주년</b>… 어떤 방식으로 나올까? 기대할 만할까?<br>
그리고 제일 많이 받는 질문: <b style="color:#2B6DE5;">아이폰19는 왜 출시를 안 하는 걸까?</b><br>
오늘은 확정 정보가 아닌 <b>루머·업계 관례·합리적 추측</b>을 구분해서, 가격·디자인·달라지는 점만 깔끔히 정리해볼게요.<br>
진짜와 카더라를 섞지 않는 게 목표입니다. (2026-07-29 기준 루머 보드)
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_01_hero.png" alt="아이폰" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📅 20주년이 왜 화제냐면</p>
<p style="{body}">
2007년 아이폰 발표를 기점으로 보면, <b>2027년</b>이 20주년 내러티브가 붙기 쉬운 타이밍이에요.<br>
2017년엔 아이폰9를 건너뛰고 <b>아이폰 X</b>로 10주년을 찍었죠. 비슷한 패턴 이야기가 지금 다시 나옵니다.<br>
저도 처음엔 또 루머겠지 했는데, 공급망·애널리스트 이야기가 겹치면… 흠, 그냥 넘기기 아깝더라고요.
</p>

<p style="{sub}">❓ 아이폰19는 왜 출시 안 할까? (혹은 안 보일까)</p>
<p style="{body}">
결론부터: <b>19를 영원히 안 만든다가 공식 확정은 아닙니다.</b> 다만 사람들이 이렇게 느끼는 이유가 있어요.<br><br>
1️⃣ <b>넘버링 스킵 루머</b> — 2027년 라인업을 아이폰20 / 20 Pro로 맞춘다는 이야기 (Omdia·블룸버그 계열 보도 반복)<br>
2️⃣ <b>10주년 데자뷔</b> — 아이폰8 + 아이폰X처럼, 한쪽에 기념작 이름을 몰아주는 전략<br>
3️⃣ <b>라인업 재편</b> — Air / Fold / e 모델이 끼면 19 숫자가 소비자 눈에 안 띄는 경우<br>
4️⃣ <b>콘텐츠·썸네일 과장</b> — 19 취소 확정 식 제목은 클릭용인 경우 많음 ㅋㅋ<br><br>
<b style="color:#2B6DE5;">왜 헷갈리냐면</b> — 모델명·출시 연도·기념 마케팅이 서로 다른 축이라서예요.<br>
출시 안 한다보다 이름이 19로 안 팔릴 수 있다가 더 안전한 표현입니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_02_timeline.png" alt="타임라인" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✨ 20주년 모델, 어떤 방식으로 나올까? (시나리오)</p>
<div style="{box}">
<b style="color:#E8837A;">A. 2027 가을 기념 라인업</b><br>
아이폰20 / 20 Pro 급으로 이름을 맞추고, 디자인·칩을 크게 바꾸는 시나리오. 지금 루머의 주류.<br><br>
<b style="color:#E8837A;">B. 올글래스·쿼드커브 디자인</b><br>
네 면이 휘는 글래스, 컷아웃 최소화(언더디스플레이 Face ID·카메라 테스트 중이라는 이야기).<br><br>
<b style="color:#E8837A;">C. 햅틱 솔리드 버튼</b><br>
물리 버튼 대신 정전식·햅틱 존. 대박이면 케이스 생태계도 같이 흔들림.<br><br>
<b style="color:#E8837A;">D. A21·2nm급 칩 + 폴더블 병행</b><br>
기념작과 별도로 폴더블 2세대 루머도 같이 도는 중. 20주년=폴더블만은 과장으로 보는 편이 마음 편해요.
</div>

<p style="{sub}">💰 가격 루머 — 어디까지 믿어요?</p>
<p style="{body}">
기념 해에는 <b>평균 판매가 상승</b> 얘기가 거의 따라붙습니다. 신소재·신공정·환율 때문이죠.<br>
제가 보는 팁:<br>
• 100만 원대 초반 확정 같은 단정은 거의 광고성<br>
• 국내 출고가는 <b>환율·프로모션·이통사</b>에 크게 흔들림<br>
• 기변 타이밍이면 현재 기기 중고가·배터리 상태를 먼저 계산<br><br>
기대할 만한 포인트는 기념이니까 싸진다가 아니라, <b>구성(용량·구성품·할인 패키지)</b>이 어떻게 짜이느냐예요.<br>
솔직히… 초기가면 카드값 울음 각오가 필요합니다 ㅎㅎ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_03_design.png" alt="디자인" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🎨 디자인·기능에서 달라진다는 이야기 (루머 보드)</p>
<p style="{body}">
2026년 중반 기준으로 자주 나오는 키워드만 모아보면:<br>
• <b>올글래스 유니바디 / 쿼드커브</b> — 한 장의 유리 느낌<br>
• <b>언더디스플레이 Face ID·전면 카메라</b> — 아직 제때 되나?가 제일 큰 물음표<br>
• <b>솔리드스테이트·햅틱 버튼</b> — 물리 키 제거 실험<br>
• <b>A21(2nm 계열) 루머</b> — 칩 세대는 보도마다 표현이 달라요<br>
• <b>배터리·충전</b> — 얇아지면 배터리 불안 루머가 반대로 커짐<br><br>
<b>장점처럼 느껴지는 것</b> — 기념작 특유의 이번에 바꿀까? 동기, 디자인 체감<br>
<b>단점·리스크</b> — 초기가·초기 버그·케이스/필름 공백·기능 일부 연기 가능성<br><br>
저는 디자인 사진 유출만 보고 바로 예판 누르는 타입… 예전에 손가락이 먼저 나갔어요. 반성 중 ㅎㅎ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_04_price.png" alt="가격" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🎯 그래서, 기대할 만할까?</p>
<p style="{body}">
<b>기대 OK인 사람</b> — 2~3년 주기 기변, 디자인 변화에 돈 낼 준비, 키노트 보는 재미가 큰 분<br>
<b>관망 추천</b> — 지금 폰이 충분, 배터리 80%↑, 숫자 기념만으로 바꾸기 아쉬운 분<br><br>
SuN 기준 한 줄: <b>20주년은 마케팅 힘이 세지만, 구매 이유는 내 사용 패턴</b>이에요.<br>
아이폰19가 안 나온다고 해서 갑자기 폰이 급하진 않아요. 대박 루머일수록 공식 키노트·사전예약 페이지를 기다리세요.<br>
지금(2026) 기변이 필요하면 현행 라인부터 보고, 2027까지 버틸지만 따로 계산하면 덜 헷갈려요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_05_compare.png" alt="비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 지금 사도 돼요?</b><br>
A. 6~12개월 안에 기변 확정이면 보류 고민, 아니면 현재 필요(배터리·카메라)로 결정.<br><br>
<b>Q. 루머 출처는요?</b><br>
A. 공급망·애널리스트·해외 IT 매체 보도가 섞여 있어요. 이 글은 <b>확정 스펙표가 아닙니다</b>.<br><br>
<b>Q. 안드로이드에서 넘어갈 타이밍?</b><br>
A. 생태계(맥·워치·에어팟) 묶임이 크면 기념작 할인과 상관없이 전환 비용을 먼저 보세요.<br><br>
<b>Q. 아이폰20이 진짜 2027이에요?</b><br>
A. 가을 2027 쪽이 주류 루머예요. 기능 일부는 미뤄질 수 있다고 보는 게 현실적입니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_ip20_06_closing.png" alt="키노트 대기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
아이폰 20주년은 <b>기대할 만한 이야기</b>는 충분해요. 다만 아이폰19 미출시는 음모보다 <b>네이밍·라인업 재편 가능성</b>으로 보는 게 속이 편합니다.<br>
가격·디자인은 공식 발표 전까지 50%만 믿기. 나머지 50%는 내 배터리 퍼센트 보고 결정!<br>
여러분은 기념작이면 무조건 사시나요, 아니면 프로만 기다리시나요? 댓글로 진영 갈라요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
    3: {
        "title": "청소용 알콜 어디까지 소독될까? — 활용법과 주의사항",
        "slug": "청소용알콜_소독_활용법",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_alc2_01_hero.png",
                "alt": "청소용 알콜",
                "prompt": "isopropyl alcohol spray bottle on kitchen counter Korean apartment, natural window light candid photo",
                "shot": "hero",
            },
            {
                "file": "blog_alc2_02_label.png",
                "alt": "농도 라벨",
                "prompt": "close-up reading alcohol percentage label on bottle, fingers holding bottle",
                "shot": "detail",
            },
            {
                "file": "blog_alc2_03_gadgets.png",
                "alt": "가전 닦기",
                "prompt": "wiping TV remote and smartphone with alcohol on microfiber cloth at home desk",
                "shot": "use",
            },
            {
                "file": "blog_alc2_04_kitchen.png",
                "alt": "주방 소독",
                "prompt": "person spraying and wiping kitchen doorknob and switch, lived-in Korean kitchen",
                "shot": "lifestyle",
            },
            {
                "file": "blog_alc2_05_compare.png",
                "alt": "되면 안 되는 것",
                "prompt": "notebook list of do and dont surfaces next to alcohol bottle and screen cleaner, table top",
                "shot": "compare",
            },
            {
                "file": "blog_alc2_06_vent.png",
                "alt": "환기",
                "prompt": "open window after cleaning alcohol smell, fresh air curtain moving, calm evening",
                "shot": "closing",
            },
        ],
        "tags": "#청소용알콜 #소독 #살균 #생활팁 #가전청소 #가전덕후 #SuN #위생 #홈케어 #활용법",
        "must_include": {
            "require_howto": True,
            "require_pros": True,
            "require_cons": True,
            "min_list_items": 4,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
집에 청소용 알콜 하나쯤은 있죠? 근데 <b>어디까지 소독이 되는지</b>, <b>어떻게 활용하면 좋은지</b> 물어보면 다들 대답이 달라요.<br>
저도 리모컨에 직접 뿌렸다가 버튼 사이가 하얗게… 헐. 오늘은 농도·되는 것/안 되는 것·활용 순서를 현실적으로 정리합니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_01_hero.png" alt="알콜" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧪 청소용 알콜, 정체가 뭐예요?</p>
<p style="{body}">
마트·다이소에서 흔히 보는 건 <b>에탄올</b> 또는 <b>이소프로필알코올(IPA)</b> 계열이에요.<br>
세균 세포막·일부 바이러스 외피 단백질을 변성시켜 「살균·소독」 효과를 냅니다.<br><br>
핵심은 <b>농도</b>입니다.<br>
• <b>70~85%</b> — 손·생활 표면 소독에 가장 무난<br>
• <b>90~99%</b> — 전자기기 잔여물·빠른 휘발용. 손 소독엔 오히려 비추천인 경우 많음<br><br>
「숫자 큰 게 무조건 세다」가 아니에요. 라벨에 % 먼저 보세요. 생각보다 중요한 습관입니다 ㅎㅎ
</p>

<p style="{sub}">✅ 어디까지 소독될까? — 되는 것 / 애매 / 금지</p>
<div style="{box}">
<b style="color:#E8837A;">잘 되는 편</b><br>
• 문손잡이·스위치·테이블 표면<br>
• 스마트폰·리모컨·마우스·키보드 (전원 끄고, 천에 묻혀)<br>
• 가전 <b>외부 플라스틱·금속</b> (눈에 안 띄는 곳 테스트 후)<br><br>
<b style="color:#E8837A;">알콜만으로 애매</b><br>
• 노로·로타 등 일부 바이러스 — 세제 세척+전용 살균 병행<br>
• 곰팡이·포자 — 알콜보다 전용 제품<br>
• 눈에 보이는 오염 — <b>먼저 닦고</b> 소독<br><br>
<b style="color:#E8837A;">하면 안 되는 것</b><br>
• TV·모니터·노트북 <b>디스플레이 코팅</b><br>
• 가죽·실크·일부 도장 가구<br>
• 열린 상처·눈·점막
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_02_label.png" alt="라벨" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📋 어떻게 활용하면 좋지? Step 1~6</p>
<p style="{body}">
<b>1. 먼지·기름때 먼저 제거</b> — 소독은 「깨끗한 표면」에서 효과가 좋아요<br>
<b>2. 전원 OFF</b> — 전자기기는 필수<br>
<b>3. 분무는 천에</b> — 기기에 직접 뿌리면 틈으로 스며듦<br>
<b>4. 한 방향으로 닦기</b> — 같은 자리 빙빙 문지르면 오염 확산<br>
<b>5. 충분히 말리기</b> — 30초~1분, 냄새 남으면 환기<br>
<b>6. 주 1~2회 루틴</b> — 매일 과다 사용은 코팅·플라스틱에 손해<br><br>
가전덕후 루틴: 에어컨·TV 리모컨, 로봇청소기 버튼, 공청기 터치부 — <b>주말 10분</b>이면 충분해요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_03_gadgets.png" alt="가전 닦기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 장점 / 단점</p>
<p style="{body}">
<b>장점</b> — 빨리 마르고, 생활 표면 위생에 편함, 가전 외관 관리에 실용적<br>
<b>단점</b> — 만능 살균제 아님, 화재·흡입 주의, 일부 소재 손상, 과다 사용 시 피부 자극<br><br>
<b>주의 팁</b><br>
• 불씨·인덕션 잔열 근처에서 분무 X<br>
• 아이·반려동물 손 닿지 않게 보관<br>
• 뚜껑 꼭 — 휘발되면 농도가 빨리 떨어져요… 대박으로 아쉬움
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_04_kitchen.png" alt="주방" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🏠 상황별 활용 추천</p>
<p style="{body}">
• <b>감기 유행</b> — 손잡이·리모컨·폰 집중<br>
• <b>배달 후</b> — 문고리·카드단말기 만진 손 → 손 씻고, 표면은 알콜<br>
• <b>키보드 점액</b> — 키캡 사이는 면봉+소량<br>
• <b>거울·유리</b> — 가능하지만 얼룩 남으면 물기 제거<br><br>
주방 도마·식기는 알콜보다 <b>세제·열탕·전용 살균</b>이 원칙에 가깝습니다. 「알콜 뿌렸으니 끝」은 위험해요.<br><br>
자취방 기준으로 SuN이 실제로 쓰는 빈도도 적어둘게요.<br>
• 평일: 폰·리모컨만 빠르게<br>
• 주말: 스위치·문손잡이·책상<br>
• 손님이 온 다음날: 거실 테이블·화장실 손잡이 추가<br><br>
알콜 냄새가 싫으면 창을 조금 열어두고, 작업은 10분 안에 끝내는 편이 머리도 덜 아픕니다. ㅎㅎ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_05_compare.png" alt="주의" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 손 소독제로 가전 닦아도 돼요?</b><br>
A. 겔 성분이 끈적일 수 있어요. 표면용은 청소용 알콜+천이 낫습니다.<br><br>
<b>Q. 99%가 더 좋은 거 아닌가요?</b><br>
A. 전자기기 잔여 수분 제거엔 쓰이지만, 생활 소독 「효과」만 보면 70%대가 흔히 권장됩니다.<br><br>
<b>Q. 냄새 머리 아파요.</b><br>
A. 환기 필수. 창 열고 짧게, 밀폐 화장실에서 대량 사용은 비추.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_alc2_06_vent.png" alt="환기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
청소용 알콜은 <b>만능 소독제</b>가 아니라 <b>생활 위생 도구</b>예요.<br>
어디까지 되는지 알고, 천에 묻혀 쓰고, 환기하면 「와.. 좋은데??」 수준으로 집이 산뜻해집니다.<br>
농도 라벨·소재 테스트·환기 이 세 가지만 지켜도 실패 확률이 확 줄어요.<br>
가전 버튼을 매일 만지는 집이라면, 주 1회 루틴으로 넣어보세요. 생각보다 손이 덜 가요.<br>
리모컨 코팅 사고 방지 팁 더 있으신 분 댓글 부탁해요~ 👋
<br><br>마지막으로 한 줄만 더 — 오늘 정리한 내용이 도움이 됐다면 저장해 두시고, 비슷한 고민 있으시면 댓글로 상황만 적어주세요. 같이 체크리스트 맞춰볼게요!</p>

<p style="{tags}">{tagline}</p>
""",
    },
    4: {
        "title": "헐..컴퓨터에 바퀴벌레가 산다고?? — 원인·증상·대처법",
        "slug": "컴퓨터_바퀴벌레_대처",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_roachpc_01_hero.png",
                "alt": "PC 본체",
                "prompt": "open PC desktop side panel dusty cables warm glow Korean room floor, candid photo no insects visible",
                "shot": "hero",
            },
            {
                "file": "blog_roachpc_02_dust.png",
                "alt": "먼지와 케이블",
                "prompt": "close-up dusty PC cable clutter behind desk, flashlight beam, realistic mess",
                "shot": "detail",
            },
            {
                "file": "blog_roachpc_03_clean.png",
                "alt": "청소",
                "prompt": "person using compressed air and brush cleaning PC interior on balcony, mask on",
                "shot": "use",
            },
            {
                "file": "blog_roachpc_04_trap.png",
                "alt": "방제",
                "prompt": "cockroach gel bait stations placed along wall near desk baseboard, careful home scene no bugs shown",
                "shot": "lifestyle",
            },
            {
                "file": "blog_roachpc_05_compare.png",
                "alt": "책상 정리",
                "prompt": "before after idea: messy snack crumbs under desk versus cleaned tidy cable managed desk",
                "shot": "compare",
            },
            {
                "file": "blog_roachpc_06_closing.png",
                "alt": "깔끔한 책상",
                "prompt": "clean PC desk setup evening lamp Korean apartment feeling relieved",
                "shot": "closing",
            },
        ],
        "tags": "#컴퓨터 #바퀴벌레 #PC청소 #데스크테리어 #벌레퇴치 #가전덕후 #SuN #자취팁 #본체청소 #위생",
        "must_include": {
            "require_solution_steps": True,
            "require_pros": True,
            "require_cons": True,
            "min_list_items": 4,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
검색하다가 소름 돋는 글 보셨죠. <b>헐..컴퓨터에 바퀴벌레가 산다고??</b><br>
도시전설 같으면서… 생각보다 <b>따뜻하고 어두운 PC 본체·노트북 하단</b>은 벌레에게 매력적이에요. 오늘은 왜 사는지, 어떤 증상이 있는지, 집에서 할 수 있는 대처를 솔직히 정리합니다. (벌레 사진 없이 갑니다. 저도 못 봄 ㅋㅋ)
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_01_hero.png" alt="PC" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🐛 왜 컴퓨터에 살까?</p>
<p style="{body}">
바퀴벌레가 PC를 좋아하는 「이유」는 단순합니다.<br>
• <b>열</b> — 본체·어댑터 주변이 겨울에도 따뜻<br>
• <b>어둠·좁은 틈</b> — 케이블 덩어리, 먼지 층<br>
• <b>먹이</b> — 책상 부스러기, 음료 잔여, 손때<br>
• <b>물기</b> — 가습기·컵 근처 책상<br><br>
노트북도 예외 아니에요. 통풍구·힌지 틈으로 들어간 사례 후기가 심심찮게 있습니다. 대박…
</p>

<p style="{sub}">🚨 이런 증상이면 의심</p>
<div style="{box}">
• 전원은 되는데 <b>이상 팬 소음·과열</b>이 심해짐<br>
• 키보드·포트 주변에 <b>껍질·배설 자국</b> (혐오주의)<br>
• 밤마다 책상 아래에서 움직임<br>
• 본체 먼지 청소 때 「뭔가 지나간 자리」<br>
• 같은 방 싱크대·배수구도 동시에 의심될 때
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_02_dust.png" alt="먼지" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🔧 대처 Step 1~7 — 안전하게</p>
<p style="{body}">
<b>Step 1. 전원 완전 차단</b> — 콘센트까지 뽑기. 노트북은 종료 후 기다리기<br>
<b>Step 2. 환기·마스크</b> — 먼지+알레르기 대비<br>
<b>Step 3. 측면 패널 오픈 (데스크탑)</b> — 손전등으로 케이블·코너 확인. 무리하게 만지지 않기<br>
<b>Step 4. 압축공기·브러시로 먼지 제거</b> — 벌레 유인 환경(먼지)부터 줄이기<br>
<b>Step 5. 방제</b> — PC <b>안에 스프레이 직접 분사 금지</b> (합선·잔여물). 겔 미끼·트랩은 본체 <b>바깥 동선</b>(벽면·책상 다리)<br>
<b>Step 6. 책상 먹이 제거</b> — 야식 금지 존, 컵받침대, 케이블 정리<br>
<b>Step 7. 심한 침입·합선 의심</b> — AS·전문 청소·방역 업체. 자존심 버리세요. 맞아요 제가 그랬어요 ㅎㅎ<br><br>
노트북은 사용자가 분해하다가 보증 날 수 있으니, <b>통풍구 주변만 조심히</b> 청소하고 내부는 전문가 쪽이 안전합니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_03_clean.png" alt="청소" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 장점 있는 대응 vs 단점 있는 실수</p>
<p style="{body}">
<b>장점 있는 대응</b> — 전원 차단 후 청소, 외부 미끼, 먹이·물기 제거, 정기 먼지 관리<br>
<b>단점·위험 실수</b><br>
❌ 켜둔 채 살충 스프레이<br>
❌ 메인보드에 물티슈 범벅<br>
❌ 「한 마리 잡았으니 끝」 — 알·둥지 가능성<br>
❌ 밀폐된 방에 연막만 빵 — PC 흡기 필터에 잔여<br><br>
<b>팁</b> — 방역 전과 후에 PC 전원을 빼고, 환기 후 먼지 필터를 한 번 더 봐주세요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_04_trap.png" alt="방제" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🛡️ 예방 — 다시 안 오게</p>
<p style="{body}">
• 책상에서 <b>과자·라면</b> 끊기 (이게 제일 큼)<br>
• 본체는 벽에서 조금 띄워 통풍·점검 공간<br>
• 3~6개월마다 먼지 청소<br>
• 싱크대·배수구 트랩 동시 관리 (방은 연결되어 있음)<br>
• 밤사이 키보드 커버는 취향, 단 과신 금지<br><br>
추가로, 여름철엔 가습기·에어컨 배수 주변도 같이 보세요. 물기+따뜻함이면 PC만의 문제가 아니에요.<br>
원룸이면 싱크—책상 거리가 가까워서 동선이 이어지기 쉽습니다. 「컴만 깨끗」보다 <b>방 전체 위생</b>이 정답에 가깝습니다.<br><br>
저는 야식 접시를 책상에 둔 채로 잠든 적 있는데… 다음 날 반성 문구를 메모장에 적어뒀어요. ㅋㅎ 습관이 방제보다 쌉니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_05_compare.png" alt="정리" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 데이터는 안전한가요?</b><br>
A. 벌레 자체보다 <b>합선·단선</b>이 위험. 백업은 원래 습관으로!<br><br>
<b>Q. 맥·미니PC도요?</b><br>
A. 열이 있는 전자기기는 유인 가능. 크기만 다를 뿐.<br><br>
<b>Q. 한 마리 보면 무조건 본체 안?</b><br>
A. 아니요. 벽·싱크 둥지일 수도. 동선 추적+미끼가 우선인 경우 많아요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_roachpc_06_closing.png" alt="깔끔한 책상" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
컴퓨터 바퀴벌레는 농담 소재 같지만, <b>열+먼지+부스러기</b>면 충분히 현실이에요.<br>
스프레이로 PC를 목욕시키지 말고, 전원 뽑고 청소·바깥 방제·야식 금지부터!<br>
한 마리 보였다고 본체를 분해 영상부터 키지 마세요. 먼저 동선·미끼·책상 청결이 이득입니다.<br>
과열·이상 소음이 겹치면 백업 후 AS를 고민하는 게 데이터 지키는 길이에요.<br>
비슷 경험(혐오 최소 묘사로) 있으시면 댓글로… 같이 소름 공유해요 👋
<br><br>마지막으로 한 줄만 더 — 오늘 정리한 내용이 도움이 됐다면 저장해 두시고, 비슷한 고민 있으시면 댓글로 상황만 적어주세요. 같이 체크리스트 맞춰볼게요!</p>

<p style="{tags}">{tagline}</p>
""",
    },
    5: {
        "title": "정수기 필터 교체 안 하면 생기는 일 — 주기·증상·관리 팁",
        "slug": "정수기_필터교체_안하면",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_filter_01_hero.png",
                "alt": "정수기",
                "prompt": "Korean apartment kitchen water purifier dispenser close-up candid iPhone photo daylight",
                "shot": "hero",
            },
            {
                "file": "blog_filter_02_old.png",
                "alt": "오래된 필터",
                "prompt": "hands holding used water filter cartridge with discoloration over sink, realistic home",
                "shot": "detail",
            },
            {
                "file": "blog_filter_03_taste.png",
                "alt": "물맛 비교",
                "prompt": "person tasting water from glass near purifier looking doubtful, kitchen counter",
                "shot": "use",
            },
            {
                "file": "blog_filter_04_replace.png",
                "alt": "필터 교체",
                "prompt": "replacing water purifier filter step by step on kitchen floor towel, instructions paper",
                "shot": "lifestyle",
            },
            {
                "file": "blog_filter_05_compare.png",
                "alt": "교체 주기표",
                "prompt": "notebook calendar with filter replacement schedule stickers next to purifier, overhead shot",
                "shot": "compare",
            },
            {
                "file": "blog_filter_06_closing.png",
                "alt": "깨끗한 물",
                "prompt": "clear water pouring into glass from purifier evening cozy Korean kitchen",
                "shot": "closing",
            },
        ],
        "tags": "#정수기 #필터교체 #물맛 #주방가전 #위생 #가전덕후 #SuN #렌탈관리 #건강습관 #생활팁",
        "must_include": {
            "must_keywords": ["왜"],
            "require_pros": True,
            "require_cons": True,
            "require_howto": True,
            "min_list_items": 4,
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
정수기는 일단 설치하면 「물 나오는 가전」으로 잊히기 쉬워요. 그런데 <b>필터 교체를 안 하면</b> 생기는 일이… 생각보다 현실적입니다.<br>
물맛만 변하는 게 아니에요. 오늘은 <b style="color:#2B6DE5;">왜 교체가 필요한지</b>, 미루면 뭐가 생기는지, 주기·자가관리 팁까지 정리할게요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_01_hero.png" alt="정수기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💧 필터가 하는 일 — 한 줄로</p>
<p style="{body}">
필터는 물을 「마법」으로 만드는 게 아니라, <b>단계별로 입자·냄새·일부 물질을 걸러내는 소모품</b>이에요.<br>
수명 지나도 물은 나와요. 그래서 더 위험합니다. 「나오니까 괜찮겠지」가 함정.
</p>

<p style="{sub}">😱 교체 안 하면 생기는 일</p>
<div style="{box}">
<b style="color:#E8837A;">1) 물맛·냄새 이상</b> — 텁텁, 비린 느낌, 냉장고 냄새 비슷한 잔향<br>
<b style="color:#E8837A;">2) 유량 감소</b> — 출수량이 줄거나 기포·끊김<br>
<b style="color:#E8837A;">3) 세균 재오염 리스크</b> — 필터·유로에 바이오필름이 생길 수 있음 (관리 소홀 시)<br>
<b style="color:#E8837A;">4) 내부 부품 부담</b> — 막힌 필터는 펌프·밸브에 부하<br>
<b style="color:#E8837A;">5) 「정수되는 줄」 착각</b> — 가장 큰 문제. 습관적으로 아이 물컵에 그대로…
</div>

<p style="{body}">
저도 렌탈 방문월을 까먹고 두 달 미뤘다가, 커피 맛이 「왜 이렇게 별로지?」 싶었어요. 필터 바꾸고 나니… 와, 원두 탓 아니었음 ㅋㅋ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_02_old.png" alt="오래된 필터" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📅 주기는 얼마나? — 왜 모델마다 다르나</p>
<p style="{body}">
보통 단계별 필터가 <b>3~12개월</b> 단위로 갈립니다. 사용량·수질·직수/저장 방식에 따라 달라요.<br>
• 렌탈 — 방문 관리 스케줄을 <b>캘린더 알림</b>으로<br>
• 구매형 — 설명서의 교체 주기표 + 사용량 많은 집은 앞당기기<br>
• 자가교체형 — 정품/호환 규격, 체결 방향, 누수 테스트 필수<br><br>
<b>왜 미루면 안 되나</b> — 필터는 「조금 지나도 80% 성능」이 보장되는 소모품이 아니에요. 막히고 오염되는 쪽에 가깝습니다.
</p>

<p style="{sub}">🔧 집에서 할 수 있는 관리·활용법</p>
<p style="{body}">
1️⃣ 출수구 주 1회 부드러운 천으로 닦기<br>
2️⃣ 장기간 미사용 후엔 <b>잠깐 흘려보내기</b><br>
3️⃣ 얼음·커피 머신에 연결 시 호스·연결부 누수 점검<br>
4️⃣ 교체 직후 설명서대로 플러싱(세척 출수)<br>
5️⃣ 방문 전 주변 정리 — 관리 아저씨가 필터 자리 바로 열게<br><br>
직수형은 물통 청소가 적고, 저장형은 <b>탱크 위생</b>이 추가로 중요해요. 본인 타입을 먼저 확인하세요.<br><br>
활용 팁을 하나 더: 커피·분유·약 먹을 물을 정수기에만 의존한다면, 필터월 알림을 <b>가족 공유 캘린더</b>에 넣는 걸 추천해요.<br>
혼자 살면 메모장에 「정수기 필터 — 매 N개월」만 있어도 실패율이 줄어요.<br>
교체 후 첫 1~2주 물맛을 기억해 두면, 나중에 「이상하다」 싶을 때 비교 기준이 됩니다. 이렇게 하면 감각에만 의존하지 않아도 돼요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_03_taste.png" alt="물맛" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 제때 교체의 장점 / 미루는 단점</p>
<p style="{body}">
<b>장점</b> — 물맛 안정, 위생 불안 감소, 기기 수명, 「믿고 마시는」 습관<br>
<b>단점(미루면)</b> — 맛·냄새, 유량, 위생 리스크, 결국 수리·청소 비용<br><br>
돈 아끼려다 필터 두 개분+청소비… 카드값보다 자존감이 깎여요. 엉엉
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_04_replace.png" alt="교체" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 물이 나오는데도 교체해야 해요?</b><br>
A. 네. 「출수」와 「여과 성능」은 별개예요. 나와도 맛이 이상하면 주기를 의심하세요.<br><br>
<b>Q. 호환 필터 써도 되나요?</b><br>
A. 규격·인증·누수 책임 확인. 싸다고 무조건 OK는 아님. 누수 한 번이면 이득이 날아가요.<br><br>
<b>Q. 끓여 마시면 괜찮죠?</b><br>
A. 끓여도 냄새·일부 문제는 남을 수 있어요. 필터 관리를 대체하진 못합니다.<br><br>
<b>Q. 얼마나 미루면 티가 나나요?</b><br>
A. 집마다 다르지만, 커피·차 맛이 먼저 변하는 경우가 많아요. 그때가 경고등입니다 ㅎㅎ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_05_compare.png" alt="주기표" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
정수기 필터 교체 안 하면 생기는 일은 「갑자기 폭발」보다 <b>천천히 나빠지는 물</b>이에요.<br>
그래서 더 무섭습니다. 오늘 스마트폰 알람에 <b>필터월</b> 하나만 넣어두세요.<br>
물맛·유량·냄새가 이상하면 「원두 탓」「기분 탓」보다 필터 주기부터 보세요.<br>
렌탈이면 방문일에 맞춰 미리 물 받아두고, 자가교체면 누수 체크 5분을 꼭!<br>
체크리스트를 스크린샷으로 남겨두면 「뭐 빠뜨렸지?」할 때 편해요. 가전덕후 생활은 기록 싸움이거든요 ㅎㅎ<br>
오늘 필터 주기만 확인해 봐도 충분합니다. 도움이 되면 저장해 두세요!<br>
렌탈 vs 자가교체 고민되면 기종 댓글 주세요~ 같이 주기표 봐드릴게요 👋
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_filter_06_closing.png" alt="물" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{tags}">{tagline}</p>
""",
    },
}
