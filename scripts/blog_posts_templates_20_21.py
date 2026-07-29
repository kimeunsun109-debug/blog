"""POSTS_DB 템플릿 — 공모전(20) · 체험단(21)"""

POSTS_DB_20_21: dict[int, dict] = {
    20: {
        "title": "요즘 응모할 만한 AI 공모전 정리 — 마감·링크 팩트체크",
        "slug": "AI공모전_마감_링크정리",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_contest_01_hero.png",
                "alt": "AI 공모전",
                "prompt": "laptop on desk showing AI contest webpage Korean apartment, sticky notes calendar, candid iPhone photo",
                "shot": "hero",
            },
            {
                "file": "blog_contest_02_list.png",
                "alt": "공모 목록",
                "prompt": "hands checking contest deadline list on notebook with phone, cafe table candid photo",
                "shot": "use",
            },
            {
                "file": "blog_contest_03_link.png",
                "alt": "공식 링크 확인",
                "prompt": "close-up browser address bar on laptop verifying official contest URL, home desk",
                "shot": "detail",
            },
            {
                "file": "blog_contest_04_tip.png",
                "alt": "응모 팁",
                "prompt": "person writing contest application checklist on notebook coffee cup, soft daylight",
                "shot": "lifestyle",
            },
            {
                "file": "blog_contest_05_compare.png",
                "alt": "공모 비교",
                "prompt": "two printed contest flyers side by side on wooden table with pen, phone snap",
                "shot": "compare",
            },
            {
                "file": "blog_contest_06_closing.png",
                "alt": "응모 준비",
                "prompt": "person smiling after submitting online form on laptop evening lamp Korean home",
                "shot": "closing",
            },
        ],
        "tags": "#AI공모전 #공모전 #대외활동 #링커리어 #위비티 #가전덕후 #SuN #생성형AI #아이디어공모 #체험단카테고리",
        "must_include": {"must_keywords": ["마감"], "min_list_items": 5},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
요즘 「AI 공모전 뭐 있지?」 검색하다 보면 마감 지난 글이 너무 많아요. 헐…<br>
오늘은 <b style="color:#2B6DE5;">지금 응모 가능한 AI 관련 공모전</b>만 골라서, <b>마감일·공식 링크</b>까지 팩트체크한 버전으로 정리해볼게요.<br>
(일정·상금·자격은 바뀔 수 있으니, 클릭 전에 공식 페이지를 한 번 더 확인하세요!)
</p>

{{dynamic_ai_contests}}

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_01_hero.png" alt="AI 공모전" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🔍 SuN이 확인한 방식 (사실확인)</p>
<p style="{body}">
1️⃣ linkareer·wevity·주최 공식 페이지에서 <b>마감일</b> 확인<br>
2️⃣ 접수 링크가 구글폼/공식 도메인인지 체크<br>
3️⃣ 오늘 기준으로 <b>아직 마감 전</b>인 것만 남김<br><br>
예전에 북마크해둔 글 그대로 복붙하면… 대박으로 마감된 공모에 지원하는 참사가 나요 ㅋㅋ<br>
저는 「마감 D-3」 알람을 폰에 두는데, 그래도 놓친 적이 있어서… 요즘은 캘린더에 공모 이름을 그대로 적어요.<br>
장점은 최신 공모만 모을 수 있다는 거고, 단점은 매일 링크가 바뀌어서 글도 같이 갱신해야 한다는 점이에요. 흠...
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_02_list.png" alt="공모 목록" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📌 7월 말~8월 초, 특히 눈여겨볼 것</p>
<div style="{box}">
• <b>보훈 공공데이터·AI 아이디어</b> — 마감 2026-07-31 / <a href="https://www.mpva.go.kr/mpva/contents.do?key=2093" target="_blank" rel="noopener">국가보훈부 공모요강</a><br>
• <b>자유기업원 AI콘텐츠</b> — 마감 2026-07-31 17:00 / <a href="https://www.cfe.org/20260601_29097" target="_blank" rel="noopener">자유기업원 안내</a><br>
• <b>나는 Solo AI</b>（부산정보산업진흥원） — 마감 2026-07-31 / <a href="https://co-worker.co.kr/Contest/contest_view?idx=15000" target="_blank" rel="noopener">공고</a><br>
• <b>통일미래 AI 영상</b> — 신청 마감 2026-07-31（작품 출품은 8/6까지） / <a href="https://linkareer.com/activity/333847" target="_blank" rel="noopener">링커리어</a><br>
• <b>한솔그룹 AI숏폼</b> — 마감 2026-08-02 / linkareer 공고 확인<br><br>
와.. 좋은데?? 싶어도 자격（대학생/일반/팀）이 제각각이라, 본인 해당 여부부터 보세요.
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_03_link.png" alt="공식 링크" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✅ 응모 전 체크리스트</p>
<p style="{body}">
• 주제·분량·파일 형식（영상/기획서/프로토타입）<br>
• 개인정보·초상권·AI 툴 고지 의무<br>
• 중복 응모·팀원 변경 규정<br>
• 수상작 저작권·활용 범위<br><br>
저는 예전에 상금만 보고 썼다가… 제출 포맷이 달라서 다시 찍은 적 있음. 엉엉 울고싶다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_04_tip.png" alt="응모 팁" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 장점 / 단점（솔직）</p>
<p style="{body}">
<b>장점</b> — 포트폴리오·상금·네트워킹, AI 실사용 동기부여<br>
<b>단점</b> — 경쟁 세고, 마감 임박 러시, 공고 변경 잦음<br><br>
가전덕후 입장에선 「제품 리뷰」랑 결이 다르지만, <b>생성형 AI 툴을 집·가전 시나리오에 붙이는</b> 아이디어면 오히려 차별화돼요 ㅎㅎ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_05_compare.png" alt="공모 비교" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 지금 당장 뭐부터 내요?</b><br>
A. 마감이 가까운 7/31 건부터 자격 맞는 것 1~2개만 고르세요.<br><br>
<b>Q. 링커리어 링크만 믿어도 되나요?</b><br>
A. 요약용으로는 OK. 최종은 주최 공식 페이지·구글폼이 기준이에요.<br><br>
<b>Q. 마감일 지난 글 왜 많아요?</b><br>
A. SEO로 오래된 글이 계속 떠요. 그래서 오늘 날짜로 다시 팩트체크한 거예요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_contest_06_closing.png" alt="응모 준비" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧠 초보가 자주 놓치는 포인트</p>
<p style="{body}">
• <b>접수 ≠ 작품 제출</b> — 신청서만 넣고 본편을 안 내는 경우 많음（통일미래 AI처럼 일정 분리）<br>
• <b>팀/개인</b> — 혼자 쓸 건지, 디자이너·개발자 붙일지 먼저 정하기<br>
• <b>사용 AI 툴 고지</b> — 프롬프트·모델명 적으라는 공고가 늘었어요<br>
• <b>지역·소속 제한</b> — 부산 Solo AI처럼 열린 것도 있고, 대학생 전용도 있음<br><br>
저도 「마감 이틀 전」에 발견해서 허겁지겁 쓴 적 있는데… 퀄이 반토막이더라고요. ㅋㅋ 여유 있게 캘린더 알람 추천!
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
AI 공모전은 「많이」보다 <b>마감·자격·제출형식</b>이 맞는 것 한두 개가 승률이에요.<br>
위 목록은 확인일 기준이고, 내일 공고가 바뀔 수 있어요. 그래서 이 글도 매일 다시 씁니다.<br>
링크 클릭 → 공고 PDF/공지 한 번 더 → 그다음에 구글폼, 이 순서가 제일 덜 후회돼요.<br>
장점은 최신 마감만 모은다는 점, 단점은 직접 팩트체크할 시간이 필요하다는 점이에요. ㅎㅎ<br>
관심 분야（영상/아이디어/해커톤） 댓글로 남겨주시면 다음엔 그 축으로만 추려볼게요~ 👋
<br><br>마지막으로 한 줄만 더 — 오늘 정리한 내용이 도움이 됐다면 저장해 두시고, 비슷한 고민 있으시면 댓글로 상황만 적어주세요. 같이 체크리스트 맞춰볼게요!<br>체크리스트를 스크린샷으로 남겨두면 나중에 「내가 뭐 빠뜨렸지?」할 때 진짜 편해요. 가전덕후 생활은 결국 기록 싸움이거든요 ㅎㅎ</p>

<p style="{tags}">{tagline}</p>
""",
    },
    21: {
        "title": "오늘 새로 열린 IT 체험단 3종 — MSI 파워·젠하이저 헤드폰（다나와）",
        "slug": "MSI파워_젠하이저_체험단_신규",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_exp_01_hero.png",
                "alt": "파워·헤드폰 체험",
                "prompt": "PC power supply box and studio headphones on wooden desk Korean apartment, candid iPhone photo soft daylight",
                "shot": "hero",
            },
            {
                "file": "blog_exp_02_list.png",
                "alt": "신규 체험단 목록",
                "prompt": "person scrolling new product experience campaign list on laptop, coffee mug phone photo",
                "shot": "use",
            },
            {
                "file": "blog_exp_03_pc.png",
                "alt": "파워서플라이",
                "prompt": "modular ATX power supply unit cables on anti-static mat, messy PC build desk candid phone snap",
                "shot": "detail",
            },
            {
                "file": "blog_exp_04_tip.png",
                "alt": "헤드폰 체험",
                "prompt": "person trying over-ear headphones at home desk with laptop playlist, sofa evening lamp",
                "shot": "lifestyle",
            },
            {
                "file": "blog_exp_05_review.png",
                "alt": "사용기 작성",
                "prompt": "laptop showing blog draft review with headphones and PSU box on desk, notebook checklist",
                "shot": "compare",
            },
            {
                "file": "blog_exp_06_closing.png",
                "alt": "신청 후",
                "prompt": "person smiling checking phone notification about event winner at home entrance, warm night phone photo",
                "shot": "closing",
            },
        ],
        "tags": "#체험단 #다나와체험단 #MSI파워체험단 #젠하이저체험단 #헤드폰체험단 #파워서플라이 #IT체험단 #가전덕후 #SuN #리뷰어모집",
        "must_include": {"must_keywords": ["마감", "체험단"], "min_list_items": 5},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
지난번에 RAM·케이스·모니터·메인보드 체험단은 이미 정리했잖아요.<br>
오늘은 <b style="color:#2B6DE5;">7월 29일부터 새로 접수 열린</b> 건만 골라봤어요.<br>
<a href="https://event.danawa.com/experience/lists" target="_blank" rel="noopener">다나와 체험단</a> 기준, <b>MSI 1000W 파워 2종 + 젠하이저 HD 480 PRO</b> 입니다.<br>
（이미 다룬 Apacer·WIZMAX·뷰피니티·MSI 보드는 이번 글에서 뺐어요!）
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_01_hero.png" alt="파워·헤드폰" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📋 오늘 신규 오픈 — 3건（사실확인）</p>
<div style="{box}">
출처: <a href="https://event.danawa.com/experience/lists" target="_blank" rel="noopener">event.danawa.com/experience/lists</a>（확인일 2026-07-29）<br><br>
<b>1. MSI MPG A1000GS II 80PLUS골드 풀모듈러 ATX3.1 파워 체험단</b>（MSI）<br>
📅 응모: 2026.07.29~08.05 / 발표: 08.06 / 사용기: 08.07~08.19<br>
키워드: MPG 라인, ATX3.1, 풀모듈러, 1000W<br><br>
<b>2. MSI MAG A1000GLS 80PLUS골드 풀모듈러 ATX3.1 파워 체험단</b>（MSI）<br>
📅 응모: 2026.07.29~08.05 / 발표: 08.06 / 사용기: 08.07~08.19<br>
키워드: MAG 라인, 같은 등급·용량대 / GS II와 스펙·가격대 비교 포인트<br><br>
<b>3. 젠하이저 HD 480 PRO 헤드폰 체험단</b>（젠하이저）<br>
📅 응모: 2026.07.29~08.04 / 발표: 08.05 / 사용기: 08.06~08.20<br>
키워드: 프로 모니터형, 유선, 믹싱·편집·장시간 청취<br><br>
<span style="color:#8A8580; font-size:14pt;">※ 마감이 가장 빠른 건 젠하이저（~8/4）예요. 파워 2종은 ~8/5.</span>
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_02_list.png" alt="신규 목록" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🔌 MSI 파워 2종, 뭐가 달라 보일까?</p>
<p style="{body}">
이름만 보면 GS II / GLS로 갈려요. 체험단 상세·스펙표를 꼭 열어보고 신청하세요.<br>
제가 신청 전에 체크하는 리스트:<br>
• <b>케이블 구성</b> — 12VHPWR / PCIe 개수, 길이<br>
• <b>소음·팬 모드</b> — 제로팬 여부, 부하 구간<br>
• <b>보증·보호회로</b> — OVP/OCP 등 표기<br>
• <b>케이스 호환</b> — 깊이 mm, 모듈러 여유<br>
• <b>내 GPU 소비전력</b> — 1000W가 과한가, 딱인가<br><br>
두 개 다 넣어도 되지만, 사용기 일정이 같으면… 솔직히 체력 싸움입니다 ㅋㅋ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_03_pc.png" alt="파워" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🎧 젠하이저 HD 480 PRO — 이런 분께</p>
<p style="{body}">
• 유선 모니터 헤드폰 후기를 쓰고 싶은 분<br>
• 음악·영상 편집, 팟캐스트, 게임 보이스 구분 경험이 있는 분<br>
• 블루투스 노캔 후기만 많아서, 프로 유선 쪽이 비어 있는 블로그<br><br>
<b>마감이 8/4</b>라서 파워보다 하루 빨라요. 일정 먼저 보고 신청 추천!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_04_tip.png" alt="헤드폰" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧾 신청 전에 꼭 볼 것</p>
<p style="{body}">
1️⃣ <b>사용기 작성 기간</b> — 파워는 08.07~08.19, 헤드폰은 08.06~08.20<br>
2️⃣ <b>필수 키워드·사진 수</b> — 가이드 안 지키면 다음 선정에 불리<br>
3️⃣ <b>반납/제공 조건</b> — 제품마다 다름（제공형 vs 반납형）<br>
4️⃣ <b>조립·측정 환경</b> — 파워는 PC를 열어볼 수 있는지<br>
5️⃣ <b>청취 환경</b> — 헤드폰은 조용한 시간대·음원 리스트<br><br>
저는 헐 파워다 하고 바로 눌렀다가… 사용기 일정이 여행이랑 겹쳐서 포기한 적 있음 ㅋㅋ 반성.
</p>

<p style="{sub}">✅ SuN 추천 순서（오늘 기준）</p>
<p style="{body}">
• <b>1순위</b> — 젠하이저 HD 480 PRO（마감 ~8/4, 하루 더 촉박）<br>
• <b>2순위</b> — MSI 파워 중 내 조립에 맞는 한 모델（GS II or GLS）<br>
• <b>욕심</b> — 파워 둘 다 + 헤드폰… 사용기 3편 각오될 때만!<br><br>
와.. 좋은데?? 싶어도, 사용기 쓸 시간이 없으면 신청이 민폐예요. 흠...
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_05_review.png" alt="사용기" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 체험단 장점 / 단점</p>
<p style="{body}">
<b>장점</b> — 신제품 실사용, 리뷰 소재, 커뮤니티 활동, 고가 주변기기 경험<br>
<b>단점</b> — 선정 경쟁, 마감 압박, 가이드 제약,（반납형이면）아쉬움<br><br>
공모전이 아이디어·영상이라면, 체험단은 <b>손에 만져보는 후기</b> 쪽이 강점이에요.
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 왜 RAM·케이스는 안 넣었어요?</b><br>
A. 이미 이전 체험단 글에서 다뤘어요. 오늘은 <b>신규 오픈 3건</b>만!<br><br>
<b>Q. 신청 링크는요?</b><br>
A. <a href="https://event.danawa.com/experience/lists" target="_blank" rel="noopener">다나와 체험단 목록</a>에서 각 항목을 눌러 상세·응모로 들어가요.<br><br>
<b>Q. GS II랑 GLS 둘 다 넣어도 돼요?</b><br>
A. 보통 가능하지만, 당첨·사용기 일정이 겹치면 힘듭니다. 상세 규정 확인!
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_06_closing.png" alt="신청 후" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧠 선정 확률 올려보는 SuN 메모</p>
<p style="{body}">
• 파워: 현재 시스템 구성（CPU/GPU/와트）을 신청 문구에 한 줄<br>
• 헤드폰: 어떤 음원·작업에 쓸지 구체적으로<br>
• 블로그에 <b>비슷한 카테고리 후기</b>가 있으면 가산점 느낌<br>
• 당첨 후 일정표에 <b>사용기 마감</b>을 먼저 넣기<br>
• 복붙 멘트가 제일 티 나요… 두세 줄만 내 말로!<br><br>
예전에 모니터 체험 넣고 잊었다가… 발표 문자에 심장 떨어질 뻔함 ㅋㅋ 알람 필수!
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
오늘은 겹치는 제품 빼고, <b>방금 열린 파워·헤드폰 체험단</b>만 골랐어요.<br>
젠하이저 마감이 하루 빠르니 일정부터 보고, 파워는 내 PC 와트에 맞는 쪽을!<br>
여러분은 GS II / GLS / 헤드폰 중 어디 넣으실래요? 댓글로 진영 갈라요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
}
