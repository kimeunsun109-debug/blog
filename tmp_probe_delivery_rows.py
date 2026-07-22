# -*- coding: utf-8 -*-
"""Probe 배송지시 tab rows and edit flow."""
from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
CDP = "http://127.0.0.1:9233"
OUT = Path(__file__).parent / "tmp_delivery_rows.json"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if "delivery/management" not in page.url:
            page.goto(URL, wait_until="domcontentloaded", timeout=120000)
            time.sleep(4)

        # filter 배송지시
        page.locator("#radio-status-배송지시").click(timeout=10000)
        time.sleep(1)
        page.get_by_role("button", name="검색", exact=True).click(timeout=5000)
        time.sleep(4)

        # set 50 per page
        try:
            page.locator("select").filter(has_text="개씩 보기").first.select_option("50")
            time.sleep(3)
        except Exception:
            pass

        rows = page.evaluate(
            """() => {
            const table = document.querySelector('table');
            if (!table) return {error: 'no table'};
            const trs = [...table.querySelectorAll('tbody tr')];
            return trs.map(tr => {
              const tds = [...tr.querySelectorAll('td')];
              const texts = tds.map(td => (td.innerText||'').trim());
              const trackingInput = tr.querySelector('input[type=text]');
              const courierSelect = tr.querySelector('select');
              const editBtn = [...tr.querySelectorAll('button,a')].map(b => b.innerText.trim()).filter(Boolean);
              return {
                texts,
                trackingValue: trackingInput ? trackingInput.value : null,
                trackingPlaceholder: trackingInput ? trackingInput.placeholder : null,
                courierValue: courierSelect ? courierSelect.value : null,
                courierText: courierSelect ? courierSelect.options[courierSelect.selectedIndex]?.text : null,
                buttons: editBtn,
                htmlSnippet: tr.innerHTML.slice(0, 500),
              };
            });
        }"""
        )

        body_sample = page.evaluate("() => document.body.innerText.slice(0, 2000)")
        info = {
            "url": page.url,
            "row_count": len(rows) if isinstance(rows, list) else 0,
            "rows": rows[:15] if isinstance(rows, list) else rows,
            "body_sample": body_sample,
        }
        OUT.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print("saved", OUT, "rows", info["row_count"])


if __name__ == "__main__":
    main()
