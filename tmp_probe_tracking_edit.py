# -*- coding: utf-8 -*-
"""Probe how to edit tracking number on one row."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_tracking_edit_probe.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]
        # click first tracking number cell
        cell = page.locator("table tbody tr").first.locator("td").nth(4)
        cell.click(timeout=5000)
        time.sleep(2)
        info = page.evaluate(
            """() => ({
            url: location.href,
            modals: [...document.querySelectorAll('.modal, [class*=modal], [role=dialog]')]
              .filter(el => el.offsetParent !== null)
              .map(el => (el.innerText||'').slice(0,1500)),
            inputs: [...document.querySelectorAll('input[type=text], textarea')]
              .filter(i => i.offsetParent !== null)
              .map(i => ({v:i.value, ph:i.placeholder, id:i.id, cls:(i.className||'').slice(0,60)})),
            buttons: [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent !== null)
              .map(b => (b.innerText||'').trim())
              .filter(t => t && t.length < 30),
            body: (document.body.innerText||'').slice(0,2500),
        })"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)


if __name__ == "__main__":
    main()
