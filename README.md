# Blog — 네이버 블로그 자동화

네이버 블로그 관리자 페이지를 Playwright(CDP)로 탐색·수정하는 스크립트 모음입니다.

## 사전 준비

1. Chrome을 원격 디버깅 모드로 실행합니다.

```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

2. 네이버 블로그 관리자에 로그인한 상태의 탭을 열어 둡니다.

3. Python 의존성을 설치합니다.

```bash
cd c:\Users\user\blog
pip install -r requirements.txt
playwright install chromium
```

## 스크립트

| 파일 | 용도 |
|------|------|
| `tmp_probe_admin.py` | 블로그 메인·관리 링크·iframe 구조 탐색 |
| `tmp_probe_basicinfo.py` | 기본 정보(프로필) 관리 페이지 탐색 |
| `tmp_apply_basicinfo.py` | 블로그명·별명·소개글 일괄 수정 |
| `tmp_apply_draft.py` | 글쓰기(SmartEditor) → **임시저장**까지 |
| `tmp_probe_category.py` | 카테고리 관리 페이지 탐색 |
| `tmp_probe_skin.py` | 스킨 목록 페이지 탐색 |
| `tmp_probe_remocon.py` | 리모컨(위젯) 설정 페이지 탐색 |

모든 스크립트는 `CDP`/`CDP_URL`(기본 `http://127.0.0.1:9222`)로 이미 열린 Chrome에 연결합니다.

## 실행 예시

```bash
python tmp_probe_admin.py
python tmp_apply_basicinfo.py
```

### 글 임시저장

Chrome에 네이버 로그인이 된 상태에서:

```bash
# HTML 글 + 이미지 임시저장 (일일 생성물, 권장)
set DRAFT_HTML=posts\2026-07-19_T_트렌드_제습기_임시저장용.html
python tmp_apply_draft.py

# 또는 naver_blog_automation 직접 호출
python scripts\naver_blog_automation.py --mode draft ^
  --html posts\2026-07-19_T_트렌드_제습기_임시저장용.html ^
  --images blog_trend_0719_제습기_01_hero.png,blog_trend_0719_제습기_02_hands.png

# 기본 샘플 제목/본문으로 임시저장 (이미지 없음)
python tmp_apply_draft.py

# 제목·본문 지정
set DRAFT_TITLE=오늘의 가전 체크리스트
set DRAFT_CONTENT=본문 첫 문단입니다.%0A두 번째 문단입니다.
python tmp_apply_draft.py

# 마크다운/텍스트 파일에서 읽기 (첫 줄이 "# 제목"이면 제목으로 사용)
set DRAFT_FILE=drafts\my-post.md
python tmp_apply_draft.py
```

결과는 JSON 한 줄로 출력됩니다. `ok: true`이면 에디터에서 **저장(임시저장)** 클릭까지 완료된 것입니다. **발행은 하지 않습니다** — 네이버 관리자에서 확인 후 수동 발행하세요.

## 설정 변경

각 스크립트 상단의 `blogId`, `URL`, `NEW_NAME` 등 값을 본인 블로그에 맞게 수정하거나, `BLOG_ID` / `DRAFT_TITLE` / `DRAFT_CONTENT` / `DRAFT_FILE` 환경 변수를 사용하세요.

## 주의

- 네이버 이용약관·로봇 정책을 준수하세요.
- 자동화 스크립트는 개인 운영용이며, 계정 정보는 저장소에 커밋하지 마세요.
