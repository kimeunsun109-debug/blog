#!/usr/bin/env python3
"""SuN 블로그 일일 자동 업무 — 오전 7시 또는 수동 실행"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_args, **_kwargs):
        return False

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
LOGS = ROOT / "logs"
POSTS = ROOT / "posts"
load_dotenv(ROOT / ".env")
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
PROFILE = Path.home() / "AppData/Local/naver-blog-chrome-debug"
CDP = "http://127.0.0.1:9222/json/version"


def log(msg: str, fh) -> None:
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    fh.write(line + "\n")
    fh.flush()


def cdp_alive() -> bool:
    try:
        with urllib.request.urlopen(CDP, timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def ensure_chrome(fh) -> None:
    if cdp_alive():
        log("Chrome CDP(9222) 연결 OK", fh)
        return
    if not CHROME.exists():
        log("Chrome 실행 파일 없음 — 수동으로 디버그 모드 실행 필요", fh)
        return
    PROFILE.mkdir(parents=True, exist_ok=True)
    subprocess.Popen(
        [
            str(CHROME),
            "--remote-debugging-port=9222",
            f"--user-data-dir={PROFILE}",
            "https://nid.naver.com/nidlogin.login",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    log("Chrome 디버그 모드 시작 — 로그인 대기 15초", fh)
    import time

    for _ in range(15):
        time.sleep(1)
        if cdp_alive():
            log("Chrome CDP 준비 완료", fh)
            return
    log("Chrome CDP 미응답 — 로그인 후 재시도 권장", fh)


def run_step(cmd: list[str], fh) -> int:
    log("실행: " + " ".join(cmd), fh)
    return subprocess.call(cmd, cwd=str(SCRIPTS))


def load_latest_post() -> tuple[Path | None, list[str]]:
    meta = LOGS / "latest_post.json"
    if meta.exists():
        try:
            data = json.loads(meta.read_text(encoding="utf-8"))
            html = Path(data["html"])
            imgs = list(data.get("images", []))
            if html.exists():
                return html, imgs
        except Exception:
            pass
    posts = sorted(POSTS.glob("*_임시저장용.html"))
    if not posts:
        return None, []
    today = date.today().isoformat()
    today_posts = [p for p in posts if p.name.startswith(today)]
    html = today_posts[-1] if today_posts else posts[-1]
    return html, []


def load_posts_for_draft() -> list[dict]:
    """오늘 생성된 글만 임시저장 대상 (과거 글 재임시저장 방지)."""
    today = date.today().isoformat()
    meta = LOGS / "latest_post.json"
    out: list[dict] = []
    if meta.exists():
        try:
            data = json.loads(meta.read_text(encoding="utf-8"))
            if data.get("date") != today:
                return out
            if data.get("mode") == "dual":
                for p in data.get("posts", []):
                    html = Path(p.get("html", ""))
                    if html.exists():
                        out.append(
                            {
                                "type": p.get("type", "post"),
                                "html": html,
                                "images": list(p.get("images", [])),
                            }
                        )
            else:
                html = Path(data.get("html", ""))
                if html.exists():
                    out.append(
                        {
                            "type": "single",
                            "html": html,
                            "images": list(data.get("images", [])),
                        }
                    )
        except Exception:
            pass
    if not out:
        # latest_post 메타가 없으면 posts/ 오늘자만
        today_posts = sorted(POSTS.glob(f"{today}_*_임시저장용.html")) if POSTS.exists() else []
        for html in today_posts:
            out.append({"type": "today_file", "html": html, "images": []})
    return out


def draft_mode_enabled() -> bool:
    return os.environ.get("BLOG_POST_MODE", "draft").strip().lower() != "publish"


def save_drafts_to_naver(py: str, auto: Path, fh) -> int:
    if not draft_mode_enabled():
        log("BLOG_POST_MODE=publish — 네이버 임시저장 건너뜀", fh)
        return 0
    posts = load_posts_for_draft()
    if not posts:
        log("임시저장할 오늘 글이 없음 (생성 실패·과거 글 재사용 방지)", fh)
        return 0

    failed = 0
    for i, post in enumerate(posts, 1):
        html = post["html"]
        imgs = post.get("images", [])
        cmd = [py, str(auto), "--mode", "draft", "--html", str(html)]
        if imgs:
            cmd.extend(["--images", ",".join(imgs)])
        log(
            f"네이버 임시저장 ({i}/{len(posts)}) {post.get('type', 'post')}: "
            f"{html.name}" + (f" + 이미지 {len(imgs)}장" if imgs else ""),
            fh,
        )
        code = run_step(cmd, fh)
        if code != 0:
            # 1회 재시도 (에디터 팝업·세션 흔들림)
            log(f"임시저장 재시도 — {html.name}", fh)
            code = run_step(cmd, fh)
        if code != 0:
            failed += 1
            log(f"경고: 임시저장 실패 — {html.name} (종료코드 {code})", fh)
    if failed:
        log(f"임시저장 완료 — 실패 {failed}/{len(posts)}편", fh)
    else:
        log(f"임시저장 완료 — {len(posts)}편", fh)
    return failed


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    report = LOGS / f"daily_run_{date.today().isoformat()}.txt"
    py = sys.executable
    auto = SCRIPTS / "naver_blog_automation.py"
    gen = SCRIPTS / "blog_generate_post.py"

    with report.open("a", encoding="utf-8") as fh:
        log("=== SuN 블로그 일일 업무 시작 ===", fh)
        ensure_chrome(fh)

        # 1) 오늘 글 2편: 공모전/체험단/정책 로테이션
        code = run_step([py, str(gen), "--dual"], fh)
        gen_ok = code == 0
        if not gen_ok:
            log(f"경고: 글 생성 종료코드 {code} — 오늘 글 없으면 임시저장 건너뜀", fh)

        html, imgs = load_latest_post()
        # dual이면 posts 목록도 로그
        meta = LOGS / "latest_post.json"
        today = date.today().isoformat()
        if meta.exists():
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                if data.get("date") == today and data.get("mode") == "dual":
                    for p in data.get("posts", []):
                        log(
                            f"오늘 글({p.get('type')}): {Path(p.get('html','')).name}",
                            fh,
                        )
                elif data.get("date") == today and html:
                    log(f"오늘 글: {html.name}", fh)
                elif data.get("date") != today:
                    log(f"경고: latest_post.json 날짜가 오늘이 아님 ({data.get('date')})", fh)
                    html, imgs = None, []
                elif html:
                    log(f"오늘 글: {html.name}", fh)
            except Exception:
                if html:
                    log(f"오늘 글: {html.name}", fh)
        elif html:
            log(f"오늘 글: {html.name}", fh)
        else:
            log("오늘 글 없음", fh)

        # 2) 네이버 에디터 임시저장 (제목·본문·이미지) — 오늘 생성분만
        save_drafts_to_naver(py, auto, fh)

        # 3) 내 글 댓글 이웃 → 답글 + 이웃글 방문 (임시저장 실패와 무관하게 실행)
        reply_code = run_step(
            [py, str(auto), "--mode", "reply-commenters", "--limit", "15"], fh
        )
        if reply_code != 0:
            log(f"경고: 답글 종료코드 {reply_code}", fh)

        # 4) IT 이웃 글 댓글 + 하트
        run_step([py, str(auto), "--mode", "visit-it-all"], fh)

        # 5) 이웃신청 10명
        run_step([py, str(auto), "--mode", "apply", "--limit", "10"], fh)

        if html and gen_ok:
            log(
                f"로컬 저장: {html.name}"
                + (f" + 이미지 {len(imgs)}장" if imgs else ""),
                fh,
            )

        log("=== 일일 업무 완료 ===", fh)
    print(f"\n보고서: {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
