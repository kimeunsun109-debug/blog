#!/usr/bin/env python3
"""오늘 올릴 블로그 글 + 이미지 생성 (posts/, images/)"""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
POSTS = ROOT / "posts"
IMAGES = ROOT / "images"
LOGS = ROOT / "logs"
IDEAS_MD = ROOT / "블로그글 아이디어.md"
IDEAS_TXT = DATA / "블로그글 아이디어.txt"
USED = DATA / "used_ideas.json"

from blog_image import create_blog_image
from blog_idea_requirements import (
    infer_requirements,
    merge_requirements,
    parse_idea_title,
    validate_post_html,
)
from blog_post_quality import infer_image_mode, validate_quality
from blog_live_content import inject_dynamic_blocks
from blog_posts_templates_1_5 import POSTS_DB_1_5
from blog_posts_templates_7_14 import POSTS_DB_7_14
from blog_posts_templates_20_21 import POSTS_DB_20_21
from blog_posts_templates_22_policy import POSTS_DB_22
from blog_daily_topics import commit_daily_topics, pick_daily_topics
from blog_seo_engine import build_seo_bundle, update_site_artifacts, wrap_post_html
from blog_search_collector import (
    collect_search_results,
    extract_lsi_from_docs,
    format_search_results_for_prompt,
)
from blog_voice import apply_emphasis_quotes

BODY = "font-family:'Nanum Gothic',나눔고딕,sans-serif; font-size:16pt; line-height:1.8; color:#2C2C2C;"
SUB = (
    "font-family:'Nanum Gothic',나눔고딕,sans-serif; font-size:18pt; font-weight:bold; "
    "color:#E8837A; border-left:4px solid #E8837A; padding-left:14px; "
    "margin:32px 0 14px; letter-spacing:0.5px;"
)
TAGS = (
    "font-family:'Nanum Gothic',나눔고딕,sans-serif; font-size:14pt; "
    "line-height:2; color:#8A8580; margin-top:32px;"
)
BOX = (
    "background:#F5F3F0; border-radius:10px; padding:20px 24px; margin:20px 0; "
    "font-family:'Nanum Gothic',나눔고딕,sans-serif; font-size:15pt; line-height:1.8; color:#2C2C2C;"
)

POSTS_DB: dict[int, dict] = {}
POSTS_DB.update(POSTS_DB_1_5)
POSTS_DB.update(POSTS_DB_7_14)
POSTS_DB.update(POSTS_DB_20_21)
POSTS_DB.update(POSTS_DB_22)

def load_used() -> set[int]:
    if not USED.exists():
        return set()
    try:
        data = json.loads(USED.read_text(encoding="utf-8"))
        return set(int(x) for x in data.get("used", []))
    except Exception:
        return set()


def ideas_path() -> Path:
    if IDEAS_MD.exists():
        return IDEAS_MD
    return IDEAS_TXT


def parse_ideas_file() -> list[tuple[int, str]]:
    path = ideas_path()
    if not path.exists():
        return []
    out: list[tuple[int, str]] = []
    auto_id = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or len(line) < 5:
            continue
        m = re.match(r"^\s*(\d+)\.\s*(.+)", line)
        if m:
            title = m.group(2).strip()
            if len(title) >= 3:
                out.append((int(m.group(1)), title))
        else:
            auto_id += 1
            out.append((auto_id, line))
    return out


def pick_idea_id() -> int:
    used = load_used()
    ideas = parse_ideas_file()
    for iid, title in ideas:
        if iid in (20, 21, 22):
            continue  # 공모전·체험단·정책은 --dual 전용
        if iid in used:
            continue
        if iid in POSTS_DB:
            return iid
        print(f"[경고] 아이디어 {iid} ({title}) — 본문 템플릿 없음, 다음으로")
    for iid, title in ideas:
        if iid in (20, 21, 22):
            continue
        if iid not in used:
            raise SystemExit(f"아이디어 {iid} ({title}) 본문이 없습니다. POSTS_DB에 추가 필요.")
    raise SystemExit("남은 아이디어가 없습니다.")


def save_used(used: set[int]) -> None:
    USED.write_text(
        json.dumps({"used": sorted(used), "updated": date.today().isoformat()}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def make_images_for_spec(spec: dict, *, force: bool = False) -> list[str]:
    from blog_image import is_acceptable_blog_image

    img_names: list[str] = []
    default_mode = spec.get("image_mode")
    title = spec.get("title", "")
    for item in spec["images"]:
        if isinstance(item, dict):
            fname = item["file"]
            prompt = item.get("prompt", item.get("alt", spec["title"]))
            style = item.get("style", "photo")
            shot = item.get("shot", "lifestyle")
            explicit = item.get("image_mode") or default_mode
        else:
            fname, alt = item[0], item[1] if len(item) > 1 else spec["title"]
            prompt = alt
            style = "photo"
            shot = "lifestyle"
            explicit = default_mode
        mode = infer_image_mode(title=title, prompt=prompt, explicit=explicit)
        path = IMAGES / fname
        if (not force) and is_acceptable_blog_image(path):
            print(f"[이미지] 재사용: {fname} ({mode})")
            img_names.append(fname)
            continue
        if path.exists() and not force:
            print(f"[이미지] 저품질/미달 파일 재생성: {fname} ({path.stat().st_size} bytes)")
        print(f"[이미지] 모드={mode} → {fname}")
        ok = create_blog_image(prompt, path, style=style, shot=shot, image_mode=mode)
        if not ok:
            print(f"[이미지] 경고: {fname} 생성 실패")
        img_names.append(fname)
        time.sleep(2)
    return img_names


def get_idea_raw_title(idea_id: int) -> str:
    for iid, title in parse_ideas_file():
        if iid == idea_id:
            return title
    return ""


def render_post(
    idea_id: int,
    *,
    post_date: str | None = None,
    topic: dict | None = None,
) -> tuple[Path, list[str], dict]:
    base = POSTS_DB[idea_id]
    spec = dict(base)
    # 주제 로테이션: 제목·슬러그·훅을 매일 다르게 (이미지 파일명은 템플릿과 동일 유지)
    if topic:
        if topic.get("title"):
            spec["title"] = topic["title"]
        if topic.get("slug"):
            spec["slug"] = topic["slug"]

    raw_title = (topic or {}).get("title") or get_idea_raw_title(idea_id) or spec.get("title", "")
    clean_title, _ = parse_idea_title(raw_title)

    req = infer_requirements(raw_title)
    req = merge_requirements(req, spec.get("must_include"))
    # 정책/체험단 동적 블록 보강
    if idea_id == 22 and "policy_issues" not in req.dynamic_blocks:
        req.dynamic_blocks.append("policy_issues")
    if idea_id == 21 and "experience_list" not in req.dynamic_blocks:
        req.dynamic_blocks.append("experience_list")
    if idea_id == 20 and "ai_contests" not in req.dynamic_blocks:
        req.dynamic_blocks.append("ai_contests")

    today = post_date or date.today().isoformat()
    out_html = POSTS / f"{today}_{idea_id:02d}_{spec['slug']}_임시저장용.html"
    img_names = make_images_for_spec(spec)

    body_html = spec["html"].format(
        body=BODY,
        sub=SUB,
        box=BOX,
        tags=TAGS,
        tagline=spec["tags"],
    )
    body_html = inject_dynamic_blocks(
        body_html,
        req.dynamic_blocks,
        angle=(topic or {}).get("angle"),
        topic_hook=(topic or {}).get("hook", ""),
    )
    # 「중요문장」 → 굵은 파란색 (기계적 기호 제거)
    body_html = apply_emphasis_quotes(body_html)

    errors = validate_post_html(body_html, req, clean_title or raw_title)
    if errors:
        print("[검증 실패] 아이디어 핵심 내용 누락:")
        for e in errors:
            print(f"  - {e}")
        raise SystemExit(1)

    quality_errors = validate_quality(body_html)
    if quality_errors:
        print("[검증 실패] 블로그 품질 기준 미달:")
        for e in quality_errors:
            print(f"  - {e}")
        raise SystemExit(1)

    print(f"[검증] 필수 요구사항 + 품질 기준 OK — 유형: {req.post_type}")
    seo_bundle = build_seo_bundle(
        title=spec["title"],
        slug_hint=spec["slug"],
        body_html=body_html,
        tags=spec["tags"],
        post_date=today,
        posts_dir=POSTS,
    )
    full = wrap_post_html(seo_bundle)
    out_html.write_text(full, encoding="utf-8")
    update_site_artifacts(ROOT)
    print(f"[글] {out_html}")
    return out_html, img_names, seo_bundle.report


def save_search_brief(
    keyword: str,
    *,
    naver_n: int = 10,
    google_n: int = 10,
    use_naver: bool = True,
    use_google: bool = True,
) -> tuple[Path, list, list[str]]:
    """키워드로 네이버/구글 상위 문서를 수집하고 분석 MD만 저장 (본문 AI 생성 없음)."""
    docs = collect_search_results(
        keyword,
        naver_n=naver_n,
        google_n=google_n,
        use_naver=use_naver,
        use_google=use_google,
    )
    lsi = extract_lsi_from_docs(docs, keyword)
    LOGS.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^\w가-힣\-]+", "_", keyword)[:60]
    analysis_path = LOGS / f"search_analysis_{date.today().isoformat()}_{safe}.md"
    titles = "\n".join(f"- {d.title} ({d.source})" for d in docs[:15])
    analysis_path.write_text(
        f"# 검색 브리프: {keyword}\n\n"
        f"- 수집일: {date.today().isoformat()}\n"
        f"- 상위 문서 수: {len(docs)}\n"
        f"- LSI 후보: {', '.join(lsi)}\n\n"
        f"## 상위 제목 패턴\n{titles}\n\n"
        f"## SEARCH_RESULTS\n{format_search_results_for_prompt(docs)}\n",
        encoding="utf-8",
    )
    print(f"[검색 브리프] {analysis_path} ({len(docs)}건)")
    return analysis_path, docs, lsi


def inject_search_brief_box(body_html: str, keyword: str, docs: list, lsi: list[str]) -> str:
    """템플릿 본문 앞에 경쟁사 검색 요약 박스만 붙임 (본문은 템플릿 유지)."""
    if not docs:
        return body_html
    lines = []
    for d in docs[:5]:
        lines.append(f"• [{d.source}] {d.title}")
    lsi_txt = ", ".join(lsi[:8]) if lsi else "-"
    box = f"""
<p style="{SUB}">📡 실시간 검색 상위 흐름 (참고)</p>
<div style="{BOX}">
<b style="color:#E8837A;">타겟 키워드</b> — {keyword}<br>
<b style="color:#E8837A;">연관 키워드(LSI)</b> — {lsi_txt}<br><br>
{"<br>".join(lines)}<br><br>
<span style="color:#8A8580;">※ 본문은 SuN 템플릿 기준 작성 · 위 자료는 차별화 참고용</span>
</div>
"""
    # 첫 단락 뒤에 삽입
    m = re.search(r"</p>", body_html)
    if not m:
        return box + body_html
    idx = m.end()
    return body_html[:idx] + box + body_html[idx:]


def render_spec_dict(
    spec: dict,
    *,
    post_date: str | None = None,
    idea_label: str = "trend",
) -> tuple[Path, list[str], dict]:
    """동적 스펙(트렌드 글 등) 렌더."""
    today = post_date or date.today().isoformat()
    slug = spec["slug"]
    out_html = POSTS / f"{today}_{idea_label}_{slug}_임시저장용.html"
    img_names = make_images_for_spec(spec)

    body_html = spec["html"].format(
        body=BODY,
        sub=SUB,
        box=BOX,
        tags=TAGS,
        tagline=spec["tags"],
    )
    body_html = apply_emphasis_quotes(body_html)

    req = merge_requirements(
        infer_requirements(spec.get("title", "")),
        spec.get("must_include"),
    )
    errors = validate_post_html(body_html, req, spec.get("title", ""))
    if errors:
        print("[검증 실패] 트렌드 글 핵심 누락:")
        for e in errors:
            print(f"  - {e}")
        raise SystemExit(1)

    quality_errors = validate_quality(body_html)
    if quality_errors:
        print("[검증 실패] 블로그 품질 기준 미달:")
        for e in quality_errors:
            print(f"  - {e}")
        raise SystemExit(1)

    seo_bundle = build_seo_bundle(
        title=spec["title"],
        slug_hint=spec["slug"],
        body_html=body_html,
        tags=spec["tags"],
        post_date=today,
        posts_dir=POSTS,
    )
    full = wrap_post_html(seo_bundle)
    out_html.write_text(full, encoding="utf-8")
    update_site_artifacts(ROOT)
    print(f"[글] {out_html}")
    return out_html, img_names, seo_bundle.report


def render_trend_post(*, post_date: str | None = None) -> tuple[Path, list[str], dict, dict]:
    from blog_datalab import save_used_trend
    from blog_trend_writer import make_today_trend_spec

    spec = make_today_trend_spec()
    if not spec:
        raise SystemExit("데이터랩 트렌드 키워드를 뽑지 못했습니다.")
    html_path, images, seo = render_spec_dict(spec, post_date=post_date, idea_label="T")
    kw = spec.get("trend_keyword") or ""
    if kw:
        save_used_trend(kw)
    return html_path, images, seo, spec


def _write_latest_meta(payload: dict) -> None:
    meta = LOGS / "latest_post.json"
    LOGS.mkdir(parents=True, exist_ok=True)
    meta.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--regen-images", type=int, default=0, help="아이디어 번호 이미지만 재생성")
    ap.add_argument("--idea-id", type=int, default=0, help="특정 아이디어 번호로 생성")
    ap.add_argument("--force", action="store_true", help="오늘 글 있어도 재생성")
    ap.add_argument("--prepare-date", type=str, default="", help="파일명 날짜 (YYYY-MM-DD)")
    ap.add_argument(
        "--keyword",
        type=str,
        default="",
        help="네이버+구글 상위 문서 수집 (검색 브리프 저장). 본문은 --idea-id 템플릿으로 작성",
    )
    ap.add_argument("--naver-n", type=int, default=10, help="네이버 블로그 수집 개수")
    ap.add_argument("--google-n", type=int, default=10, help="구글 CSE 수집 개수")
    ap.add_argument("--naver-only", action="store_true", help="네이버만 검색")
    ap.add_argument("--google-only", action="store_true", help="구글만 검색")
    ap.add_argument("--search-only", action="store_true", help="검색만 수집하고 글 생성 안 함")
    ap.add_argument("--skip-images", action="store_true", help="이미지 생성 생략")
    ap.add_argument(
        "--dual",
        action="store_true",
        help="AI 공모전(20) + IT·가전 체험단(21) = 하루 2편 (매일 갱신)",
    )
    ap.add_argument(
        "--trend-idea",
        action="store_true",
        help="(구 dual) 데이터랩 트렌드 1편 + 아이디어 1편",
    )
    ap.add_argument("--trend-only", action="store_true", help="데이터랩 트렌드 글만 생성")
    args = ap.parse_args()

    IMAGES.mkdir(parents=True, exist_ok=True)
    POSTS.mkdir(parents=True, exist_ok=True)

    search_docs = []
    search_lsi: list[str] = []
    analysis_file = ""

    # --- 검색만 / 검색+템플릿 (AI API 본문 생성 없음) ---
    if args.keyword.strip():
        kw = args.keyword.strip()
        analysis_path, search_docs, search_lsi = save_search_brief(
            kw,
            naver_n=args.naver_n,
            google_n=args.google_n,
            use_naver=not args.google_only,
            use_google=not args.naver_only,
        )
        analysis_file = str(analysis_path)
        print(format_search_results_for_prompt(search_docs))
        if args.search_only or not args.idea_id:
            if not args.idea_id:
                print("[안내] 본문은 AI API 없이 템플릿으로 씁니다. 예:")
                print(f'  python blog_generate_post.py --keyword "{kw}" --idea-id 8 --force')
            meta = ROOT / "logs" / "latest_search.json"
            meta.parent.mkdir(parents=True, exist_ok=True)
            meta.write_text(
                json.dumps(
                    {
                        "keyword": kw,
                        "count": len(search_docs),
                        "lsi": search_lsi,
                        "analysis": analysis_file,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            if args.search_only or not args.idea_id:
                return 0

    if args.regen_images:
        iid = args.regen_images
        if iid not in POSTS_DB:
            print(f"아이디어 {iid} 없음")
            return 1
        imgs = make_images_for_spec(POSTS_DB[iid], force=True)
        meta = LOGS / "latest_post.json"
        if meta.exists():
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                data["images"] = imgs
                meta.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass
        print(f"[완료] 이미지 {len(imgs)}장 재생성")
        return 0

    post_date = args.prepare_date.strip() or date.today().isoformat()
    today = date.today().isoformat()

    def _run_render(idea_id: int, topic: dict | None = None):
        global create_blog_image
        if args.skip_images:
            print("[안내] --skip-images: 이미지 파일은 나중에 --regen-images 로 만들 수 있습니다.")
            _orig_create = create_blog_image

            def _noop_create(prompt, path, style="photo", shot="lifestyle", image_mode=None):  # noqa: ANN001
                # 빈 파일로 덮어쓰지 않음 — 나중에 실제 생성
                path.parent.mkdir(parents=True, exist_ok=True)
                return True

            create_blog_image = _noop_create
            try:
                return render_post(idea_id, post_date=post_date, topic=topic)
            finally:
                create_blog_image = _orig_create
        return render_post(idea_id, post_date=post_date, topic=topic)

    # --- 하루 2편: 공모전/체험단/정책 로테이션 (매일 다른 각도) ---
    if args.dual:
        topics = pick_daily_topics(2)
        if not args.force:
            today_posts = sorted(POSTS.glob(f"{today}_*_임시저장용.html"))
            # 오늘 이미 로테이션 2편이 있으면 스킵
            wanted_slugs = {t.get("slug", "") for t in topics}
            have = {
                p.name
                for p in today_posts
                if any(s and s in p.name for s in wanted_slugs)
                or any(f"_{t['idea_id']:02d}_" in p.name for t in topics)
            }
            if len(today_posts) >= 2 and len(have) >= 2:
                print(f"[글] 오늘 dual 이미 있음 — 스킵 ({len(today_posts)}개)")
                return 0

        posts_meta = []
        for i, topic in enumerate(topics, 1):
            idea_id = int(topic["idea_id"])
            print(f"[dual] {i}/2 {topic.get('type')} ({topic.get('id')}) — {topic.get('title', '')[:40]}")
            html, imgs, seo = _run_render(idea_id, topic=topic)
            posts_meta.append(
                {
                    "type": topic.get("type", "post"),
                    "topic_id": topic.get("id"),
                    "angle": topic.get("angle"),
                    "idea_id": idea_id,
                    "title": topic.get("title") or POSTS_DB[idea_id].get("title"),
                    "html": str(html),
                    "images": imgs,
                    "seo": seo,
                }
            )

        commit_daily_topics(topics)
        payload = {
            "date": post_date,
            "mode": "dual",
            "posts": posts_meta,
            "idea_id": posts_meta[-1]["idea_id"],
            "html": posts_meta[-1]["html"],
            "images": posts_meta[-1]["images"],
            "seo": posts_meta[-1]["seo"],
            "search_analysis": analysis_file or None,
            "keyword": args.keyword.strip() or None,
        }
        _write_latest_meta(payload)
        print(
            "[완료] 하루 2편 — "
            + " + ".join(f"{p['type']}({p.get('topic_id')})" for p in posts_meta)
        )
        return 0

    # --- (구) 트렌드 + 아이디어 ---
    if args.trend_idea:
        if not args.force:
            today_posts = sorted(POSTS.glob(f"{today}_*_임시저장용.html"))
            has_trend = any("_T_" in p.name for p in today_posts)
            has_idea = any(re.search(r"_\d{2}_", p.name) for p in today_posts)
            if has_trend and has_idea:
                print(f"[글] 오늘 트렌드·아이디어 이미 있음 — 스킵 ({len(today_posts)}개)")
                return 0

        print("[trend-idea] 1/2 데이터랩 트렌드 글…")
        if args.skip_images:
            global create_blog_image
            _orig = create_blog_image

            def _noop(prompt, path, style="photo", shot="lifestyle", image_mode=None):  # noqa: ANN001
                path.parent.mkdir(parents=True, exist_ok=True)
                return True

            create_blog_image = _noop
            try:
                t_html, t_imgs, t_seo, t_spec = render_trend_post(post_date=post_date)
            finally:
                create_blog_image = _orig
        else:
            t_html, t_imgs, t_seo, t_spec = render_trend_post(post_date=post_date)

        print("[trend-idea] 2/2 원하는 글(아이디어 리스트)…")
        idea_id = args.idea_id or pick_idea_id()
        if search_docs and idea_id in POSTS_DB:
            kw = args.keyword.strip() or POSTS_DB[idea_id].get("title", "")
            POSTS_DB[idea_id] = dict(POSTS_DB[idea_id])
            POSTS_DB[idea_id]["html"] = inject_search_brief_box(
                POSTS_DB[idea_id]["html"], kw, search_docs, search_lsi
            )
        i_html, i_imgs, i_seo = _run_render(idea_id)
        if idea_id not in (20, 21, 22):
            used = load_used()
            used.add(idea_id)
            save_used(used)

        payload = {
            "date": post_date,
            "mode": "dual",
            "posts": [
                {
                    "type": "trend",
                    "keyword": t_spec.get("trend_keyword"),
                    "html": str(t_html),
                    "images": t_imgs,
                    "seo": t_seo,
                },
                {
                    "type": "idea",
                    "idea_id": idea_id,
                    "html": str(i_html),
                    "images": i_imgs,
                    "seo": i_seo,
                },
            ],
            "idea_id": idea_id,
            "html": str(i_html),
            "images": i_imgs,
            "seo": i_seo,
            "search_analysis": analysis_file or None,
            "keyword": args.keyword.strip() or t_spec.get("trend_keyword"),
        }
        _write_latest_meta(payload)
        print(f"[완료] 트렌드({t_spec.get('trend_keyword')}) + 아이디어#{idea_id}")
        return 0

    if args.trend_only:
        t_html, t_imgs, t_seo, t_spec = render_trend_post(post_date=post_date)
        _write_latest_meta(
            {
                "date": post_date,
                "mode": "trend",
                "keyword": t_spec.get("trend_keyword"),
                "html": str(t_html),
                "images": t_imgs,
                "seo": t_seo,
            }
        )
        return 0

    if args.idea_id:
        idea_id = args.idea_id
        if idea_id not in POSTS_DB:
            print(f"아이디어 {idea_id} 본문 없음")
            return 1
    else:
        if not args.force:
            meta = LOGS / "latest_post.json"
            if meta.exists():
                try:
                    data = json.loads(meta.read_text(encoding="utf-8"))
                    if data.get("date") == today:
                        html = Path(data.get("html", ""))
                        if html.exists():
                            print(f"[글] 오늘 글 이미 있음 — 스킵: {html.name}")
                            return 0
                except Exception:
                    pass
            today_posts = sorted(POSTS.glob(f"{today}_*_임시저장용.html"))
            if today_posts:
                print(f"[글] 오늘 글 이미 있음 — 스킵: {today_posts[-1].name}")
                return 0
        idea_id = pick_idea_id()

    # 검색 브리프가 있으면 템플릿 렌더 전에 스펙 html에 주입
    if search_docs and idea_id in POSTS_DB:
        kw = args.keyword.strip() or POSTS_DB[idea_id].get("title", "")
        POSTS_DB[idea_id] = dict(POSTS_DB[idea_id])
        POSTS_DB[idea_id]["html"] = inject_search_brief_box(
            POSTS_DB[idea_id]["html"], kw, search_docs, search_lsi
        )

    html_path, images, seo_report = _run_render(idea_id)

    if not args.idea_id or args.force:
        if idea_id not in (20, 21, 22):
            used = load_used()
            used.add(idea_id)
            save_used(used)
    _write_latest_meta(
        {
            "date": post_date,
            "idea_id": idea_id,
            "html": str(html_path),
            "images": images,
            "seo": seo_report,
            "search_analysis": analysis_file or None,
            "keyword": args.keyword.strip() or None,
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
