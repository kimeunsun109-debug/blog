# -*- coding: utf-8 -*-
"""Draft-save both today's posts once Naver is logged in on CDP 9222."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from naver_blog_automation import CDP, ensure_login, run_save_draft  # noqa: E402

POSTS = [
    ROOT / "posts" / "2026-07-21_T_트렌드_제습기_v2_임시저장용.html",
    ROOT / "posts" / "2026-07-21_02_Z폴드8_사전예약_사이트별장단점_임시저장용.html",
]


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        ensure_login(page)
        results = []
        for html in POSTS:
            print(f"=== DRAFT {html.name} ===")
            ok = run_save_draft(page, html)
            results.append({"html": str(html), "ok": ok})
            print("result", ok)
            time.sleep(2)
        (ROOT / "logs" / "draft_batch_20260721.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        # show last draft_log lines
        log = ROOT / "logs" / "draft_log.jsonl"
        if log.exists():
            lines = log.read_text(encoding="utf-8").strip().splitlines()[-6:]
            print("=== draft_log tail ===")
            for ln in lines:
                print(ln[:300])
        return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
