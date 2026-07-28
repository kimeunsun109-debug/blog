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
        "title": "지금 신청 가능한 IT·가전 체험단 — 마감·링크 정리（다나와）",
        "slug": "IT가전_체험단_마감정리",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_exp_01_hero.png",
                "alt": "체험단 모니터",
                "prompt": "Samsung monitor box and unboxing on wooden desk Korean apartment, candid iPhone photo soft daylight",
                "shot": "hero",
            },
            {
                "file": "blog_exp_02_list.png",
                "alt": "체험단 목록",
                "prompt": "person browsing laptop event page for product experience campaign, coffee mug phone photo",
                "shot": "use",
            },
            {
                "file": "blog_exp_03_pc.png",
                "alt": "PC 부품",
                "prompt": "RAM sticks motherboard cooler parts on anti-static mat, messy desk candid phone snap",
                "shot": "detail",
            },
            {
                "file": "blog_exp_04_tip.png",
                "alt": "신청 팁",
                "prompt": "hands filling online form on smartphone for product reviewer campaign, sofa evening lamp",
                "shot": "lifestyle",
            },
            {
                "file": "blog_exp_05_review.png",
                "alt": "사용기 작성",
                "prompt": "laptop showing blog draft review with product on desk, notebook checklist lived-in home",
                "shot": "compare",
            },
            {
                "file": "blog_exp_06_closing.png",
                "alt": "당첨 후",
                "prompt": "person smiling holding new monitor packaging at home entrance, warm night phone photo",
                "shot": "closing",
            },
        ],
        "tags": "#체험단 #다나와체험단 #파워서플라이체험단 #헤드폰체험단 #RAM체험단 #IT체험단 #가전덕후 #SuN #리뷰어모집",
        "must_include": {"must_keywords": ["마감", "체험단"], "min_list_items": 5},
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
맛집 체험단만 있는 줄 알았는데, <b style="color:#2B6DE5;">IT·PC·헤드폰 체험단</b>도 은근히 돌아가더라고요.<br>
오늘은 <a href="https://event.danawa.com/experience/lists" target="_blank" rel="noopener">다나와 체험단</a> 기준으로, <b>2026-07-29에 직접 확인한</b> <b>진행중</b> 목록만 마감일·링크랑 같이 정리해볼게요.<br>
(상태는 실시간으로 바뀌니, 신청 직전 목록 페이지를 다시 열어보세요!)
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_01_hero.png" alt="체험단 모니터" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">📋 지금 모집 중 — IT 체험단（사실확인）</p>
<div style="{box}">
출처: <a href="https://event.danawa.com/experience/lists" target="_blank" rel="noopener">event.danawa.com/experience/lists</a>（확인일 2026-07-29）<br><br>
<b>1. MSI MPG A1000GS II 80PLUS골드 풀모듈러 ATX3.1 파워 체험단</b>（MSI）<br>
📅 응모: 2026.07.29~08.05 / 발표: 2026.08.06 / 사용기: 08.07~08.19<br><br>
<b>2. MSI MAG A1000GLS 80PLUS골드 풀모듈러 ATX3.1 파워 체험단</b>（MSI）<br>
📅 응모: 2026.07.29~08.05 / 발표: 2026.08.06 / 사용기: 08.07~08.19<br><br>
<b>3. 젠하이저 HD 480 PRO 헤드폰 체험단</b>（젠하이저）<br>
📅 응모: 2026.07.29~08.04 / 발표: 2026.08.05 / 사용기: 08.06~08.20<br><br>
<b>4. Apacer DDR5-6000 CL38 NOX 패키지（32GB） RAM 체험단</b>（서린씨앤아이）<br>
📅 응모: ~2026.07.31 / 발표: 2026.08.05 / 사용기: 08.06~08.14<br><br>
<b>5. 마이크로닉스 WIZMAX 샤인 케이스 체험단</b>（한미마이크로닉스）<br>
📅 응모: ~2026.08.04 / 발표: 2026.08.06 / 사용기: 08.07~08.23<br><br>
<span style="color:#8A8580; font-size:14pt;">※ 삼성 뷰피니티 모니터·MSI 메인보드 체험단은 응모가 끝났거나 사용기 단계예요. 오늘 글에는 진행중만 넣었습니다!</span>
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_02_list.png" alt="체험단 목록" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧾 신청 전에 꼭 볼 것</p>
<p style="{body}">
1️⃣ <b>사용기 작성 기간</b> — 당첨되면 기간 안에 후기 올려야 함<br>
2️⃣ <b>필수 키워드·사진 수</b> — 가이드 안 지키면 다음 선정에 불리<br>
3️⃣ <b>반납/제공 조건</b> — 제품마다 다름（제공형 vs 반납형）<br>
4️⃣ <b>중복 응모</b> — 같은 시기 여러 개 넣어도 되는지만 체크<br><br>
저는 헐 파워다 하고 바로 눌렀다가… 사용기 일정이 여행이랑 겹쳐서 포기한 적 있음 ㅋㅋ 반성.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_03_pc.png" alt="PC 부품" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✅ SuN 추천 순서（오늘 기준）</p>
<p style="{body}">
• <b>마감 임박</b> — Apacer RAM（~7/31） → 관심 있으면 이번 주 안에<br>
• <b>이번 주~다음 주</b> — 젠하이저 헤드폰（~8/4）, 마이크로닉스 케이스（~8/4）<br>
• <b>여유</b> — MSI 파워 2종（~8/5） — 오늘(7/29)부터 접수 시작!<br><br>
와.. 좋은데?? 싶어도, 사용기 쓸 시간이 없으면 신청이 민폐예요. 흠...
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_04_tip.png" alt="신청 팁" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 체험단 장점 / 단점</p>
<p style="{body}">
<b>장점</b> — 신제품 실사용, 리뷰 소재, 커뮤니티 활동<br>
<b>단점</b> — 선정 경쟁, 마감 압박, 가이드 제약,（반납형이면）아쉬움<br><br>
공모전이 아이디어·영상이라면, 체험단은 <b>손에 만져보는 후기</b> 쪽이 강점이에요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_05_review.png" alt="사용기 작성" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 신청 링크가 다 같은 목록 페이지예요?</b><br>
A. 다나와는 목록에서 각 체험단을 눌러 상세·응모로 들어가요. 위 URL이 허브예요.<br><br>
<b>Q. 가전만 있나요?</b><br>
A. 지금은 PC·주변기기·헤드폰 비중이 커요. 가전은 시즌마다 들쭉날쭉!<br><br>
<b>Q. 마감일 지나도 진행중으로 보이면?</b><br>
A. 캐시/표기 지연일 수 있어요. 상세 페이지 상태가 진짜예요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_exp_06_closing.png" alt="당첨 후" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🧠 선정 확률 올려보는 SuN 메모</p>
<p style="{body}">
• 블로그에 <b>비슷한 카테고리 후기</b>가 있으면 선정에 도움이 되는 편<br>
• 신청 문구는 복붙 말고, 왜 이 제품인지 두세 줄만 구체적으로<br>
• 당첨 후 일정표에 <b>사용기 마감</b>을 먼저 넣고 여행·야근이랑 겹치는지 보기<br>
• PC 부품은 조립 환경·정전기·보증 스티커도 사진에 남기기<br>
• 헤드폰은 음원·사용 환경(집/스튜디오)을 미리 메모해 두면 사용기 쓰기 편해요<br><br>
예전에 모니터 체험 넣고 잊었다가… 발표 문자에 심장 떨어질 뻔함 ㅋㅋ 알람 필수!
</p>

<p style="{sub}">🔗 다른 플랫폼은?</p>
<p style="{body}">
맛집·뷰티는 디너의여왕·리뷰노트 쪽이 많고, <b>IT·가전 실물</b>은 다나와 체험단 비중이 커요.<br>
브랜드 공식 서포터즈·카페 모집도 가끔 뜨니까, 브랜드명 + 체험단 검색을 병행하면 좋아요.<br>
다만 오늘 글 기준으로는 <b>링크·마감을 내가 직접 연 페이지</b>만 적었어요. 루머성 모집글은 뺐습니다.
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
체험단은 공짜 쇼핑이 아니라 <b>기한 있는 숙제형 리뷰</b>에 가까워요.<br>
오늘 정리한 5건은 다나와에서 상태·마감을 다시 보고 고르세요.<br>
특히 Apacer RAM은 이번 주 마감이고, MSI 파워·젠하이저는 오늘부터 접수니까 일정표부터!<br><br>
파워 vs 헤드폰 vs RAM 뭐 넣을지 고민되면 댓글 주세요~ 👋
</p>

<p style="{tags}">{tagline}</p>
""",
    },
}
