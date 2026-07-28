#!/usr/bin/env python3
"""임시저장(또는 latest) 글 이미지를 Gemini/ChatGPT로 강제 재생성.

사용 (Windows, AI 이미지 Chrome 9223 로그인 후):
  python scripts/blog_regen_draft_images.py
  python scripts/blog_regen_draft_images.py --idea-id 20
  python scripts/blog_regen_draft_images.py --provider chatgpt
  python scripts/blog_regen_draft_images.py --all-today

기본: logs/latest_post.json 의 이미지 목록을 강제 재생성.
BLOG_IMAGE_PROVIDER 는 web(Gemini/ChatGPT)로 강제합니다.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
LOGS = ROOT / "logs"
IMAGES = ROOT / "images"
POSTS = ROOT / "posts"

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

sys.path.insert(0, str(SCRIPTS))

# 저품질 폴백 차단 + 웹 강제 (import 전에 설정)
os.environ["BLOG_IMAGE_PROVIDER"] = "web"
os.environ.pop("BLOG_IMAGE_ALLOW_LOW_QUALITY", None)


def _load_latest() -> dict:
    meta = LOGS / "latest_post.json"
    if not meta.exists():
        return {}
    return json.loads(meta.read_text(encoding="utf-8"))


def _image_list_from_latest(data: dict) -> list[str]:
    names: list[str] = []
    if data.get("mode") == "dual":
        for p in data.get("posts") or []:
            names.extend(p.get("images") or [])
    names.extend(data.get("images") or [])
    # 순서 유지 중복 제거
    seen: set[str] = set()
    out: list[str] = []
    for n in names:
        if n and n not in seen:
            seen.add(n)
            out.append(n)
    return out


def _specs_for_idea(idea_id: int) -> dict | None:
    from blog_generate_post import POSTS_DB

    return POSTS_DB.get(idea_id)


def main() -> int:
    ap = argparse.ArgumentParser(description="Gemini/ChatGPT로 블로그 이미지 재생성")
    ap.add_argument("--idea-id", type=int, default=0, help="특정 아이디어 이미지만")
    ap.add_argument(
        "--provider",
        default="",
        help="gemini | chatgpt | auto (BLOG_IMAGE_WEB_PROVIDER)",
    )
    ap.add_argument(
        "--all-today",
        action="store_true",
        help="latest_post + 오늘 날짜 HTML에 연결된 이미지 전부",
    )
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.provider.strip():
        os.environ["BLOG_IMAGE_WEB_PROVIDER"] = args.provider.strip().lower()
    else:
        os.environ.setdefault("BLOG_IMAGE_WEB_PROVIDER", "auto")

    from blog_generate_post import make_images_for_spec, POSTS_DB
    from blog_image import is_acceptable_blog_image
    from datetime import date

    targets: list[tuple[str, dict]] = []  # (label, spec)

    if args.idea_id:
        spec = POSTS_DB.get(args.idea_id)
        if not spec:
            print(f"아이디어 {args.idea_id} 없음")
            return 1
        targets.append((f"idea#{args.idea_id}", spec))
    else:
        data = _load_latest()
        # dual posts → idea_id 20/21 등
        if data.get("mode") == "dual":
            for p in data.get("posts") or []:
                iid = p.get("idea_id")
                if iid and iid in POSTS_DB:
                    targets.append((f"{p.get('type')}-{iid}", POSTS_DB[iid]))
                elif p.get("images"):
                    # 스펙 없이 파일명만 있는 경우: 매칭 스펙 찾기
                    imgs = set(p.get("images") or [])
                    for sid, spec in POSTS_DB.items():
                        files = {
                            (it["file"] if isinstance(it, dict) else it[0])
                            for it in spec.get("images", [])
                        }
                        if imgs & files:
                            targets.append((f"match-{sid}", spec))
                            break
        iid = data.get("idea_id")
        if iid and iid in POSTS_DB and not any(t[0].endswith(str(iid)) for t in targets):
            targets.append((f"latest-{iid}", POSTS_DB[iid]))

        if args.all_today:
            today = date.today().isoformat()
            for html in sorted(POSTS.glob(f"{today}_*_임시저장용.html")):
                m = __import__("re").search(r"_(\d{2})_", html.name)
                if m:
                    sid = int(m.group(1))
                    if sid in POSTS_DB and not any(str(sid) in t[0] for t in targets):
                        targets.append((f"today-{sid}", POSTS_DB[sid]))

    if not targets:
        # fallback: contest+experience
        for sid in (20, 21):
            if sid in POSTS_DB:
                targets.append((f"default-{sid}", POSTS_DB[sid]))

    if not targets:
        print("재생성할 스펙이 없습니다.")
        return 1

    # 중복 스펙 제거
    seen_ids: set[int] = set()
    uniq: list[tuple[str, dict, int]] = []
    for label, spec in targets:
        sid = next((k for k, v in POSTS_DB.items() if v is spec), -1)
        if sid in seen_ids:
            continue
        seen_ids.add(sid)
        uniq.append((label, spec, sid))

    print(f"[regen] provider=web / web_provider={os.environ.get('BLOG_IMAGE_WEB_PROVIDER')}")
    print(f"[regen] 대상 {len(uniq)}개 스펙")

    failed = 0
    for label, spec, sid in uniq:
        print(f"\n=== {label} (#{sid}) {spec.get('title', '')[:40]} ===")
        if args.dry_run:
            for item in spec.get("images", []):
                fname = item["file"] if isinstance(item, dict) else item[0]
                path = IMAGES / fname
                ok = is_acceptable_blog_image(path)
                print(f"  {'OK ' if ok else 'BAD'} {fname} ({path.stat().st_size if path.exists() else 0} bytes)")
            continue
        # 기존 저품질 파일 삭제 후 강제 생성
        for item in spec.get("images", []):
            fname = item["file"] if isinstance(item, dict) else item[0]
            path = IMAGES / fname
            if path.exists() and not is_acceptable_blog_image(path):
                path.unlink()
                print(f"  삭제(저품질): {fname}")
        names = make_images_for_spec(spec, force=True)
        for n in names:
            path = IMAGES / n
            if not is_acceptable_blog_image(path):
                print(f"  실패: {n}")
                failed += 1
            else:
                print(f"  완료: {n} ({path.stat().st_size} bytes)")

    if args.dry_run:
        return 0
    print(f"\n[regen] 완료 — 실패 {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
