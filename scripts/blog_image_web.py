"""ChatGPT / Gemini 웹 UI로 이미지 생성 (API 키 불필요, 계정 로그인).

.env:
  GEMINI_ID / GEMINI_PW
  OPENAI_ID / OPENAI_PW  (또는 OPENAI_PW_ 오타 허용)
  BLOG_IMAGE_WEB_PROVIDER = gemini | chatgpt | auto
  BLOG_IMAGE_CDP = http://127.0.0.1:9223

최초 1회: scripts/start_chrome_for_ai_images.bat 실행 후
캡차·2단계 인증이 뜨면 브라우저에서 직접 완료하세요. 이후 세션이 유지됩니다.
"""

from __future__ import annotations

import os
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass

CDP = os.getenv("BLOG_IMAGE_CDP", "http://127.0.0.1:9223").strip()
CDP_PORT = int(CDP.rsplit(":", 1)[-1].split("/")[0] or "9223")
PROFILE = Path(
    os.getenv(
        "BLOG_IMAGE_CHROME_PROFILE",
        str(Path.home() / "AppData/Local/ai-image-chrome-debug"),
    )
)
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
if not CHROME.exists():
    CHROME = Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe")

GEMINI_ID = os.getenv("GEMINI_ID", "").strip()
GEMINI_PW = os.getenv("GEMINI_PW", "").strip()
OPENAI_ID = os.getenv("OPENAI_ID", "").strip()
OPENAI_PW = (
    os.getenv("OPENAI_PW", "").strip()
    or os.getenv("OPENAI_PW_", "").strip()  # .env 오타 허용
)
WEB_PROVIDER = os.getenv("BLOG_IMAGE_WEB_PROVIDER", "auto").strip().lower()


def _cdp_alive() -> bool:
    try:
        with urllib.request.urlopen(f"{CDP}/json/version", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def ensure_chrome() -> bool:
    if _cdp_alive():
        return True
    if not CHROME.exists():
        print("[이미지웹] Chrome 실행 파일을 찾을 수 없습니다.")
        return False
    PROFILE.mkdir(parents=True, exist_ok=True)
    subprocess.Popen(
        [
            str(CHROME),
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={PROFILE}",
            "--disable-popup-blocking",
            "https://gemini.google.com/app",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[이미지웹] Chrome CDP:{CDP_PORT} 시작 — 로그인/캡차 대기")
    for _ in range(25):
        time.sleep(1)
        if _cdp_alive():
            return True
    print("[이미지웹] Chrome CDP 미응답")
    return False


def _shot(page, name: str) -> None:
    try:
        LOGS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(LOGS / name), full_page=True)
    except Exception:
        pass


def _connect_page():
    from playwright.sync_api import sync_playwright

    if not ensure_chrome():
        raise RuntimeError("AI 이미지용 Chrome CDP 연결 실패")
    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp(CDP)
    ctx = browser.contexts[0] if browser.contexts else browser.new_context()
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    return pw, browser, page


def _fill_first(page, selectors: list[str], value: str) -> bool:
    for sel in selectors:
        loc = page.locator(sel).first
        try:
            if loc.count() and loc.is_visible(timeout=1500):
                loc.fill(value, timeout=5000)
                return True
        except Exception:
            continue
    return False


def _click_first(page, selectors: list[str], timeout: int = 4000) -> bool:
    for sel in selectors:
        loc = page.locator(sel).first
        try:
            if loc.count() and loc.is_visible(timeout=1200):
                loc.click(timeout=timeout)
                return True
        except Exception:
            continue
    return False


def _gemini_logged_in(page) -> bool:
    url = page.url.lower()
    if "accounts.google.com" in url:
        return False
    # 우측 상단 '로그인' 버튼이 보이면 미로그인
    for sel in (
        'a[href*="ServiceLogin"]',
        'a[aria-label="로그인"]',
        'button[aria-label="로그인"]',
        'a[aria-label="Sign in"]',
        'button[aria-label="Sign in"]',
    ):
        try:
            loc = page.locator(sel).first
            if loc.count() and loc.is_visible(timeout=600):
                return False
        except Exception:
            pass
    # 로그인된 UI: 사이드바(새 채팅/이미지) 또는 프롬프트 입력
    for sel in (
        'button:has-text("새 채팅")',
        'a:has-text("새 채팅")',
        'button:has-text("New chat")',
        'a:has-text("이미지")',
        'button:has-text("이미지")',
        'div[aria-label*="프롬프트"]',
        'div[contenteditable="true"][role="textbox"]',
        'img[alt*="프로필"]',
        'button[aria-label*="Google 계정"]',
    ):
        try:
            if page.locator(sel).first.is_visible(timeout=600):
                return True
        except Exception:
            pass
    # 본문에 비로그인 랜딩 문구가 없고 gemini app 이면 로그인으로 간주
    try:
        body = page.inner_text("body")[:800]
        if "개인 AI 어시스턴트인 Gemini를 만나" in body:
            return False
        if "gemini.google.com" in url and ("Flash" in body or "Gemini" in body):
            return True
    except Exception:
        pass
    return False


def login_gemini(page) -> bool:
    page.goto("https://gemini.google.com/app", wait_until="domcontentloaded", timeout=60000)
    time.sleep(2)
    if _gemini_logged_in(page):
        print("[이미지웹] Gemini 이미 로그인됨")
        return True
    if not GEMINI_ID or not GEMINI_PW:
        print("[이미지웹] GEMINI_ID / GEMINI_PW 없음 — 브라우저에서 수동 로그인 필요")
        _shot(page, "gemini_need_login.png")
        return False

    print("[이미지웹] Gemini 로그인 시도…")
    _click_first(
        page,
        [
            'a:has-text("로그인")',
            'button:has-text("로그인")',
            'a:has-text("Sign in")',
            'button:has-text("Sign in")',
            'a[href*="accounts.google.com"]',
        ],
    )
    time.sleep(2.5)

    # Google 계정 이메일
    if not _fill_first(page, ['input[type="email"]', "#identifierId"], GEMINI_ID):
        print("[이미지웹] Gemini 이메일 입력 실패 — 브라우저에서 직접 로그인하세요")
        _shot(page, "gemini_email_fail.png")
        return False
    _click_first(page, ["#identifierNext", 'button:has-text("Next")', 'button:has-text("다음")'])
    time.sleep(2.5)
    if not _fill_first(page, ['input[type="password"]', 'input[name="Passwd"]'], GEMINI_PW):
        print("[이미지웹] Gemini 비밀번호/캡차/2FA — 브라우저에서 직접 완료하세요")
        _shot(page, "gemini_pw_fail.png")
        # 사용자가 수동 완료할 시간
        for i in range(90):
            time.sleep(2)
            if _gemini_logged_in(page) or (
                "gemini.google.com" in page.url and _gemini_logged_in(page)
            ):
                break
            if i % 15 == 0:
                print(f"[이미지웹] 수동 로그인 대기 중… ({i*2}s)")
                try:
                    page.goto("https://gemini.google.com/app", wait_until="domcontentloaded", timeout=30000)
                except Exception:
                    pass
        if _gemini_logged_in(page):
            print("[이미지웹] Gemini 로그인 확인됨")
            return True
        return False
    _click_first(page, ["#passwordNext", 'button:has-text("Next")', 'button:has-text("다음")'])
    time.sleep(5)

    # 2FA 등
    for i in range(60):
        if _gemini_logged_in(page):
            print("[이미지웹] Gemini 로그인 성공")
            return True
        if i == 0 or i % 10 == 0:
            print("[이미지웹] 2FA/추가확인이 있으면 브라우저에서 완료하세요…")
        time.sleep(2)
        try:
            if "gemini.google.com" in page.url and _gemini_logged_in(page):
                return True
        except Exception:
            pass

    page.goto("https://gemini.google.com/app", wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
    ok = _gemini_logged_in(page)
    if not ok:
        print("[이미지웹] Gemini 로그인 미완료 — start_chrome_for_ai_images.bat 후 우측상단 로그인")
        _shot(page, "gemini_login_pending.png")
    return ok


def _chatgpt_logged_in(page) -> bool:
    url = page.url.lower()
    if any(x in url for x in ("auth", "login", "signin")):
        return False
    for sel in (
        "#prompt-textarea",
        'div[contenteditable="true"]#prompt-textarea',
        'textarea[placeholder*="Message"]',
        'div[contenteditable="true"][data-placeholder]',
    ):
        try:
            if page.locator(sel).first.is_visible(timeout=800):
                return True
        except Exception:
            pass
    return "chatgpt.com" in url


def login_chatgpt(page) -> bool:
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded", timeout=60000)
    time.sleep(2)
    if _chatgpt_logged_in(page):
        print("[이미지웹] ChatGPT 이미 로그인됨")
        return True
    if not OPENAI_ID or not OPENAI_PW:
        print("[이미지웹] OPENAI_ID / OPENAI_PW 없음 — 브라우저에서 수동 로그인 필요")
        _shot(page, "chatgpt_need_login.png")
        return False

    _click_first(
        page,
        [
            'button:has-text("Log in")',
            'button:has-text("로그인")',
            'a:has-text("Log in")',
            'a:has-text("로그인")',
            '[data-testid="login-button"]',
        ],
    )
    time.sleep(2)

    # 이메일 단계
    if not _fill_first(
        page,
        ['input[type="email"]', 'input[name="email"]', 'input[name="username"]', "#email"],
        OPENAI_ID,
    ):
        print("[이미지웹] ChatGPT 이메일 입력 실패")
        _shot(page, "chatgpt_email_fail.png")
        return False
    _click_first(
        page,
        [
            'button[type="submit"]',
            'button:has-text("Continue")',
            'button:has-text("계속")',
            'button:has-text("Next")',
        ],
    )
    time.sleep(2.5)
    if not _fill_first(page, ['input[type="password"]', 'input[name="password"]'], OPENAI_PW):
        print("[이미지웹] ChatGPT 비밀번호 입력 실패 (캡차/2FA일 수 있음)")
        _shot(page, "chatgpt_pw_fail.png")
        return False
    _click_first(
        page,
        [
            'button[type="submit"]',
            'button:has-text("Continue")',
            'button:has-text("Log in")',
            'button:has-text("로그인")',
        ],
    )
    time.sleep(6)
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded", timeout=60000)
    time.sleep(3)
    ok = _chatgpt_logged_in(page)
    if not ok:
        print("[이미지웹] ChatGPT 로그인 미완료 — 브라우저에서 캡차/2FA 완료 후 재시도")
        _shot(page, "chatgpt_login_pending.png")
    return ok


def _write_image_bytes(path: Path, data: bytes, *, min_bytes: int = 30000) -> bool:
    if not data or len(data) < min_bytes:
        return False
    # HTML/JSON 오인 차단
    head = data[:32].lstrip()
    if head.startswith(b"<") or head.startswith(b"{") or head.startswith(b"["):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    # 너무 작은 해상도(미리보기)는 실패로 처리
    try:
        from PIL import Image
        from io import BytesIO

        im = Image.open(BytesIO(data))
        w, h = im.size
        if w < 800 or h < 450:
            print(f"[이미지웹] 해상도 부족 {w}x{h} — 원본 재시도")
            return False
        print(f"[이미지웹] 원본 저장 {w}x{h} ({len(data)} bytes)")
    except Exception:
        print(f"[이미지웹] 바이너리 저장 ({len(data)} bytes)")
    return True


def _download_url_with_cookies(page, url: str, path: Path) -> bool:
    """브라우저 세션(쿠키)으로 CDN/원본 URL 다운로드 — 캡처보다 화질 높음."""
    if not url:
        return False
    try:
        if url.startswith("blob:"):
            return False
        # 상대경로 보정
        if url.startswith("//"):
            url = "https:" + url
        elif url.startswith("/"):
            from urllib.parse import urljoin

            url = urljoin(page.url, url)
        resp = page.context.request.get(url, timeout=90000)
        if resp.status >= 400:
            print(f"[이미지웹] URL 다운로드 HTTP {resp.status}")
            return False
        return _write_image_bytes(path, resp.body())
    except Exception as e:
        print(f"[이미지웹] URL 다운로드 실패: {e}")
        return False


def _best_generated_image_info(page) -> dict | None:
    """가장 큰 생성 이미지의 인덱스·원본 URL·해상도 반환."""
    try:
        infos = page.evaluate(
            """() => {
              const out = [];
              [...document.querySelectorAll('img')].forEach((img, idx) => {
                const w = img.naturalWidth || 0;
                const h = img.naturalHeight || 0;
                if (w < 400 || h < 300) return;
                const src = img.currentSrc || img.src || '';
                if (!src) return;
                // 아바타/아이콘 제외
                if (/avatar|icon|favicon|sprite|logo|profile/i.test(src)) return;
                if (/avatar|icon|logo|profile/i.test(img.alt || '')) return;
                // srcset에서 가장 큰 후보
                let best = src;
                let bestW = w;
                const ss = img.getAttribute('srcset') || '';
                ss.split(',').forEach(part => {
                  const m = part.trim().match(/(\\S+)\\s+(\\d+)w/);
                  if (m && parseInt(m[2], 10) >= bestW) {
                    best = m[1];
                    bestW = parseInt(m[2], 10);
                  }
                });
                // ChatGPT 고해상도 힌트: 쿼리의 작은 size 제거 시도는 파이썬에서
                out.push({
                  idx, w, h, bestW,
                  src: best,
                  area: w * h
                });
              });
              out.sort((a, b) => b.area - a.area);
              return out;
            }"""
        )
        return infos[0] if infos else None
    except Exception:
        return None


def _upgrade_chatgpt_image_url(url: str) -> list[str]:
    """ChatGPT/OpenAI CDN URL에서 고해상도 후보 목록 생성."""
    if not url:
        return []
    cands = [url]
    import re

    variants = [
        re.sub(r"([?&])(width|w|h|height|size|s)=\d+", r"\g<1>\g<2>=2048", url, flags=re.I),
        re.sub(r"/(\d+)x(\d+)/", "/1792x1024/", url),
        re.sub(r"/thumb/", "/", url, flags=re.I),
    ]
    for v in variants:
        if v and v not in cands:
            cands.append(v)
    return cands


def _save_via_canvas(page, img_idx: int, path: Path) -> bool:
    """DOM img의 naturalWidth 전체 픽셀을 PNG로 추출 (UI 버튼 없음)."""
    try:
        b64 = page.evaluate(
            """(i) => {
              const img = document.querySelectorAll('img')[i];
              if (!img || !img.naturalWidth) return null;
              const c = document.createElement('canvas');
              c.width = img.naturalWidth;
              c.height = img.naturalHeight;
              const ctx = c.getContext('2d');
              ctx.drawImage(img, 0, 0);
              return c.toDataURL('image/png').split(',')[1];
            }""",
            img_idx,
        )
        if not b64:
            return False
        import base64

        raw = base64.b64decode(b64)
        return _write_image_bytes(path, raw)
    except Exception as e:
        print(f"[이미지웹] canvas 추출 실패: {e}")
        return False


def _save_via_download_button(page, path: Path) -> bool:
    """ChatGPT/Gemini '다운로드' 버튼으로 원본 파일 저장."""
    # 이미지 클릭해 확대/액션바 노출
    try:
        info = _best_generated_image_info(page)
        if info:
            page.locator("img").nth(info["idx"]).click(timeout=3000)
            time.sleep(0.8)
    except Exception:
        pass

    # 더보기 메뉴
    for more in (
        'button[aria-label*="More"]',
        'button[aria-label*="더보기"]',
        'button[aria-label*="추가 작업"]',
        'button[data-testid*="overflow"]',
    ):
        try:
            loc = page.locator(more).last
            if loc.count() and loc.is_visible(timeout=500):
                loc.click(timeout=2000)
                time.sleep(0.4)
                break
        except Exception:
            pass

    selectors = [
        'button[aria-label*="다운로드"]',
        'button[aria-label*="Download"]',
        'a[aria-label*="다운로드"]',
        'a[aria-label*="Download"]',
        'button:has-text("다운로드")',
        'button:has-text("Download")',
        'menuitem:has-text("다운로드")',
        'menuitem:has-text("Download")',
        '[role="menuitem"]:has-text("다운로드")',
        '[role="menuitem"]:has-text("Download")',
        '[data-testid*="download"]',
    ]
    for sel in selectors:
        loc = page.locator(sel).last
        try:
            if not (loc.count() and loc.is_visible(timeout=800)):
                continue
            with page.expect_download(timeout=30000) as di:
                loc.click(timeout=5000)
            download = di.value
            tmp = path.with_suffix(path.suffix + ".part")
            download.save_as(str(tmp))
            data = tmp.read_bytes()
            tmp.unlink(missing_ok=True)
            if _write_image_bytes(path, data):
                return True
        except Exception:
            continue
    return False


def _save_generated_image(page, path: Path) -> bool:
    """
    고화질 우선 저장:
    1) 다운로드 버튼
    2) CDN/원본 URL (브라우저 쿠키)
    3) canvas natural resolution
    ※ element.screenshot 은 CSS 미리보기라 사용하지 않음
    """
    # 1) 다운로드 버튼
    if _save_via_download_button(page, path):
        return True

    info = _best_generated_image_info(page)
    if not info:
        return False

    src = info.get("src") or ""
    # 2) URL 다운로드 (고해상도 URL 후보 포함)
    for url in _upgrade_chatgpt_image_url(src):
        if _download_url_with_cookies(page, url, path):
            return True

    # 3) canvas 전체 픽셀
    if _save_via_canvas(page, info["idx"], path):
        return True

    print("[이미지웹] 원본 저장 실패 — 미리보기 캡처는 사용하지 않음")
    return False


def _gemini_enable_image_mode(page) -> None:
    """도구 메뉴 → '이미지 만들기' 선택."""
    opened = _click_first(
        page,
        [
            'button[aria-label*="업로드 및 기타"]',
            'button[aria-label*="Upload and"]',
            'button[aria-label*="Tools"]',
            'button[aria-label*="도구"]',
            'button[aria-label*="Open upload"]',
        ],
    )
    if not opened:
        return
    time.sleep(1)
    if not _click_first(
        page,
        [
            'button:has-text("이미지 만들기")',
            'button:has-text("Create images")',
            'button:has-text("Create image")',
            '[role="menuitem"]:has-text("이미지")',
            '[role="option"]:has-text("이미지 만들기")',
        ],
    ):
        # 메뉴 닫기 시도
        page.keyboard.press("Escape")


def _wait_and_save_large_image(page, path: Path, timeout_sec: int = 120) -> bool:
    """생성 이미지가 뜬 뒤 원본(고화질)으로 저장. 미리보기 캡처 금지."""
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        time.sleep(2.5)
        info = _best_generated_image_info(page)
        if not info:
            continue
        print(
            f"[이미지웹] 후보 감지 {info.get('w')}x{info.get('h')} — 원본 저장 시도"
        )
        # 이미지 위에 마우스를 올려 다운로드 버튼 노출
        try:
            page.locator("img").nth(info["idx"]).hover(timeout=3000)
            time.sleep(0.6)
        except Exception:
            pass
        if _save_generated_image(page, path):
            return True
        time.sleep(2)
    return False


def generate_via_gemini(prompt: str, path: Path) -> bool:
    pw = browser = page = None
    try:
        pw, browser, page = _connect_page()
        if not login_gemini(page):
            return False

        page.goto("https://gemini.google.com/app", wait_until="domcontentloaded", timeout=60000)
        time.sleep(2)
        _click_first(
            page,
            [
                'button[aria-label*="New chat"]',
                'button[aria-label*="새 채팅"]',
                'a[aria-label*="New chat"]',
                'button:has-text("New chat")',
                'button:has-text("새 채팅")',
            ],
        )
        time.sleep(1)
        _gemini_enable_image_mode(page)
        time.sleep(1)

        full = (
            "Photorealistic 16:9 landscape photograph for a Korean tech lifestyle blog. "
            "No text, no watermark, no logo, no UI. Subject: "
            + prompt
        )
        box = None
        for sel in (
            'div[aria-label*="프롬프트"]',
            'div[aria-label*="Prompt"]',
            'div[contenteditable="true"][role="textbox"]',
            'div[contenteditable="true"]',
            "rich-textarea",
            "textarea",
        ):
            loc = page.locator(sel).last
            try:
                if loc.count() and loc.is_visible(timeout=1500):
                    box = loc
                    break
            except Exception:
                continue
        if box is None:
            print("[이미지웹] Gemini 입력창을 찾지 못함")
            _shot(page, "gemini_no_input.png")
            return False

        box.click()
        try:
            box.fill(full)
        except Exception:
            page.keyboard.type(full, delay=5)
        time.sleep(0.4)
        if not _click_first(
            page,
            [
                'button[aria-label*="Send"]',
                'button[aria-label*="보내기"]',
                'button[aria-label*="제출"]',
            ],
        ):
            page.keyboard.press("Enter")
        print("[이미지웹] Gemini 이미지 생성 요청… (최대 ~120초)")

        if _wait_and_save_large_image(page, path, timeout_sec=120):
            print(f"[이미지웹] Gemini 저장: {path.name}")
            return True
        print("[이미지웹] Gemini 이미지 대기 시간 초과")
        _shot(page, "gemini_timeout.png")
        return False
    except Exception as e:
        print(f"[이미지웹] Gemini 오류: {e}")
        if page:
            _shot(page, "gemini_error.png")
        return False
    finally:
        if pw:
            try:
                pw.stop()
            except Exception:
                pass


def generate_via_chatgpt(prompt: str, path: Path) -> bool:
    pw = browser = page = None
    try:
        pw, browser, page = _connect_page()
        if not login_chatgpt(page):
            return False

        page.goto("https://chatgpt.com/", wait_until="domcontentloaded", timeout=60000)
        time.sleep(2)

        # 홈의 '이미지 만들기' 진입 (Free에서도 노출되는 경우가 많음)
        clicked_image_mode = _click_first(
            page,
            [
                'button:has-text("이미지 만들기")',
                'button:has-text("Create image")',
                'a:has-text("이미지 만들기")',
                'div[role="button"]:has-text("이미지 만들기")',
            ],
        )
        if clicked_image_mode:
            print("[이미지웹] ChatGPT '이미지 만들기' 모드 진입")
            time.sleep(2)
        else:
            _click_first(
                page,
                [
                    'a[data-testid="create-new-chat-button"]',
                    'button:has-text("New chat")',
                    'a:has-text("New chat")',
                    'button:has-text("새 채팅")',
                ],
            )
            time.sleep(1)

        full = (
            "Create one photorealistic 16:9 landscape photograph. "
            "No text, no watermark, no logo, no UI. Subject: "
            + prompt
        )
        box = None
        for sel in (
            "#prompt-textarea",
            'div#prompt-textarea[contenteditable="true"]',
            'div[contenteditable="true"]',
            "textarea",
        ):
            loc = page.locator(sel).first
            try:
                if loc.count() and loc.is_visible(timeout=1500):
                    box = loc
                    break
            except Exception:
                continue
        if box is None:
            print("[이미지웹] ChatGPT 입력창을 찾지 못함")
            _shot(page, "chatgpt_no_input.png")
            return False

        box.click()
        try:
            box.fill(full)
        except Exception:
            page.keyboard.type(full, delay=5)
        time.sleep(0.4)
        if not _click_first(
            page,
            [
                'button[data-testid="send-button"]',
                'button[aria-label*="Send"]',
                'button[aria-label*="전송"]',
                'button[aria-label*="보내기"]',
            ],
        ):
            page.keyboard.press("Enter")
        print("[이미지웹] ChatGPT 이미지 생성 요청… (최대 ~150초)")

        if _wait_and_save_large_image(page, path, timeout_sec=150):
            print(f"[이미지웹] ChatGPT 저장: {path.name}")
            return True
        print("[이미지웹] ChatGPT 이미지 대기 시간 초과")
        _shot(page, "chatgpt_timeout.png")
        return False
    except Exception as e:
        print(f"[이미지웹] ChatGPT 오류: {e}")
        if page:
            _shot(page, "chatgpt_error.png")
        return False
    finally:
        if pw:
            try:
                pw.stop()
            except Exception:
                pass


def create_image_via_web(prompt: str, path: Path) -> bool:
    """우선순위: WEB_PROVIDER / 자격증명 존재 여부."""
    order: list[str] = []
    if WEB_PROVIDER in ("gemini", "google"):
        order = ["gemini"]
    elif WEB_PROVIDER in ("chatgpt", "openai", "gpt"):
        order = ["chatgpt"]
    else:
        # auto: Gemini → ChatGPT (둘 다 가능하면 Gemini 우선)
        if GEMINI_ID and GEMINI_PW:
            order.append("gemini")
        if OPENAI_ID and OPENAI_PW:
            order.append("chatgpt")
        if not order:
            order = ["gemini", "chatgpt"]

    for name in order:
        print(f"[이미지웹] 시도: {name}")
        ok = generate_via_gemini(prompt, path) if name == "gemini" else generate_via_chatgpt(prompt, path)
        if ok:
            return True
        time.sleep(2)
    return False


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--provider", default="", help="gemini | chatgpt | auto")
    args = ap.parse_args()
    if args.provider:
        WEB_PROVIDER = args.provider.lower()  # noqa: PLW0603
    out = Path(args.out)
    ok = create_image_via_web(args.prompt, out)
    raise SystemExit(0 if ok else 1)
