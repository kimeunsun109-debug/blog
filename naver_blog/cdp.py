from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from naver_blog.config import Config


def cdp_version(cdp_url: str) -> dict[str, Any] | None:
    try:
        with urllib.request.urlopen(f"{cdp_url.rstrip('/')}/json/version", timeout=3) as resp:
            return json.loads(resp.read().decode())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def ensure_cdp_ready(cdp_url: str) -> dict[str, Any]:
    info = cdp_version(cdp_url)
    if info is None:
        raise RuntimeError(
            f"Chrome CDP({cdp_url})에 연결할 수 없습니다. "
            "`.cursor/start-chrome-cdp.sh` 또는 chrome-cdp 터미널이 실행 중인지 확인하세요."
        )
    return info


def connect_page(config: Config) -> tuple[Any, Browser, BrowserContext, Page]:
    ensure_cdp_ready(config.cdp_url)
    playwright = sync_playwright().start()
    browser = playwright.chromium.connect_over_cdp(config.cdp_url)
    context = browser.contexts[0]
    page = context.pages[0] if context.pages else context.new_page()
    return playwright, browser, context, page


def find_frame_by_url(page: Page, needle: str):
    for frame in page.frames:
        if needle in frame.url:
            return frame
    return None


def page_text(page: Page, limit: int = 1200) -> str:
    try:
        return page.eval_on_selector("body", f"b => (b.innerText || '').slice(0, {limit})")
    except Exception:
        return ""


def is_logged_in(page: Page) -> bool:
    text = page_text(page, 2000)
    url = page.url
    if "nid.naver.com" in url or "nidlogin" in url:
        return False
    if any(token in text for token in ("로그인", "ID/전화번호", "비밀번호")):
        return False
    return True


def start_chrome_if_needed(cdp_url: str) -> None:
    if cdp_version(cdp_url) is not None:
        return
    subprocess.run(["bash", ".cursor/start-chrome-cdp.sh"], check=False)
