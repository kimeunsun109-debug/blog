# -*- coding: utf-8 -*-
"""Upload corrected xlsx and wait to read the result."""
from __future__ import annotations

import time
from pathlib import Path

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
XLSX = Path(r"C:\Users\user\OneDrive\Desktop\송장수정_v2_20260720.xlsx")


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t); if(b&&!b.disabled){b.click();return true;} return false; }",
        text,
    )


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # The upload modal should be open - set file
        file_input = page.locator("input[type=file]").first
        if not file_input.is_visible(timeout=3000):
            print("Modal not open, re-opening...")
            click_btn(page, "엑셀 송장수정")
            time.sleep(3)

        file_input.set_input_files(str(XLSX))
        time.sleep(1)
        print("File set:", XLSX.name)

        # Click 등록하기 and immediately wait for result overlay
        click_btn(page, "등록하기")
        print("Clicked 등록하기, waiting for result...")

        # Poll for result overlay every 0.5s for up to 15s
        for i in range(30):
            time.sleep(0.5)
            result = page.evaluate(
                """() => {
                const overlays = [...document.querySelectorAll('*')]
                  .filter(el => {
                    const s = getComputedStyle(el);
                    return el.offsetWidth>0 && el.offsetHeight>0 && (
                      el.getAttribute('role')==='dialog' ||
                      (s.position==='fixed'&&parseInt(s.zIndex||0)>200)
                    );
                  });
                const relevant = overlays.filter(el => {
                    const t = (el.innerText||'').trim();
                    return t.includes('성공') || t.includes('실패') || t.includes('등록 성공') || 
                           t.includes('UploadException') || t.includes('선택물품') || t.includes('물품');
                });
                return relevant.map(el => (el.innerText||'').slice(0,3000));
            }"""
            )
            if result:
                print(f"Got result at poll {i}:")
                for r in result:
                    print(r[:1000])
                break
        else:
            # Read all overlays regardless
            all_overlays = page.evaluate(
                """() => {
                return [...document.querySelectorAll('*')]
                  .filter(el=>{
                    const s=getComputedStyle(el);
                    return el.offsetWidth>100&&el.offsetHeight>30&&(s.position==='fixed'||el.getAttribute('role')==='dialog');
                  })
                  .map(el=>(el.innerText||'').slice(0,2000));
            }"""
            )
            print("No result overlay found. All overlays:")
            for o in all_overlays:
                if o.strip() and len(o.strip()) > 50:
                    print("  --", o[:400])


if __name__ == "__main__":
    main()
