"""STIX Blog SEO helpers — meta/schema wrap + site artifacts (no AI body writer)."""

from __future__ import annotations

import html
import json
import math
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

SITE_URL = "https://blog.naver.com/hsrw1011"
SITE_NAME = "SuN 가전IT 큐레이션"
SITE_LOCALE = "ko_KR"
DEFAULT_AUTHOR = "SuN"


@dataclass
class SeoBundle:
    slug: str
    canonical: str
    seo_title: str
    meta_description: str
    focus_keyword: str
    lsi_keywords: list[str]
    long_tail_keywords: list[str]
    reading_time_min: int
    modified_iso: str
    faq_items: list[tuple[str, str]]
    json_ld: list[dict]
    toc_html: str
    internal_links_html: str
    external_links_html: str
    related_posts_html: str
    final_html: str
    report: dict


def _strip_html(source: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", source)
    return re.sub(r"\s+", " ", no_tags).strip()


def _slugify_korean(text: str) -> str:
    raw = re.sub(r"\s+", "-", text.strip().lower())
    raw = re.sub(r"[^0-9a-zA-Z가-힣\-_]+", "", raw)
    return raw[:120] or "post"


def _extract_faq(body_html: str) -> list[tuple[str, str]]:
    faqs: list[tuple[str, str]] = []
    qa_pattern = re.compile(r"<b>Q\.\s*(.*?)</b><br>\s*A\.\s*(.*?)(?:<br><br>|</p>)", re.S)
    for q, a in qa_pattern.findall(body_html):
        q_txt = _strip_html(q)
        a_txt = _strip_html(a)
        if q_txt and a_txt:
            faqs.append((q_txt, a_txt))
    return faqs[:8]


def _extract_images(body_html: str) -> list[tuple[str, str]]:
    return [(src, alt or "블로그 이미지") for src, alt in re.findall(r'<img src="([^"]+)" alt="([^"]*)"', body_html)]


def _upgrade_image_tags(body_html: str) -> str:
    def repl(match: re.Match[str]) -> str:
        src, alt, style = match.group(1), match.group(2), match.group(3)
        title = html.escape(alt)
        return (
            f'<figure style="margin:0;">'
            f'<img src="{src}" alt="{alt}" title="{title}" loading="lazy" decoding="async" '
            f'width="1200" height="675" style="{style}" />'
            f'<figcaption style="font-size:12pt;color:#8A8580;margin-top:8px;">{title}</figcaption>'
            f"</figure>"
        )

    return re.sub(r'<img src="([^"]+)" alt="([^"]*)" style="([^"]+)" ?/>', repl, body_html)


def _keywords_from_title(title: str, tags_line: str) -> tuple[str, list[str], list[str]]:
    hashtags = [t.strip("#") for t in tags_line.split() if t.startswith("#")]
    focus = hashtags[0] if hashtags else title.split(" ")[0]
    lsi = list(dict.fromkeys([focus, *hashtags[1:6], "실사용", "비교", "선택팁"]))[:8]
    long_tail = [
        f"{focus} 왜 필요할까",
        f"{focus} 장단점 정리",
        f"{focus} 구매 전 체크리스트",
        f"{focus} 실제 사용 후기",
    ]
    return focus, lsi, long_tail


def _build_json_ld(*, title: str, description: str, canonical: str, image_urls: list[str], faq_items: list[tuple[str, str]], modified_iso: str) -> list[dict]:
    out = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": title,
            "description": description,
            "datePublished": modified_iso,
            "dateModified": modified_iso,
            "author": {"@type": "Person", "name": DEFAULT_AUTHOR},
            "publisher": {"@type": "Organization", "name": SITE_NAME},
            "mainEntityOfPage": canonical,
            "image": image_urls,
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE_URL},
                {"@type": "ListItem", "position": 2, "name": title, "item": canonical},
            ],
        },
        {"@context": "https://schema.org", "@type": "Organization", "name": SITE_NAME, "url": SITE_URL},
        {"@context": "https://schema.org", "@type": "Person", "name": DEFAULT_AUTHOR},
    ]
    if faq_items:
        out.append(
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faq_items
                ],
            }
        )
    return out


def build_seo_bundle(*, title: str, slug_hint: str, body_html: str, tags: str, post_date: str, posts_dir: Path) -> SeoBundle:
    slug = _slugify_korean(slug_hint or title)
    canonical = f"{SITE_URL}/{quote(slug)}"
    plain = _strip_html(body_html)
    summary = plain[:155].strip() + ("..." if len(plain) > 155 else "")
    seo_title = title if len(title) <= 64 else f"{title[:61]}..."
    focus, lsi, long_tail = _keywords_from_title(title, tags)
    reading_time = max(1, math.ceil(len(plain) / 430))
    modified_iso = f"{post_date}T09:00:00+09:00"
    faq_items = _extract_faq(body_html)
    images = _extract_images(body_html)
    image_urls = [f"{SITE_URL}/images/{quote(src)}" for src, _ in images]
    upgraded = _upgrade_image_tags(body_html)
    final_html = upgraded + f'<p style="font-size:12pt;color:#8A8580;">⏱ 읽는 시간: 약 {reading_time}분 · 업데이트: {post_date}</p>'
    json_ld = _build_json_ld(
        title=title,
        description=summary,
        canonical=canonical,
        image_urls=image_urls,
        faq_items=faq_items,
        modified_iso=modified_iso,
    )
    report = {
        "seo_title": seo_title,
        "meta_description": summary,
        "slug": slug,
        "focus_keyword": focus,
        "lsi_keywords": lsi,
        "long_tail_keywords": long_tail,
        "faq_count": len(faq_items),
        "reading_time_min": reading_time,
    }
    return SeoBundle(
        slug=slug,
        canonical=canonical,
        seo_title=seo_title,
        meta_description=summary,
        focus_keyword=focus,
        lsi_keywords=lsi,
        long_tail_keywords=long_tail,
        reading_time_min=reading_time,
        modified_iso=modified_iso,
        faq_items=faq_items,
        json_ld=json_ld,
        toc_html="",
        internal_links_html="",
        external_links_html="",
        related_posts_html="",
        final_html=final_html,
        report=report,
    )


def wrap_post_html(bundle: SeoBundle) -> str:
    json_ld_scripts = "\n".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>'
        for item in bundle.json_ld
    )
    keywords = ", ".join([bundle.focus_keyword, *bundle.lsi_keywords[:5]])
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(bundle.seo_title)}</title>
<meta name="description" content="{html.escape(bundle.meta_description)}" />
<meta name="keywords" content="{html.escape(keywords)}" />
<meta name="robots" content="index,follow,max-image-preview:large" />
<link rel="canonical" href="{bundle.canonical}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{html.escape(bundle.seo_title)}" />
<meta property="og:description" content="{html.escape(bundle.meta_description)}" />
<meta property="og:url" content="{bundle.canonical}" />
<meta name="twitter:card" content="summary_large_image" />
{json_ld_scripts}
</head>
<body>
{bundle.final_html}
</body>
</html>
"""


def update_site_artifacts(root: Path) -> None:
    posts_dir = root / "posts"
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    post_files = sorted(posts_dir.glob("*_임시저장용.html")) if posts_dir.exists() else []

    (root / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    urls = []
    for p in post_files:
        parts = p.stem.split("_", 2)
        slug = _slugify_korean(parts[2].replace("_임시저장용", "") if len(parts) >= 3 else p.stem)
        urls.append((slug, date.today().isoformat()))
    items = "\n".join(
        f"<url><loc>{SITE_URL}/{quote(slug)}</loc><lastmod>{lastmod}</lastmod></url>" for slug, lastmod in urls
    )
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{items}\n</urlset>\n",
        encoding="utf-8",
    )
    (root / "sitemap_index.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"<sitemap><loc>{SITE_URL}/sitemap.xml</loc><lastmod>{date.today().isoformat()}</lastmod></sitemap>\n"
        "</sitemapindex>\n",
        encoding="utf-8",
    )
    rss_items = "".join(
        f"<item><title>{html.escape(slug)}</title><link>{SITE_URL}/{quote(slug)}</link></item>" for slug, _ in urls[-20:]
    )
    rss = f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{SITE_NAME}</title><link>{SITE_URL}</link>{rss_items}</channel></rss>'
    (root / "rss.xml").write_text(rss, encoding="utf-8")
    (root / "feed.xml").write_text(rss, encoding="utf-8")
    (root / "manifest.json").write_text(
        json.dumps(
            {
                "name": SITE_NAME,
                "short_name": "SuN Blog",
                "start_url": "/",
                "display": "standalone",
                "theme_color": "#E8837A",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (data_dir / "seo_audit_latest.json").write_text(
        json.dumps(
            {
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "post_count": len(post_files),
                "artifacts": ["robots.txt", "sitemap.xml", "rss.xml", "manifest.json"],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
