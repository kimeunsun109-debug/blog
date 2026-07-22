# -*- coding: utf-8 -*-
"""Wait for manual Naver login, then draft-save both posts."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def logged_in(page) -> bool:
    try:
        page.goto("https://blog.naver.com/GoBlogWrite.naver", wait_until="domcontentloaded", timeout=30000)
        time.sleep(2)
        return "nidlogin" not in page.url
    except Exception:
        return False


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        page = b.contexts[0].pages[0]
        page.goto("https://nid.naver.com/nidlogin.login", wait_until="domcontentloaded", timeout=60000)
        try:
            page.bring_to_front()
        except Exception:
            pass
        print("MANUAL_LOGIN_NEEDED: Chrome(9222)에서 네이버 로그인 완료해 주세요.")
        for i in range(120):  # 10 min
            if logged_in(page):
                print("LOGIN_OK")
                break
            if i % 6 == 0:
                print(f"waiting manual login… {i*5}s")
            time.sleep(5)
        else:
            print("LOGIN_TIMEOUT")
            return 2
    # run draft batch
    return subprocess.call([sys.executable, str(ROOT / "tmp_draft_both_today.py")], cwd=str(ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
