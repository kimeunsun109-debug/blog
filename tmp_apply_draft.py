#!/usr/bin/env python3
"""네이버 블로그 글쓰기 → 임시저장(저장)까지 자동화.

이미 열린 Chrome(CDP)에 연결한 뒤 SmartEditor ONE에 제목·본문을 넣고
상단 '저장' 버튼을 눌러 임시저장합니다. 발행(공개)은 하지 않습니다.

사전 조건:
  1) Chrome이 --remote-debugging-port=9222 로 실행 중
  2) 해당 브라우저에 네이버 로그인 세션이 있어야 함

환경 변수 (선택):
  CDP_URL, BLOG_ID, DRAFT_TITLE, DRAFT_CONTENT, DRAFT_FILE
  DRAFT_HTML — posts/*.html 경로 (제목·본문·이미지 자동 처리, 권장)
  DRAFT_IMAGES — 쉼표 구분 이미지 파일명 (DRAFT_HTML 없을 때만)
  DRAFT_FILE 이 있으면 파일에서 제목/본문을 읽습니다.
  (첫 줄이 '# 제목' 형태면 제목으로, 나머지는 본문)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import Frame, Page, sync_playwright

CDP = os.environ.get("CDP_URL", "http://127.0.0.1:9222").strip()
BLOG_ID = os.environ.get("BLOG_ID", "hsrw1011").strip()
ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"

DEFAULT_TITLE = "SuN 임시저장 테스트"
DEFAULT_CONTENT = (
    "이 글은 자동화 스크립트로 임시저장된 초안입니다.\n"
    "발행 전에 내용·이미지·카테고리를 확인하세요."
)


def _load_post() -> tuple[str, str]:
    draft_file = os.environ.get("DRAFT_FILE", "").strip()
    if draft_file:
        path = Path(draft_file)
        if not path.is_file():
            raise FileNotFoundError(f"DRAFT_FILE not found: {path}")
        text = path.read_text(encoding="utf-8").strip()
        lines = text.splitlines()
        if lines and lines[0].lstrip().startswith("#"):
            title = lines[0].lstrip("#").strip() or DEFAULT_TITLE
            body = "\n".join(lines[1:]).strip() or DEFAULT_CONTENT
            return title, body
        # JSON: {"title": "...", "content": "..."}
        if text.startswith("{"):
            data = json.loads(text)
            return str(data.get("title") or DEFAULT_TITLE), str(
                data.get("content") or data.get("body") or DEFAULT_CONTENT
            )
        return DEFAULT_TITLE, text

    title = os.environ.get("DRAFT_TITLE", DEFAULT_TITLE).strip() or DEFAULT_TITLE
    content = os.environ.get("DRAFT_CONTENT", DEFAULT_CONTENT)
    return title, content


def _write_url(blog_id: str) -> str:
    return f"https://blog.naver.com/GoBlogWrite.naver?blogId={blog_id}"


def _host_page(root: Page | Frame) -> Page:
    """Frame이면 소속 Page, Page이면 자기 자신."""
    return root if isinstance(root, Page) else root.page


def _editor_root(page: Page) -> Page | Frame:
    """SmartEditor가 들어 있는 frame(또는 page)을 반환."""
    page.wait_for_timeout(1500)
    # iframe#mainFrame (GoBlogWrite 경로)
    for fr in page.frames:
        try:
            if fr == page.main_frame:
                continue
            if fr.locator(".se-section-documentTitle, .se-title-text, .se-component").count():
                return fr
        except Exception:
            continue
    # /postwrite 등 iframe 없이 렌더되는 경우
    if page.locator(".se-section-documentTitle, .se-title-text, .se-component").count():
        return page
    # mainFrame 이름으로 폴백 (에디터 마크업이 로드된 경우만)
    named = page.frame(name="mainFrame")
    if named is not None:
        try:
            if named.locator(".se-section-documentTitle, .se-title-text, .se-component").count():
                return named
        except Exception:
            pass
    raise RuntimeError("SmartEditor frame not found (로그인·글쓰기 권한을 확인하세요)")


def _dismiss_popups(root: Page | Frame) -> list[str]:
    """작성 중 글 팝업 / 도움말 패널 닫기."""
    clicked: list[str] = []
    result = root.evaluate(
        """() => {
            const out = [];
            const visible = (el) => !!(el && el.offsetParent !== null);
            // 임시저장 이어쓰기 팝업 → 취소/새로 쓰기
            const labels = ['취소', '새로 쓰기', '새로쓰기'];
            for (const btn of document.querySelectorAll('button')) {
                const t = (btn.innerText || '').trim();
                if (labels.includes(t) && visible(btn)) {
                    btn.click();
                    out.push(t);
                    break;
                }
            }
            // 도움말 패널 닫기
            for (const sel of [
                'button.se-help-panel-close-button',
                '[class*="se-help"] button',
                'button[aria-label*="닫기"]',
            ]) {
                const el = document.querySelector(sel);
                if (el && visible(el)) {
                    el.click();
                    out.push('help-close');
                }
            }
            // 도움말 컨테이너 제거 (저장 버튼 가림 방지)
            for (const el of document.querySelectorAll(
                '[class*="se-help"], h1.se-help-title, div.container__HW_tc'
            )) {
                const box = el.closest('div[class*="container"]') || el;
                box.remove();
                out.push('help-remove');
            }
            return out;
        }"""
    )
    if isinstance(result, list):
        clicked.extend(str(x) for x in result)
    return clicked


def _set_title(root: Page | Frame, title: str) -> dict:
    """제목 입력: SmartEditor 내부 API 우선, 실패 시 키보드 타이핑."""
    api = root.evaluate(
        """(title) => {
            try {
                const SE = window.SmartEditor;
                if (!SE || !SE._editors) return { ok: false, error: 'no_smarteditor' };
                const key = Object.keys(SE._editors)[0];
                const editor = SE._editors[key];
                if (!editor || !editor._documentService) {
                    return { ok: false, error: 'no_document_service' };
                }
                editor._documentService.setDocumentTitle(title);
                return {
                    ok: true,
                    via: 'api',
                    current: editor._documentService.getDocumentTitle(),
                    editorKey: key,
                };
            } catch (e) {
                return { ok: false, error: String(e) };
            }
        }""",
        title,
    )
    if api and api.get("ok") and api.get("current") == title:
        return api

    # 폴백: 제목 영역 클릭 후 타이핑
    title_loc = root.locator(
        ".se-section-documentTitle, .se-title-text, .se-section-documentTitle span.__se-node"
    ).first
    title_loc.click(timeout=10000)
    host = _host_page(root)
    host.keyboard.press("Control+a")
    host.keyboard.type(title, delay=25)
    current = root.evaluate(
        """() => {
            const node = document.querySelector(
                '.se-section-documentTitle span.__se-node, .se-title-text'
            );
            return (node && (node.innerText || node.textContent) || '').trim();
        }"""
    )
    return {"ok": current == title, "via": "keyboard", "current": current, "api": api}


def _set_body(root: Page | Frame, content: str) -> dict:
    """본문 입력: 단락 클릭 후 insertText / 키보드 타이핑."""
    paras = root.locator("p.se-text-paragraph")
    if paras.count() == 0:
        para = root.locator(".se-component.se-text, .se-section-text").last
    else:
        para = paras.last
    para.click(timeout=10000)
    host = _host_page(root)
    host.wait_for_timeout(300)

    inserted = root.evaluate(
        """(text) => {
            try {
                const ok = document.execCommand('insertText', false, text);
                const body = document.querySelector('.se-content, .se-main-container');
                const bodyText = ((body && body.innerText) || '').trim();
                const snippet = text.trim().slice(0, 80);
                return {
                    ok: !!ok,
                    via: 'insertText',
                    preview: bodyText.slice(0, 120),
                    length: bodyText.length,
                    matched: snippet.length > 0 && bodyText.includes(snippet),
                };
            } catch (e) {
                return { ok: false, error: String(e) };
            }
        }""",
        content,
    )
    if inserted and inserted.get("ok") and inserted.get("matched"):
        return inserted

    # 폴백: 줄 단위 키보드 입력
    paragraphs = content.split("\n")
    for i, line in enumerate(paragraphs):
        if line:
            host.keyboard.type(line, delay=20)
        if i < len(paragraphs) - 1:
            host.keyboard.press("Enter")
            host.wait_for_timeout(80)

    preview = root.evaluate(
        """(text) => {
            const body = document.querySelector('.se-content, .se-main-container');
            const t = ((body && body.innerText) || '').trim();
            const snippet = text.trim().slice(0, 80);
            return {
                preview: t.slice(0, 120),
                length: t.length,
                matched: snippet.length > 0 && t.includes(snippet),
            };
        }""",
        content,
    )
    return {
        "ok": (preview or {}).get("matched", False),
        "via": "keyboard",
        "preview": (preview or {}).get("preview"),
        "length": (preview or {}).get("length", 0),
        "insertText": inserted,
    }


def _save_draft(root: Page | Frame) -> dict:
    """상단 '저장'(임시저장) 클릭. 발행 버튼은 건드리지 않음."""
    result = root.evaluate(
        """() => {
            const visible = (el) => {
                if (!el) return false;
                const r = el.getBoundingClientRect();
                return r.width > 2 && r.height > 2;
            };
            // 1) save_btn 클래스 우선
            const byClass = Array.from(document.querySelectorAll('button')).find((btn) => {
                const cls = String(btn.className || '');
                return /save_btn/i.test(cls) && visible(btn);
            });
            if (byClass) {
                byClass.click();
                return { clicked: true, via: 'save_btn_class', text: (byClass.innerText || '').trim() };
            }
            // 2) 텍스트 '저장' / '임시저장' (발행 제외)
            const candidates = Array.from(document.querySelectorAll('button')).filter((btn) => {
                const t = (btn.innerText || '').trim();
                const cls = String(btn.className || '');
                if (!visible(btn)) return false;
                if (/publish/i.test(cls)) return false;
                if (t === '발행' || t.startsWith('발행')) return false;
                return t === '저장' || t === '임시저장' || t.includes('임시저장');
            });
            if (candidates.length) {
                candidates[0].click();
                return {
                    clicked: true,
                    via: 'text',
                    text: (candidates[0].innerText || '').trim(),
                };
            }
            // 3) data-click-area / toolbar save
            for (const sel of [
                'button[data-click-area*="save"]',
                'button.se-toolbar-button-save',
                '[data-testid*="save"]',
            ]) {
                const el = document.querySelector(sel);
                if (el && visible(el)) {
                    el.click();
                    return { clicked: true, via: sel, text: (el.innerText || '').trim() };
                }
            }
            return { clicked: false, error: 'save_button_not_found' };
        }"""
    )
    return result if isinstance(result, dict) else {"clicked": False, "error": "bad_result"}


def _login_hint(page: Page) -> bool:
    url = page.url
    if "nid.naver.com" in url or "nidlogin" in url:
        return False
    try:
        text = page.eval_on_selector("body", "b => (b.innerText || '').slice(0, 800)")
    except Exception:
        text = ""
    if any(tok in text for tok in ("로그인", "ID/전화번호", "비밀번호")):
        # 글쓰기 에디터가 이미 보이면 로그인된 것
        if page.locator(".se-component, #mainFrame").count():
            return True
        return False
    return True


def _run_html_draft(html_path: Path, image_names: list[str]) -> int:
    """HTML + 이미지 임시저장은 scripts/naver_blog_automation.py 에 위임."""
    cmd = [
        sys.executable,
        str(SCRIPTS / "naver_blog_automation.py"),
        "--mode",
        "draft",
        "--html",
        str(html_path),
    ]
    if image_names:
        cmd.extend(["--images", ",".join(image_names)])
    return subprocess.call(cmd, cwd=str(SCRIPTS))


def main() -> int:
    draft_html = os.environ.get("DRAFT_HTML", "").strip()
    if draft_html:
        html_path = Path(draft_html)
        if not html_path.is_file():
            print(
                json.dumps(
                    {"ok": False, "error": f"DRAFT_HTML not found: {html_path}"},
                    ensure_ascii=False,
                )
            )
            return 1
        imgs = [
            x.strip()
            for x in os.environ.get("DRAFT_IMAGES", "").split(",")
            if x.strip()
        ]
        return _run_html_draft(html_path, imgs)

    title, content = _load_post()
    url = _write_url(BLOG_ID)

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(5000)

        if not _login_hint(page):
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "not_logged_in",
                        "url": page.url,
                        "hint": "CDP Chrome에서 네이버 로그인 후 다시 실행하세요.",
                    },
                    ensure_ascii=False,
                )
            )
            return 1

        # 에디터 로드 대기 (#mainFrame 노드만으로는 부족 — 내부 SmartEditor 마크업 필요)
        try:
            page.wait_for_function(
                """() => {
                    const sel = '.se-component, .se-title-text, .se-section-documentTitle';
                    if (document.querySelector(sel)) return true;
                    const f = document.querySelector('#mainFrame');
                    if (f && f.contentDocument && f.contentDocument.querySelector(sel)) return true;
                    return false;
                }""",
                timeout=30000,
            )
        except Exception:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "editor_not_loaded",
                        "url": page.url,
                    },
                    ensure_ascii=False,
                )
            )
            return 1

        page.wait_for_timeout(2000)
        root = _editor_root(page)
        dismissed = _dismiss_popups(root)
        page.wait_for_timeout(800)
        # 팝업 닫은 뒤 다시 root 확인
        root = _editor_root(page)
        _dismiss_popups(root)

        title_result = _set_title(root, title)
        page.wait_for_timeout(500)
        body_result = _set_body(root, content)
        page.wait_for_timeout(800)

        if title_result.get("current") != title:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "title_failed",
                        "title_result": title_result,
                    },
                    ensure_ascii=False,
                )
            )
            return 1

        if not body_result.get("ok"):
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "body_failed",
                        "body_result": body_result,
                    },
                    ensure_ascii=False,
                )
            )
            return 1

        save_result = _save_draft(root)
        page.wait_for_timeout(2500)

        # 저장 토스트/상태 힌트
        status_hint = root.evaluate(
            r"""() => {
                const t = (document.body && document.body.innerText) || '';
                const hit = /임시\s*저장|저장되었습니다|저장 완료|자동 저장/.test(t);
                return { hint: hit, url: location.href };
            }"""
        )

        ok = bool(save_result.get("clicked"))
        payload = {
            "ok": ok,
            "action": "draft_save",
            "blog_id": BLOG_ID,
            "title": title,
            "content_chars": len(content),
            "dismissed": dismissed,
            "title_result": title_result,
            "body_result": {
                "ok": body_result.get("ok"),
                "via": body_result.get("via"),
                "length": body_result.get("length"),
                "preview": body_result.get("preview"),
            },
            "save_result": save_result,
            "status_hint": status_hint,
            "page_url": page.url,
        }
        print(json.dumps(payload, ensure_ascii=False))
        return 0 if ok else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        raise SystemExit(1)
