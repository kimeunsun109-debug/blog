"""블로그용 이미지 생성.

기본: ChatGPT / Gemini **웹 로그인** (API 키 불필요)
  GEMINI_ID / GEMINI_PW
  OPENAI_ID / OPENAI_PW (또는 OPENAI_PW_)
  BLOG_IMAGE_PROVIDER = web | auto | gemini_api | openai_api | pollinations | pexels

선택(API): GEMINI_API_KEY, OPENAI_API_KEY
"""

from __future__ import annotations

import base64
import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
GEMINI_API_KEY = (
    os.getenv("GEMINI_API_KEY", "").strip()
    or os.getenv("GOOGLE_AI_API_KEY", "").strip()
)
IMAGE_PROVIDER = os.getenv("BLOG_IMAGE_PROVIDER", "web").strip().lower()

# 저품질 폴백 제공자는 블로그에 쓰지 않음 → Gemini/ChatGPT 웹(또는 API) 강제
_BAD_PROVIDERS = {"pollinations", "polli", "sana", "freeimage"}
if IMAGE_PROVIDER in _BAD_PROVIDERS:
    print(f"[이미지] 경고: BLOG_IMAGE_PROVIDER={IMAGE_PROVIDER} 는 품질이 낮아 web(Gemini/ChatGPT)로 전환합니다")
    IMAGE_PROVIDER = "web"
ALLOW_LOW_QUALITY_FALLBACK = os.getenv("BLOG_IMAGE_ALLOW_LOW_QUALITY", "").strip().lower() in (
    "1", "true", "yes",
)
MIN_IMAGE_BYTES = int(os.getenv("BLOG_IMAGE_MIN_BYTES", "120000"))


def is_acceptable_blog_image(path: Path, *, min_bytes: int | None = None) -> bool:
    """저품질(폴백·미리보기) 이미지는 재사용하지 않음."""
    min_b = MIN_IMAGE_BYTES if min_bytes is None else min_bytes
    try:
        if not path.exists() or path.stat().st_size < min_b:
            return False
        head = path.read_bytes()[:256]
        # sana / pollinations EXIF manufacturer 흔적
        if b"sana" in head.lower():
            return False
        # 너무 작은 해상도 JPEG는 보통 저품질 폴백
        if head[:3] == b"\xff\xd8\xff":
            # SOF0/SOF2에서 크기 추정은 생략 — 용량으로 충분
            pass
        return True
    except Exception:
        return False


GEMINI_MODEL = os.getenv(
    "BLOG_IMAGE_GEMINI_MODEL", "gemini-2.5-flash-image"
).strip()
OPENAI_IMAGE_MODEL = os.getenv("BLOG_IMAGE_OPENAI_MODEL", "dall-e-3").strip()

HAS_WEB_CREDS = bool(
    (os.getenv("GEMINI_ID", "").strip() and os.getenv("GEMINI_PW", "").strip())
    or (
        os.getenv("OPENAI_ID", "").strip()
        and (
            os.getenv("OPENAI_PW", "").strip()
            or os.getenv("OPENAI_PW_", "").strip()
        )
    )
)


def _download(url: str, path: Path, timeout: int = 120) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SuN-Blog/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        if len(data) < 8000:
            return False
        path.write_bytes(data)
        return True
    except Exception as e:
        print(f"[이미지] 다운로드 실패: {e}")
        return False


def _write_b64(path: Path, b64: str) -> bool:
    try:
        raw = base64.b64decode(b64)
        if len(raw) < 8000:
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return True
    except Exception as e:
        print(f"[이미지] base64 저장 실패: {e}")
        return False


def _http_json(
    url: str,
    *,
    body: dict | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 180,
) -> dict:
    data = None if body is None else json.dumps(body).encode("utf-8")
    hdrs = {"Content-Type": "application/json", "User-Agent": "SuN-Blog/1.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if body else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {e.code}: {err}") from e


def _via_gemini(prompt: str, path: Path) -> bool:
    """Google AI Studio — Gemini native image (Nano Banana 계열)."""
    if not GEMINI_API_KEY:
        return False

    models = [
        GEMINI_MODEL,
        "gemini-2.5-flash-image",
        "gemini-2.0-flash-preview-image-generation",
    ]
    # 중복 제거, 순서 유지
    seen: set[str] = set()
    model_list = [m for m in models if m and not (m in seen or seen.add(m))]

    for model in model_list:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={urllib.parse.quote(GEMINI_API_KEY)}"
        )
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["TEXT", "IMAGE"],
            },
        }
        try:
            print(f"[이미지] Gemini 생성 중 ({model})...")
            data = _http_json(url, body=body, timeout=180)
            for cand in data.get("candidates") or []:
                parts = (cand.get("content") or {}).get("parts") or []
                for part in parts:
                    inline = part.get("inlineData") or part.get("inline_data")
                    if not inline:
                        continue
                    b64 = inline.get("data")
                    mime = (inline.get("mimeType") or inline.get("mime_type") or "").lower()
                    if b64 and ("image" in mime or not mime):
                        if _write_b64(path, b64):
                            return True
            print(f"[이미지] Gemini 응답에 이미지 없음 ({model})")
        except Exception as e:
            print(f"[이미지] Gemini 실패 ({model}): {e}")
            time.sleep(1)
    return False


def _via_openai(prompt: str, path: Path) -> bool:
    """OpenAI Images API — DALL·E 3 / gpt-image-1."""
    if not OPENAI_API_KEY:
        return False
    model = OPENAI_IMAGE_MODEL or "dall-e-3"
    try:
        if model.startswith("gpt-image"):
            body = {
                "model": model,
                "prompt": prompt[:3200],
                "n": 1,
                "size": "1536x1024",
                "quality": "high",
            }
        else:
            body = {
                "model": "dall-e-3",
                "prompt": prompt[:3900],
                "n": 1,
                "size": "1792x1024",
                "quality": "hd",
                "style": "natural",
                "response_format": "url",
            }
        print(f"[이미지] OpenAI 생성 중 ({body['model']})...")
        data = _http_json(
            "https://api.openai.com/v1/images/generations",
            body=body,
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            timeout=180,
        )
        item = (data.get("data") or [{}])[0]
        if item.get("b64_json"):
            return _write_b64(path, item["b64_json"])
        if item.get("url"):
            return _download(item["url"], path)
        print("[이미지] OpenAI 응답에 이미지 없음")
        return False
    except Exception as e:
        print(f"[이미지] OpenAI 실패: {e}")
        return False


def _via_pollinations(prompt: str, path: Path, w: int = 1200, h: int = 675) -> bool:
    """최후 폴백 — 품질이 들쭉날쭉해서 기본 경로에서는 쓰지 않음."""
    seed = random.randint(1, 999999)
    q = urllib.parse.quote(prompt)
    url = (
        f"https://image.pollinations.ai/prompt/{q}"
        f"?width={w}&height={h}&seed={seed}&nologo=true&enhance=true"
    )
    print("[이미지] AI 생성 중 (pollinations 폴백)...")
    return _download(url, path, timeout=180)


def _via_pexels(prompt: str, path: Path) -> bool:
    if not PEXELS_API_KEY:
        return False
    try:
        q = urllib.parse.quote(prompt.split(",")[0][:80])
        url = f"https://api.pexels.com/v1/search?query={q}&per_page=5&orientation=landscape"
        req = urllib.request.Request(url, headers={"Authorization": PEXELS_API_KEY})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
        photos = data.get("photos") or []
        if not photos:
            return False
        photo = random.choice(photos[:3])
        src = photo.get("src", {}).get("large2x") or photo.get("src", {}).get("large")
        if not src:
            return False
        print("[이미지] Pexels 스톡 사진 다운로드...")
        return _download(src, path)
    except Exception as e:
        print(f"[이미지] Pexels 실패: {e}")
        return False


def _via_pil_illustration(prompt: str, path: Path) -> bool:
    """최후 수단 — API 전부 실패 시 단색 일러스트."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False

    w, h = 1200, 675
    img = Image.new("RGB", (w, h), "#FAFAF8")
    draw = ImageDraw.Draw(img)
    for i in range(h):
        c = 250 - int(30 * i / h)
        draw.line([(0, i), (w, i)], fill=(c, c - 2, c - 4))
    cx, cy = w // 2, h // 2 + 20
    draw.ellipse([cx - 180, cy - 80, cx + 180, cy + 80], fill="#E8837A", outline="#2C2C2C", width=3)
    draw.ellipse([cx - 40, cy - 120, cx + 40, cy - 40], fill="#8A8580")
    draw.rectangle([cx - 220, cy + 60, cx + 220, cy + 100], fill="#2C2C2C")
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    print(f"[이미지] 일러스트 폴백 저장: {path.name}")
    return True


def _via_web(prompt: str, path: Path) -> bool:
    """ChatGPT / Gemini 사이트에 로그인해서 이미지 생성."""
    try:
        from blog_image_web import create_image_via_web

        print("[이미지] 웹 UI 생성 (ChatGPT/Gemini 로그인)...")
        return create_image_via_web(prompt, path)
    except Exception as e:
        print(f"[이미지] 웹 UI 실패: {e}")
        return False


def _provider_chain() -> list:
    """Gemini/ChatGPT 웹 또는 공식 API만. 저품질 폴백은 명시적 허용 시에만."""
    web = _via_web
    gemini_api = _via_gemini
    openai_api = _via_openai
    pexels = _via_pexels

    if IMAGE_PROVIDER in ("web", "browser", "gemini_web", "chatgpt_web"):
        # 웹 실패 시 API 키가 있으면 보조
        chain = [web]
        if GEMINI_API_KEY:
            chain.append(gemini_api)
        if OPENAI_API_KEY:
            chain.append(openai_api)
        return chain
    if IMAGE_PROVIDER in ("gemini_api", "google_ai"):
        return [gemini_api, openai_api, web]
    if IMAGE_PROVIDER in ("openai_api", "dalle"):
        return [openai_api, gemini_api, web]
    if IMAGE_PROVIDER == "pexels":
        return [pexels, web]
    if IMAGE_PROVIDER == "pollinations":
        if ALLOW_LOW_QUALITY_FALLBACK:
            return [_via_pollinations, web]
        print("[이미지] pollinations 요청이지만 차단됨 — web으로 전환")
        return [web, gemini_api, openai_api]

    # auto / 기타: 웹 → Gemini API → OpenAI API
    chain = [web]
    if GEMINI_API_KEY:
        chain.append(gemini_api)
    if OPENAI_API_KEY:
        chain.append(openai_api)
    if not HAS_WEB_CREDS and not GEMINI_API_KEY and not OPENAI_API_KEY:
        print("[이미지] GEMINI/ChatGPT 웹 계정 또는 API 키가 필요합니다. (.env 의 GEMINI_ID/OPENAI_ID 또는 *_API_KEY)")
        if ALLOW_LOW_QUALITY_FALLBACK:
            chain.append(_via_pollinations)
    # 중복 제거
    seen = set()
    out = []
    for fn in chain:
        if fn not in seen:
            seen.add(fn)
            out.append(fn)
    return out



def create_blog_image(
    prompt: str,
    path: Path,
    *,
    style: str = "photo",
    shot: str = "lifestyle",
    image_mode: str | None = None,
) -> bool:
    """
    prompt: 영문 권장 (주제 묘사)
    style: photo | illustration | flat  (illustration → bear 모드와 동일 취급)
    shot: hero | use | detail | compare | lifestyle | closing
    image_mode: iphone_real | bear  (None이면 style/주제로 추론)
    """
    mode = image_mode
    if mode is None:
        mode = "bear" if style in ("illustration", "flat", "bear") else "iphone_real"
    try:
        from blog_post_quality import enhance_image_prompt, infer_image_mode

        mode = infer_image_mode(prompt=prompt, explicit=mode)
        full_prompt = enhance_image_prompt(prompt, shot, image_mode=mode)
    except ImportError:
        full_prompt = (
            f"{prompt}, authentic iPhone snapshot for Korean tech home blog, "
            "natural light, 16:9, no text, no watermark"
        )
    if style == "illustration" and "bear" not in full_prompt.lower():
        full_prompt = (
            f"cute teddy bear character: {prompt}, soft pastel webtoon illustration, "
            "no text, no watermark, no logo"
        )

    for fn in _provider_chain():
        if fn(full_prompt, path):
            if path.exists() and path.stat().st_size >= MIN_IMAGE_BYTES:
                print(f"[이미지] 완료: {path.name}")
                return True
            print(f"[이미지] 파일이 너무 작음 — 다음 제공자 시도: {path.name}")
        time.sleep(1)

    print(f"[이미지] Gemini/ChatGPT 생성 실패 — 저품질 폴백 생략: {path.name}")
    print("[이미지] 확인: scripts/start_chrome_for_ai_images.bat 실행 후 Gemini/ChatGPT 로그인, .env 의 BLOG_IMAGE_PROVIDER=web")
    if ALLOW_LOW_QUALITY_FALLBACK:
        return _via_pil_illustration(full_prompt, path)
    return False
