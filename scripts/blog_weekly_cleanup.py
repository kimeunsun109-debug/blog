#!/usr/bin/env python3
"""SuN 블로그 주간 정리 — 7일 지난 글·이미지·임시 로그 삭제."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:

    def load_dotenv(*_args, **_kwargs):
        return False

if __name__ == "__main__" and hasattr(__import__("sys").stdout, "reconfigure"):
    try:
        __import__("sys").stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
POSTS = ROOT / "posts"
IMAGES = ROOT / "images"
LOGS = ROOT / "logs"
SEARCH_CACHE = LOGS / "search_cache"

DATE_IN_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})")
IMG_SRC = re.compile(r"""<img[^>]+src=["']([^"']+)["']""", re.I)

# 삭제하지 않을 파일 (최신 상태·누적 기록)
KEEP_LOG_NAMES = frozenset(
    {
        "latest_post.json",
        "latest_search.json",
        "live_contests_cache.json",
        "draft_log.jsonl",
        "naver_reply_log.jsonl",
        "naver_comment_log.jsonl",
        "naver_visit_log.jsonl",
        "naver_neighbor_apply_log.jsonl",
    }
)

# 이미지 불필요 — 날짜/디버그성 로그·캐시
EPHEMERAL_LOG_GLOBS = (
    "daily_run_*.txt",
    "datalab_trends_*.json",
    "search_analysis_*.md",
    "debug_*.json",
    "chatgpt_after_test.json",
    "gemini_login_check.json",
    "draft_fail*.png",
    "cleanup_*.txt",
)


def log(msg: str, fh) -> None:
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    fh.write(line + "\n")
    fh.flush()


def retention_days() -> int:
    try:
        return max(1, int(os.environ.get("BLOG_CLEANUP_DAYS", "7")))
    except ValueError:
        return 7


def file_date(path: Path) -> date | None:
    m = DATE_IN_NAME.search(path.name)
    if m:
        try:
            return date.fromisoformat(m.group(1))
        except ValueError:
            pass
    try:
        return datetime.fromtimestamp(path.stat().st_mtime).date()
    except OSError:
        return None


def is_older_than(path: Path, cutoff: date) -> bool:
    d = file_date(path)
    return d is not None and d < cutoff


def images_in_html(html_path: Path) -> list[str]:
    try:
        html = html_path.read_text(encoding="utf-8")
    except OSError:
        return []
    names: list[str] = []
    for src in IMG_SRC.findall(html):
        name = Path(src).name
        if name and name not in names:
            names.append(name)
    return names


def collect_old_posts(cutoff: date) -> list[Path]:
    if not POSTS.is_dir():
        return []
    old: list[Path] = []
    for path in sorted(POSTS.glob("*.html")):
        if is_older_than(path, cutoff):
            old.append(path)
    return old


def delete_path(path: Path, dry_run: bool) -> bool:
    if not path.exists():
        return False
    if dry_run:
        return True
    try:
        path.unlink()
        return True
    except OSError:
        return False


def cleanup_posts(cutoff: date, dry_run: bool, fh) -> tuple[list[Path], set[str]]:
    removed_posts: list[Path] = []
    image_names: set[str] = set()

    for html in collect_old_posts(cutoff):
        for name in images_in_html(html):
            image_names.add(name)
        if delete_path(html, dry_run):
            removed_posts.append(html)
            log(f"글 삭제: {html.name}", fh)

    return removed_posts, image_names


def cleanup_images(cutoff: date, from_posts: set[str], dry_run: bool, fh) -> list[Path]:
    if not IMAGES.is_dir():
        return []
    removed: list[Path] = []

    for path in sorted(IMAGES.iterdir()):
        if not path.is_file():
            continue
        reason = ""
        if path.name in from_posts:
            reason = "연결된 글 삭제"
        elif is_older_than(path, cutoff):
            reason = f"{retention_days()}일 경과"
        if not reason:
            continue
        if delete_path(path, dry_run):
            removed.append(path)
            log(f"이미지 삭제 ({reason}): {path.name}", fh)

    return removed


def cleanup_ephemeral_logs(cutoff: date, dry_run: bool, fh) -> list[Path]:
    removed: list[Path] = []

    for pattern in EPHEMERAL_LOG_GLOBS:
        for path in LOGS.glob(pattern):
            if path.name in KEEP_LOG_NAMES:
                continue
            if not is_older_than(path, cutoff):
                continue
            if delete_path(path, dry_run):
                removed.append(path)
                log(f"로그 삭제: {path.name}", fh)

    if SEARCH_CACHE.is_dir():
        for path in sorted(SEARCH_CACHE.glob("*.json")):
            if not is_older_than(path, cutoff):
                continue
            if delete_path(path, dry_run):
                removed.append(path)
                log(f"검색 캐시 삭제: {path.name}", fh)

    return removed


def main() -> int:
    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser(description="7일 지난 글·이미지·임시 로그 정리")
    ap.add_argument("--dry-run", action="store_true", help="삭제 목록만 출력")
    ap.add_argument("--days", type=int, default=0, help="보관 일수 (기본: BLOG_CLEANUP_DAYS 또는 7)")
    args = ap.parse_args()

    days = args.days or retention_days()
    cutoff = date.today() - timedelta(days=days)
    dry = args.dry_run

    LOGS.mkdir(parents=True, exist_ok=True)
    report = LOGS / f"cleanup_{date.today().isoformat()}.txt"

    with report.open("a", encoding="utf-8") as fh:
        mode = "DRY-RUN" if dry else "실행"
        log(f"=== SuN 블로그 주간 정리 ({mode}) ===", fh)
        log(f"기준: {cutoff.isoformat()} 이전 ({days}일 보관)", fh)

        removed_posts, img_names = cleanup_posts(cutoff, dry, fh)
        removed_images = cleanup_images(cutoff, img_names, dry, fh)
        removed_logs = cleanup_ephemeral_logs(cutoff, dry, fh)

        summary = {
            "date": date.today().isoformat(),
            "cutoff": cutoff.isoformat(),
            "days": days,
            "dry_run": dry,
            "posts_removed": len(removed_posts),
            "images_removed": len(removed_images),
            "logs_removed": len(removed_logs),
        }
        log(
            f"완료 — 글 {summary['posts_removed']}편, "
            f"이미지 {summary['images_removed']}장, "
            f"로그 {summary['logs_removed']}개",
            fh,
        )
        log(json.dumps(summary, ensure_ascii=False), fh)

    print(f"\n보고서: {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
