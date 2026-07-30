"""POSTS_DB 템플릿 — 알아두면 좋은 정책 이슈(22)"""

POSTS_DB_22: dict[int, dict] = {
    22: {
        "title": "알아두면 좋은 정책·지원 이슈 — 신청 전 체크리스트",
        "slug": "정책이슈_지원정리",
        "image_mode": "iphone_real",
        "images": [
            {
                "file": "blog_policy_01_hero.png",
                "alt": "정책 서류와 노트북",
                "prompt": "Korean apartment desk with laptop government website papers sticky notes candid iPhone photo",
                "shot": "hero",
            },
            {
                "file": "blog_policy_02_list.png",
                "alt": "지원 목록 체크",
                "prompt": "hands checking subsidy checklist on notebook with phone calendar cafe table candid",
                "shot": "use",
            },
            {
                "file": "blog_policy_03_form.png",
                "alt": "온라인 신청",
                "prompt": "close-up filling online application form on laptop Korean home evening lamp",
                "shot": "detail",
            },
            {
                "file": "blog_policy_04_tip.png",
                "alt": "자격 확인 팁",
                "prompt": "person comparing eligibility notes on paper with phone browser soft daylight",
                "shot": "lifestyle",
            },
            {
                "file": "blog_policy_05_bill.png",
                "alt": "생활비·요금",
                "prompt": "utility bill and calculator on kitchen table Korean home candid phone snap",
                "shot": "compare",
            },
            {
                "file": "blog_policy_06_closing.png",
                "alt": "신청 완료",
                "prompt": "person smiling after submitting online form on laptop warm night Korean home",
                "shot": "closing",
            },
        ],
        "tags": "#정책이슈 #지원금 #바우처 #청년지원 #에너지바우처 #가전덕후 #SuN #생활정보 #디지털바우처",
        "must_include": {
            "must_keywords": ["신청", "자격"],
            "min_list_items": 3,
            "dynamic_blocks": ["policy_issues"],
            "post_type": "current_list",
        },
        "html": """
<p style="{body}">
안녕하세요~가전덕후 SuN 입니다 😊<br><br>
{{topic_hook}}<br>
오늘은 <b style="color:#2B6DE5;">알아두면 좋은 정책·지원 이슈</b>를, 신청 전에 꼭 볼 자격·창구 위주로 정리해볼게요.<br>
(제도는 예산·지자체마다 달라요. 링크 들어가서 <b>오늘 날짜 기준</b>으로 한 번 더 확인하세요!)
</p>

{{dynamic_policy_issues}}

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_01_hero.png" alt="정책 서류" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">🔍 SuN이 보는 기준</p>
<p style="{body}">
1️⃣ <b>누가</b> 받는지（소득·연령·거주·사업자）<br>
2️⃣ <b>언제</b> 받는지（상시 vs 예산 소진 마감）<br>
3️⃣ <b>어디에</b> 신청하는지（복지로·고용센터·지자체）<br>
4️⃣ 가전·IT 생활과 연결되는지（요금·기기·리뷰 표시）<br><br>
예전에 「대충 해당되겠지」 하고 들어갔다가… 서류 하나 없어서 다음 회차로 밀린 적 있어요. 헐 진짜 허무함 ㅋㅋ
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_02_list.png" alt="지원 목록" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">✅ 신청 전 5분 체크리스트</p>
<div style="{box}">
• 주민등록상 주소 = 신청 지자체인가?<br>
• 가구·소득 기준 증빙（건강보험료 등） 준비됐나?<br>
• 동일 유사 지원과 <b>중복 수급</b> 제한은?<br>
• 모바일 앱·공동인증서·간편인증 가능한가?<br>
• 발표·지급까지 기간 — 급전 용도면 기대치 조절<br>
</div>

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_03_form.png" alt="온라인 신청" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">⚖️ 장점 / 단점（솔직）</p>
<p style="{body}">
<b>장점</b> — 생활비·기기·취업 준비 부담을 조금 덜어줌. 정보만 알면 기회<br>
<b>단점</b> — 공고가 자주 바뀌고, SEO 낡은 글이 검색에 많이 뜸<br><br>
그래서 이 글도 <b>오늘 다시 골라 쓴 버전</b>이에요. 어제 글 복붙이면 마감 지난 제도를 추천하는 참사가 나요.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_04_tip.png" alt="자격 확인" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">❓ 자주 묻는 질문</p>
<p style="{body}">
<b>Q. 블로그·체험단이랑 무슨 상관이에요?</b><br>
A. 요금·가전 지원은 리뷰 주제랑 겹치고, 협찬 표시는 정책（표시광고）이슈예요.<br><br>
<b>Q. 링크만 믿어도 되나요?</b><br>
A. 입문용이에요. 최종은 공식 기관·지자체 공고가 기준입니다.<br><br>
<b>Q. 오늘 당장 뭐부터?</b><br>
A. 위 목록에서 자격 맞는 것 1개만 → 공식 페이지 → 캘린더에 마감 알람.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_05_bill.png" alt="생활비" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{sub}">💡 SuN의 솔직 한줄평</p>
<p style="{body}">
정책 글은 「많이」보다 <b>지금 신청 가능한 것</b>이 핵심이에요.<br>
관심 분야（청년/에너지/디지털/육아） 댓글로 남겨주시면 다음엔 그 축으로만 추려볼게요~ 👋<br><br>
마지막으로 — 오늘 내용이 도움됐다면 저장해 두시고, 비슷한 상황이면 댓글로 조건만 적어주세요. 같이 체크리스트 맞춰볼게요!<br>
가전·IT 리뷰하다 보면 요금·기기·표시광고 이슈가 결국 생활 정책이랑 맞닿더라고요. 그래서 가끔은 이런 정리도 올려요 ㅎㅎ 오늘도 화이팅! 저장해두면 나중에 진짜 도움 됩니다.
</p>

<p style="text-align:center; margin:24px 0;">
<img src="blog_policy_06_closing.png" alt="신청 완료" style="max-width:100%; border-radius:12px;" />
</p>

<p style="{tags}">{tagline}</p>
""",
    },
}
