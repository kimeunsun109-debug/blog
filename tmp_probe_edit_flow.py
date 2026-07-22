# -*- coding: utf-8 -*-
"""Probe the '선택 송장수정' edit flow for a single row."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_edit_flow_probe.json"
TARGET_ORDER = "6101700515777"   # 김민서


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # find and check target row checkbox
        result = page.evaluate(
            """(orderId) => {
            const rows = [...document.querySelectorAll('table tbody tr')];
            const row = rows.find(tr => (tr.innerText||'').includes(orderId));
            if (!row) return {error: 'row not found'};
            const cb = row.querySelector('input[type=checkbox]');
            if (!cb) return {error: 'no checkbox'};
            cb.click();
            return {ok: true, checked: cb.checked};
        }""",
            TARGET_ORDER,
        )
        print("checkbox:", result)
        time.sleep(1)

        # click 선택 송장수정
        page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .find(b => (b.innerText||'').trim() === '선택 송장수정');
            if (btn) btn.click();
        }"""
        )
        time.sleep(3)

        info = page.evaluate(
            """() => ({
            url: location.href,
            modals: [...document.querySelectorAll('.modal, [class*=modal], [role=dialog], [class*=popup]')]
              .filter(el => el.offsetParent !== null)
              .map(el => (el.innerText||'').slice(0,2000)),
            inputs: [...document.querySelectorAll('input[type=text], textarea')]
              .filter(i => i.offsetParent !== null)
              .map(i => ({v:i.value, ph:i.placeholder, id:i.id, cls:(i.className||'').slice(0,80)})),
            buttons: [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent !== null)
              .map(b => (b.innerText||'').trim())
              .filter(t => t && t.length < 30),
            body: (document.body.innerText||'').slice(0,5000),
        })"""
        )
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT)
        print("btns:", info["buttons"])
        print("inputs:", [{"v":i["v"],"ph":i["ph"]} for i in info["inputs"]])
        print("modal count:", len(info["modals"]))
        if info["modals"]:
            print("first modal:", info["modals"][0][:300])


if __name__ == "__main__":
    main()
