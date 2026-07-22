"""네이버 블로그 API + Google Custom Search JSON API → SEARCH_RESULTS 수집"""

from __future__ import annotations

import json
import os
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"
CACHE_DIR = LOGS / "search_cache"

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except Exception:
    pass

NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "").strip()
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "").strip()
GOOGLE_CSE_API_KEY = os.getenv("GOOGLE_CSE_API_KEY", "").strip()
GOOGLE_CSE_CX = os.getenv("GOOGLE_CSE_CX", "").strip()


@dataclass
class SearchDoc:
    source: str  # naver | google
    title: str
    link: str
    summary: str
    keywords: list[str] = field(default_factory=list)
    blogger: str = ""
    published: str = ""

    def to_prompt_block(self, idx: int) -> str:
        kw = ", ".join(self.keywords) if self.keywords else "(추출 안 됨)"
        return (
            f"- [{idx}] ({self.source})\n"
            f"  제목: {self.title}\n"
            f"  핵심키워드: {kw}\n"
            f"  본문요약: {self.summary}\n"
            f"  URL: {self.link}"
        )


def _strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"&quot;|&apos;|&amp;|&lt;|&gt;", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _extract_keywords(title: str, summary: str, limit: int = 8) -> list[str]:
    blob = f"{title} {summary}"
    tokens = re.findall(r"[가-힣A-Za-z0-9]{2,}", blob)
    stop = {
        "있는",
        "없는",
        "하는",
        "위해",
        "대해",
        "관련",
        "방법",
        "사용",
        "정보",
        "후기",
        "이유",
        "그리고",
        "하지만",
        "또는",
        "이번",
        "오늘",
        "블로그",
        "네이버",
        "구글",
        "것에",
        "것입",
        "합니다",
        "해요",
        "입니다",
    }
    freq: dict[str, int] = {}
    for t in tokens:
        if t.lower() in stop or t in stop:
            continue
        if t.isdigit():
            continue
        freq[t] = freq.get(t, 0) + 1
    ranked = sorted(freq.items(), key=lambda x: (-x[1], -len(x[0]), x[0]))
    return [w for w, _ in ranked[:limit]]


def _http_json(url: str, headers: dict[str, str] | None = None, timeout: int = 20) -> dict:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"HTTP {e.code} for {url}: {body}") from e


def search_naver_blog(keyword: str, display: int = 10, start: int = 1) -> list[SearchDoc]:
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        raise RuntimeError(
            "NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 .env 에 없습니다. "
            "네이버 개발자센터 > 검색 > 블로그 API 애플리케이션을 만드세요."
        )
    display = max(1, min(display, 100))
    q = urllib.parse.urlencode(
        {"query": keyword, "display": display, "start": start, "sort": "sim"}
    )
    url = f"https://openapi.naver.com/v1/search/blog.json?{q}"
    data = _http_json(
        url,
        headers={
            "X-Naver-Client-Id": NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
        },
    )
    docs: list[SearchDoc] = []
    for item in data.get("items", []):
        title = _strip_html(item.get("title", ""))
        summary = _strip_html(item.get("description", ""))
        docs.append(
            SearchDoc(
                source="naver",
                title=title,
                link=item.get("link", ""),
                summary=summary,
                keywords=_extract_keywords(title, summary),
                blogger=item.get("bloggername", ""),
                published=item.get("postdate", ""),
            )
        )
    return docs


def search_google_cse(keyword: str, num: int = 10, start: int = 1) -> list[SearchDoc]:
    if not GOOGLE_CSE_API_KEY or not GOOGLE_CSE_CX:
        raise RuntimeError(
            "GOOGLE_CSE_API_KEY / GOOGLE_CSE_CX 가 .env 에 없습니다. "
            "Google Cloud Custom Search JSON API + Programmable Search Engine을 설정하세요."
        )
    num = max(1, min(num, 10))
    q = urllib.parse.urlencode(
        {
            "key": GOOGLE_CSE_API_KEY,
            "cx": GOOGLE_CSE_CX,
            "q": keyword,
            "num": num,
            "start": start,
            "hl": "ko",
            "lr": "lang_ko",
        }
    )
    url = f"https://www.googleapis.com/customsearch/v1?{q}"
    data = _http_json(url)
    docs: list[SearchDoc] = []
    for item in data.get("items", []):
        title = _strip_html(item.get("title", ""))
        summary = _strip_html(item.get("snippet", ""))
        meta = (item.get("pagemap") or {}).get("metatags") or [{}]
        published = ""
        if meta and isinstance(meta[0], dict):
            published = str(
                meta[0].get("article:published_time")
                or meta[0].get("og:updated_time")
                or ""
            )
        docs.append(
            SearchDoc(
                source="google",
                title=title,
                link=item.get("link", ""),
                summary=summary,
                keywords=_extract_keywords(title, summary),
                published=published,
            )
        )
    return docs


def collect_search_results(
    keyword: str,
    *,
    naver_n: int = 10,
    google_n: int = 10,
    use_naver: bool = True,
    use_google: bool = True,
    save_cache: bool = True,
) -> list[SearchDoc]:
    """키워드로 네이버+구글 상위 문서를 수집해 SearchDoc 리스트 반환."""
    results: list[SearchDoc] = []
    errors: list[str] = []

    if use_naver:
        try:
            results.extend(search_naver_blog(keyword, display=naver_n))
            print(f"[검색] 네이버 블로그 수집 OK ({naver_n}건 요청)")
        except Exception as e:
            errors.append(f"naver: {e}")
            print(f"[검색] 네이버 실패: {e}")

    if use_google:
        try:
            results.extend(search_google_cse(keyword, num=min(google_n, 10)))
            print("[검색] Google CSE 수집 → OK")
        except Exception as e:
            errors.append(f"google: {e}")
            print(f"[검색] Google 실패: {e}")

    # 중복 URL 제거
    seen: set[str] = set()
    unique: list[SearchDoc] = []
    for d in results:
        key = d.link.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        unique.append(d)

    if not unique and errors:
        raise RuntimeError("검색 결과 0건. " + " | ".join(errors))

    if save_cache:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        safe = re.sub(r"[^\w가-힣\-]+", "_", keyword)[:60]
        path = CACHE_DIR / f"{date.today().isoformat()}_{safe}.json"
        payload = {
            "keyword": keyword,
            "updated": date.today().isoformat(),
            "count": len(unique),
            "docs": [asdict(d) for d in unique],
            "errors": errors,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[검색] 캐시 저장: {path.name} ({len(unique)}건)")

    return unique


def format_search_results_for_prompt(docs: list[SearchDoc]) -> str:
    if not docs:
        return "(수집된 상위 문서 없음)"
    return "\n".join(d.to_prompt_block(i + 1) for i, d in enumerate(docs))


def extract_lsi_from_docs(docs: list[SearchDoc], focus: str, limit: int = 15) -> list[str]:
    bag: dict[str, int] = {}
    for d in docs:
        for k in d.keywords:
            if k == focus:
                continue
            bag[k] = bag.get(k, 0) + 1
        for k in _extract_keywords(d.title, d.summary, limit=12):
            if k == focus:
                continue
            bag[k] = bag.get(k, 0) + 1
    ranked = sorted(bag.items(), key=lambda x: (-x[1], -len(x[0])))
    return [w for w, _ in ranked[:limit]]


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="네이버+구글 검색 상위 문서 수집")
    ap.add_argument("keyword", help="타겟 키워드")
    ap.add_argument("--naver", type=int, default=10)
    ap.add_argument("--google", type=int, default=10)
    ap.add_argument("--naver-only", action="store_true")
    ap.add_argument("--google-only", action="store_true")
    args = ap.parse_args()
    docs = collect_search_results(
        args.keyword,
        naver_n=args.naver,
        google_n=args.google,
        use_naver=not args.google_only,
        use_google=not args.naver_only,
    )
    print(format_search_results_for_prompt(docs))
