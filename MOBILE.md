# 블로그2 — 모바일 클라우드 에이전트 가이드

핸드폰(Cursor iOS/Android 앱 또는 모바일 브라우저)에서 **블로그2** 네이버 블로그 자동화를 실행하는 방법입니다.

## 1. 준비

1. [Cursor Cloud Agents](https://cursor.com/agents) 또는 모바일 앱에서 **이 저장소**(`kimeunsun109-debug/blog`)로 에이전트를 시작합니다.
2. [Cursor Secrets](https://cursor.com/dashboard?tab=cloud-agents)에 다음을 등록합니다.

| Secret 이름 | 설명 | 예시 |
|-------------|------|------|
| `BLOG_ID` | 네이버 블로그 ID | `your_blog_id` |
| `NEW_NAME` | (선택) 기본정보 — 블로그명 | `SuN \| 가전·IT 큐레이션` |
| `NEW_NICK` | (선택) 기본정보 — 별명 | `SuN \| 가전·IT 큐레이션` |
| `NEW_INTRO` | (선택) 기본정보 — 소개글 | 여러 줄 가능 |

3. 저장소의 `.cursor/environment.json`이 의존성 설치와 Chrome CDP 자동 시작을 처리합니다.

## 2. 모바일에서 작업 지시하기

에이전트에게 자연어로 요청하면 됩니다. 아래 예시를 복사해 사용하세요.

### 상태 확인

```
python3 blogctl.py health
```

CDP(Chrome) 연결과 브라우저 버전을 JSON으로 반환합니다.

### 탐색(읽기 전용)

```
python3 blogctl.py probe-admin
python3 blogctl.py probe-basicinfo
python3 blogctl.py probe-category
python3 blogctl.py probe-skin
python3 blogctl.py probe-remocon
```

### 기본정보 수정

Secrets에 `NEW_NAME`, `NEW_NICK`, `NEW_INTRO`를 설정한 뒤:

```
python3 blogctl.py apply-basicinfo
```

## 3. 네이버 로그인 (중요)

클라우드 VM의 Chrome에는 기본적으로 네이버 로그인 세션이 없습니다. 실제 블로그 관리 작업을 하려면 다음 중 하나가 필요합니다.

| 방법 | 설명 |
|------|------|
| **로컬 Chrome + CDP 터널** | 집 PC에서 로그인된 Chrome(`--remote-debugging-port=9222`)을 ngrok 등으로 노출하고, `CDP_URL` Secret을 터널 URL로 설정 |
| **쿠키 주입** | (고급) 로그인된 세션 쿠키를 에이전트가 Playwright context에 주입 — 별도 스크립트 확장 가능 |
| **스냅샷 프로필** | 로그인 완료된 Chrome 프로필을 클라우드 스냅샷에 포함 (환경 설정 후 재사용) |

로그인 없이도 `health`와 공개 페이지 CDP 연결 테스트는 가능합니다.

## 4. 자주 쓰는 모바일 프롬프트

**기본정보 변경**

> BLOG_ID Secret을 사용해서 `python3 blogctl.py apply-basicinfo`를 실행해 주세요. NEW_NAME, NEW_NICK, NEW_INTRO Secret 값을 사용하고, 결과 JSON을 알려주세요.

**관리 페이지 구조 확인**

> `python3 blogctl.py probe-basicinfo`를 실행하고 logged_in 여부와 basic_frame_found 결과를 요약해 주세요.

**환경 점검**

> chrome-cdp 터미널이 떠 있는지 확인하고 `python3 blogctl.py health`를 실행해 주세요.

## 5. 로컬 PC에서 동일하게 실행

```bash
# Chrome CDP 시작 (Windows 예시는 README.md 참고)
bash .cursor/start-chrome-cdp.sh

export BLOG_ID=your_blog_id
python3 blogctl.py health
python3 blogctl.py probe-admin
```

로컬에서는 `.env` 파일을 사용할 수 있습니다 (`.env.example` 참고). **`.env`는 절대 커밋하지 마세요.**

## 6. 문제 해결

| 증상 | 해결 |
|------|------|
| `cdp_unreachable` | `bash .cursor/start-chrome-cdp.sh` 실행 또는 chrome-cdp 터미널 확인 |
| `BLOG_ID 환경 변수가 필요합니다` | Cursor Secrets에 `BLOG_ID` 추가 후 에이전트 재시작 |
| `logged_in: false` | 네이버 로그인 세션 필요 (위 3절 참고) |
| `basic_info_frame_not_found` | 로그인·권한 확인, 관리자 페이지 URL·blogId 확인 |
