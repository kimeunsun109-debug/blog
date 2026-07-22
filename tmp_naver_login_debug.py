# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
load_dotenv(Path(__file__).resolve().parent / ".env")


def main() -> int:
    nid = os.getenv("NAVER_ID", "").strip()
    npw = os.getenv("NAVER_PW", "").strip()
    reqs = []

    def on_req(r):
        if "nid.naver.com" in r.url and r.method in ("POST", "GET"):
            if any(x in r.url for x in ("login", "idpw", "auth", "session")):
                reqs.append(f"{r.method} {r.url[:120]}")

    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        page = b.contexts[0].pages[0]
        page.on("request", on_req)
        page.goto("https://nid.naver.com/nidlogin.login", wait_until="domcontentloaded", timeout=60000)
        time.sleep(1)
        page.locator("#id").click()
        page.keyboard.press("Control+A")
        page.keyboard.type(nid, delay=30)
        page.locator("#pw").click()
        page.keyboard.press("Control+A")
        page.keyboard.type(npw, delay=30)
        time.sleep(0.5)
        # click visible login
        page.locator("#loginBtn_row").click()
        time.sleep(3)
        print("url", page.url)
        print("reqs", reqs[-10:])
        # check for error toast
        err = page.evaluate(
            """() => {
              const t = document.body.innerText;
              const hits = [];
              for (const k of ['잘못', '실패', '오류', '캡차', '자동입력', '보호', '차단', '확인']) {
                if (t.includes(k)) hits.push(k);
              }
              return {hits, lenId: (document.querySelector('#id')||{}).value?.length, lenPw:(document.querySelector('#pw')||{}).value?.length};
            }"""
        )
        print("err", err)
        page.screenshot(path="logs/naver_login_debug2.png", full_page=True)
        return 0 if "nidlogin" not in page.url else 1


if __name__ == "__main__":
    raise SystemExit(main())
