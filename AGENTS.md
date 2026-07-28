# AGENTS.md

## Cursor Cloud specific instructions

### Blog writing model (필수)
- **네이버 블로그 본문 / POSTS_DB 템플릿 / 아이디어 글을 쓰거나 크게 고칠 때**는 반드시 **Claude Sonnet**을 사용한다.
  - 권장: Claude 4.6 Sonnet (Thinking)
  - Composer / GPT / Gemini / Auto 로 본문을 쓰지 않는다.
- Cloud Agent·Automation 생성 시 모델 드롭다운에서 Sonnet을 **매번 직접 확인**한다. (기본 모델 설정이 무시되는 경우가 있음)
- 상세: `data/글작성_모델설정.txt`, `.cursor/rules/blog-writing-sonnet.mdc`
- `blog_generate_post.py --dual` 은 템플릿 렌더만 함 (LLM 모델 무관). 새 글 AI 작성 때만 Sonnet 고정.

### What this project is
A collection of Python + Playwright scripts (`tmp_probe_*.py`, `tmp_apply_basicinfo.py`) that automate the Naver blog admin UI. Every script connects to an **already-running** Chrome via the DevTools Protocol at `http://127.0.0.1:9222` (`p.chromium.connect_over_cdp(...)`); they do **not** launch their own browser. See `README.md` for per-script usage.

### Running / testing
- There is no server or GUI app of its own — scripts are run directly, e.g. `python3 tmp_probe_admin.py`.
- Before running any script you MUST have a Chrome listening on the CDP port. Launch it headless in this environment (the base image ships `google-chrome`, and Playwright's Chromium also works):
  ```bash
  google-chrome --headless=new --no-sandbox --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-cdp-profile about:blank
  ```
  Verify with `curl -s http://127.0.0.1:9222/json/version`.
- The scripts target `blogId=hsrw1011` on `blog.naver.com` / `admin.blog.naver.com` and require an interactive **Naver login** in the connected browser. That login cannot be automated here without account credentials, so the scripts cannot be fully exercised end-to-end in the cloud VM. To validate the toolchain without Naver, connect over CDP to any public page (this is exactly the core API the scripts use).
- Lint/build: none configured (plain scripts). Syntax-check with `python3 -m py_compile tmp_*.py`.
- Draft save (`tmp_apply_draft.py` or `scripts/naver_blog_automation.py --mode draft`) needs a logged-in Naver session in the CDP browser; without login it exits with `not_logged_in` or fails at editor load. It only clicks **저장(임시저장)**, never **발행**. HTML posts upload images from `images/` via the editor toolbar.
- Daily run (`scripts/blog_daily_run.py`) auto-saves today's generated posts (dual mode: contest + experience by default) to Naver draft when `BLOG_POST_MODE=draft`.
- Weekly cleanup (`scripts/blog_weekly_cleanup.py`) runs via `SuN_Blog_Weekly_Cleanup` task (Sunday 08:00); deletes posts/images/logs older than `BLOG_CLEANUP_DAYS` (default 7).

### Gotchas
- `pip3 install` performs a user install (`~/.local`); the `playwright` CLI lands in `~/.local/bin` (not on PATH) — invoke it as `python3 -m playwright ...`.
- Use `--no-sandbox` when launching Chrome (root/container environment).
