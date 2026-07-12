# AGENTS.md

## Cursor Cloud specific instructions

### What this project is
A collection of Python + Playwright scripts that automate the Naver blog admin UI. Every script connects to an **already-running** Chrome via the DevTools Protocol at `http://127.0.0.1:9222` (`p.chromium.connect_over_cdp(...)`); they do **not** launch their own browser.

**모바일·클라우드 에이전트**에서는 `blogctl.py` CLI를 사용하세요. JSON 한 줄로 결과가 출력되어 휴대폰에서 결과 확인이 쉽습니다.

### Mobile / cloud agent quick start

1. Cursor 모바일 앱 또는 [cursor.com/agents](https://cursor.com/agents)에서 이 저장소로 에이전트를 시작합니다.
2. `.cursor/environment.json`이 Chrome CDP와 Python 의존성을 자동 설치합니다.
3. Cursor Secrets에 `BLOG_ID`를 등록합니다 (필수). `apply-basicinfo` 시 `NEW_NAME`, `NEW_NICK`, `NEW_INTRO`도 등록합니다.
4. 작업을 지시합니다. 예:
   - `python3 blogctl.py health` — CDP 연결 확인
   - `python3 blogctl.py probe-admin` — 블로그 메인 탐색
   - `python3 blogctl.py apply-basicinfo` — 기본정보 수정

자세한 모바일 사용법은 `MOBILE.md`를 참고하세요.

### Running / testing
- There is no server or GUI app of its own — scripts are run directly, e.g. `python3 blogctl.py health`.
- Cloud 환경에서는 `chrome-cdp` 터미널이 자동 시작됩니다. 수동 실행 시:
  ```bash
  bash .cursor/start-chrome-cdp.sh
  ```
  Verify with `curl -s http://127.0.0.1:9222/json/version` or `python3 blogctl.py health`.
- The scripts target `blogId` from the `BLOG_ID` env var on `blog.naver.com` / `admin.blog.naver.com` and require an interactive **Naver login** in the connected browser. That login cannot be automated here without account credentials, so the scripts cannot be fully exercised end-to-end in the cloud VM unless a logged-in Chrome profile or session cookies are provided.
- To validate the toolchain without Naver, connect over CDP to any public page (this is exactly the core API the scripts use).
- Lint/build: none configured (plain scripts). Syntax-check with `python3 -m py_compile blogctl.py naver_blog/*.py tmp_*.py`.

### Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `BLOG_ID` | Yes (except `health`) | Naver blog ID |
| `CDP_URL` | No | Default `http://127.0.0.1:9222` |
| `NEW_NAME` | For apply-basicinfo | Blog display name |
| `NEW_NICK` | For apply-basicinfo | Nickname |
| `NEW_INTRO` | For apply-basicinfo | Intro text |

### Gotchas
- `pip3 install` performs a user install (`~/.local`); the `playwright` CLI lands in `~/.local/bin` (not on PATH) — invoke it as `python3 -m playwright ...`.
- Use `--no-sandbox` when launching Chrome (root/container environment).
- Never commit `.env` or Naver credentials. Use Cursor Secrets.
