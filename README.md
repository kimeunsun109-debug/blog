# Blog — 네이버 블로그 자동화

네이버 블로그 관리자 페이지를 Playwright(CDP)로 탐색·수정하는 스크립트 모음입니다.

**모바일·클라우드 에이전트** 사용법은 [MOBILE.md](MOBILE.md)를 참고하세요.

## 사전 준비

1. Chrome을 원격 디버깅 모드로 실행합니다.

```bash
# Linux / Cloud Agent
bash .cursor/start-chrome-cdp.sh

# Windows
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

2. 네이버 블로그 관리자에 로그인한 상태의 탭을 열어 둡니다.

3. Python 의존성을 설치합니다.

```bash
cd c:\Users\user\blog
pip install -r requirements.txt
playwright install chromium
```

4. 환경 변수를 설정합니다 (`BLOG_ID` 필수).

```bash
export BLOG_ID=your_blog_id
# 또는 .env.example을 참고해 .env 파일 생성
```

## CLI (모바일·클라우드 권장)

| 명령 | 용도 |
|------|------|
| `python3 blogctl.py health` | CDP 연결 상태 확인 |
| `python3 blogctl.py probe-admin` | 블로그 메인 탐색 |
| `python3 blogctl.py probe-basicinfo` | 기본 정보 페이지 탐색 |
| `python3 blogctl.py apply-basicinfo` | 블로그명·별명·소개글 수정 |
| `python3 blogctl.py probe-category` | 카테고리 관리 탐색 |
| `python3 blogctl.py probe-skin` | 스킨 목록 탐색 |
| `python3 blogctl.py probe-remocon` | 리모컨 설정 탐색 |

결과는 JSON 한 줄로 출력됩니다.

## 레거시 스크립트

| 파일 | 용도 |
|------|------|
| `tmp_probe_admin.py` | `blogctl.py probe-admin`과 동일 |
| `tmp_probe_basicinfo.py` | `blogctl.py probe-basicinfo`와 동일 |
| `tmp_apply_basicinfo.py` | `blogctl.py apply-basicinfo`와 동일 |
| `tmp_probe_category.py` | `blogctl.py probe-category`와 동일 |
| `tmp_probe_skin.py` | `blogctl.py probe-skin`와 동일 |
| `tmp_probe_remocon.py` | `blogctl.py probe-remocon`와 동일 |

모든 스크립트는 `CDP_URL`(기본 `http://127.0.0.1:9222`)로 이미 열린 Chrome에 연결합니다.

## Cloud Agent 환경

`.cursor/environment.json`에 Chrome CDP 자동 시작과 의존성 설치가 정의되어 있습니다. Cursor Cloud Agent가 이 저장소에서 시작되면 `chrome-cdp` 터미널이 함께 올라갑니다.

## 설정 변경

`BLOG_ID`, `NEW_NAME` 등은 환경 변수 또는 Cursor Secrets로 설정합니다. 스크립트 파일을 직접 수정할 필요가 없습니다.

## 주의

- 네이버 이용약관·로봇 정책을 준수하세요.
- 자동화 스크립트는 개인 운영용이며, 계정 정보는 저장소에 커밋하지 마세요.
