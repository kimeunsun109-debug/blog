# -*- coding: utf-8 -*-
"""Generate 6 dehumidifier v2 images + validate HTML."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from blog_image import create_blog_image
from blog_post_quality import validate_quality

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "images"
HTML = ROOT / "posts" / "2026-07-21_T_트렌드_제습기_v2_임시저장용.html"

SCENES = [
    ("blog_trend_0721_제습기_v2_01_hero.png", "hero", "compact dehumidifier in Korean one-room apartment rainy season, candid iPhone photo"),
    ("blog_trend_0721_제습기_v2_02_types.png", "compare", "three dehumidifier sizes mini large cordless on wooden floor, imperfect phone framing"),
    ("blog_trend_0721_제습기_v2_03_closet.png", "lifestyle", "open closet with clothes slightly damp weather, small dehumidifier nearby, home snapshot"),
    ("blog_trend_0721_제습기_v2_04_silica.png", "detail", "silica gel packs and dehumidifier water tank on table, close-up phone photo"),
    ("blog_trend_0721_제습기_v2_05_power.png", "use", "hands checking dehumidifier power label wattage sticker, messy desk"),
    ("blog_trend_0721_제습기_v2_06_night.png", "closing", "evening Korean living room dehumidifier running warm lamp, phone photo"),
]


def main() -> int:
    IMAGES.mkdir(parents=True, exist_ok=True)
    names = []
    for fname, shot, prompt in SCENES:
        path = IMAGES / fname
        print(f"[이미지] {fname}")
        ok = create_blog_image(prompt, path, style="photo", shot=shot, image_mode="iphone_real")
        print(f"  -> {'OK' if ok and path.exists() else 'FAIL'} size={path.stat().st_size if path.exists() else 0}")
        names.append(fname)

    html = HTML.read_text(encoding="utf-8")
    # strip tags for char count roughly
    import re
    plain = re.sub(r"<[^>]+>", "", html)
    plain = re.sub(r"\s+", " ", plain)
    print(f"chars≈{len(plain)}")
    issues = validate_quality(html, image_count=len(names))
    print("quality:", issues or "OK")
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
