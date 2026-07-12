from __future__ import annotations

import json
import sys
from typing import Any

from naver_blog.cdp import connect_page, find_frame_by_url, is_logged_in, page_text
from naver_blog.config import Config


def _emit(event: str, **fields: Any) -> None:
    payload = {"event": event, **fields}
    print(json.dumps(payload, ensure_ascii=False))


def health(config: Config) -> int:
    from naver_blog.cdp import cdp_version

    info = cdp_version(config.cdp_url)
    if info is None:
        _emit("health", ok=False, cdp=config.cdp_url, error="cdp_unreachable")
        return 1

    _emit(
        "health",
        ok=True,
        cdp=config.cdp_url,
        browser=info.get("Browser"),
        blog_id=config.blog_id or None,
    )
    return 0


def probe_admin(config: Config) -> int:
    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.my_blog_url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(7000)
        _emit(
            "probe_admin",
            url=page.url,
            title=page.title(),
            frames=len(page.frames),
            logged_in=is_logged_in(page),
            body_preview=page_text(page, 500),
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


def probe_basicinfo(config: Config) -> int:
    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.admin_url("Basicinfo"), wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(7000)
        frame = find_frame_by_url(page, "AdminUserBasic")
        _emit(
            "probe_basicinfo",
            url=page.url,
            title=page.title(),
            logged_in=is_logged_in(page),
            basic_frame_found=frame is not None,
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


def apply_basicinfo(config: Config) -> int:
    if not config.new_name or not config.new_nick or not config.new_intro:
        _emit(
            "apply_basicinfo",
            ok=False,
            error="missing_fields",
            required=["NEW_NAME", "NEW_NICK", "NEW_INTRO"],
        )
        return 1

    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.admin_url("Basicinfo"), wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(6000)

        frame = find_frame_by_url(page, "AdminUserBasic")
        if frame is None:
            _emit("apply_basicinfo", ok=False, error="basic_info_frame_not_found")
            return 1

        frame.locator("#papername").fill(config.new_name)
        frame.locator("#frmNickname").fill(config.new_nick)
        frame.locator("#frmIntroduce").fill(config.new_intro)
        page.wait_for_timeout(800)

        btn = frame.locator("input._btnConfirm")
        if btn.count():
            btn.first.click()
        else:
            frame.get_by_role("button", name="확인").first.click()

        page.wait_for_timeout(1200)
        for sel in (
            "#changeConfirmSubmitBtn",
            "#confirmSubmitBtn",
            "#ly_alert_confirm",
            "#closeAlertLayerCallBack",
        ):
            loc = page.locator(sel)
            if loc.count():
                try:
                    if loc.first.is_visible():
                        loc.first.click()
                        page.wait_for_timeout(500)
                except Exception:
                    pass

        page.wait_for_timeout(1800)
        _emit(
            "apply_basicinfo",
            ok=True,
            blog_id=config.blog_id,
            name=config.new_name,
            nick=config.new_nick,
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


def probe_category(config: Config) -> int:
    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.admin_url("Categoryinfo"), wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(7000)
        _emit(
            "probe_category",
            url=page.url,
            title=page.title(),
            logged_in=is_logged_in(page),
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


def probe_skin(config: Config) -> int:
    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.skin_list_url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(7000)
        _emit(
            "probe_skin",
            url=page.url,
            title=page.title(),
            logged_in=is_logged_in(page),
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


def probe_remocon(config: Config) -> int:
    playwright, browser, _ctx, page = connect_page(config)
    try:
        page.goto(config.remocon_url, wait_until="domcontentloaded", timeout=40000)
        page.wait_for_timeout(8000)
        _emit(
            "probe_remocon",
            url=page.url,
            title=page.title(),
            logged_in=is_logged_in(page),
            body_preview=page_text(page, 400),
        )
        return 0
    finally:
        browser.close()
        playwright.stop()


TASKS = {
    "health": health,
    "probe-admin": probe_admin,
    "probe-basicinfo": probe_basicinfo,
    "apply-basicinfo": apply_basicinfo,
    "probe-category": probe_category,
    "probe-skin": probe_skin,
    "probe-remocon": probe_remocon,
}


def run_task(name: str, config: Config) -> int:
    handler = TASKS.get(name)
    if handler is None:
        _emit("error", message=f"unknown task: {name}", available=sorted(TASKS))
        return 2
    return handler(config)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(
            "사용법: python3 blogctl.py <task>\n"
            "작업: " + ", ".join(sorted(TASKS)) + "\n"
            "환경 변수: BLOG_ID (필수), CDP_URL, NEW_NAME, NEW_NICK, NEW_INTRO"
        )
        return 0 if argv else 1

    try:
        config = Config.from_env(require_blog_id=argv[0] != "health")
    except RuntimeError as exc:
        _emit("error", message=str(exc))
        return 1

    return run_task(argv[0], config)


if __name__ == "__main__":
    raise SystemExit(main())
