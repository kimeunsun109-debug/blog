# -*- coding: utf-8 -*-
"""Build and upload correct tracking Excel with vendorItemId (optionSrl)."""
from __future__ import annotations

import json
import time
from pathlib import Path

import openpyxl
from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

# Mismatches from scan
MISMATCHES = [
    {
        "orderId": "6101700515777",
        "recipient": "김민서",
        "bundleId": "710724581883919",
        "optionSrl": "3062442984",
        "courierText": "한진택배",
        "current": "462872829414",
        "expected": "462872830652",
    },
    {
        "orderId": "6101705897008",
        "recipient": "이수민",
        "bundleId": "710815556354060",
        "optionSrl": "93924054545",
        "courierText": "한진택배",
        "current": "462872829672",
        "expected": "462872831374",
    },
    {
        "orderId": "1101706248138",
        "recipient": "김하나",
        "bundleId": "710821579341834",
        "optionSrl": "94214344499",
        "courierText": "한진택배",
        "current": "462872829775",
        "expected": "462872831061",
    },
]

XLSX_OUT = Path(r"C:\Users\user\OneDrive\Desktop\송장수정_v2_20260720.xlsx")


def build_xlsx() -> Path:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "form"

    headers = [
        "번호", "묶음배송번호", "주문번호", "택배사", "운송장번호", "분리배송 Y/N",
        "분리배송 출고예정일", "주문시 출고예정일", "출고일(발송일)", "주문일",
        "등록상품명", "등록옵션명", "노출상품명(옵션명)", "노출상품ID", "옵션ID",
        "최초등록옵션명", "업체상품코드", "바코드", "결제액", "배송비구분",
        "배송비", "도서산간 추가배송비", "구매수(수량)", "옵션판매가(판매단가)",
        "구매자", "구매자전화번호", "수취인이름", "수취인전화번호", "우편번호",
        "수취인 주소", "배송메세지", "상품별 추가메시지", "주문자 추가메시지",
        "배송완료일", "구매확정일자", "개인통관번호(PCCC)", "통관용구매자전화번호",
        "기타", "결제위치",
    ]
    ws.append(headers)

    option_id_col = headers.index("옵션ID")  # col 14 (0-indexed), col 15 (1-indexed)

    for i, m in enumerate(MISMATCHES, start=1):
        row = [""] * len(headers)
        row[0] = i                           # 번호
        row[1] = m["bundleId"]              # 묶음배송번호
        row[2] = m["orderId"]               # 주문번호
        row[3] = m["courierText"]           # 택배사
        row[4] = int(m["expected"])         # 운송장번호
        row[5] = "N"                         # 분리배송 Y/N
        row[option_id_col] = m["optionSrl"] # 옵션ID
        ws.append(row)
        print(f"  row {i}: {m['recipient']} order={m['orderId']} vendor_item={m['optionSrl']} tracking {m['current']} -> {m['expected']}")

    # format tracking col as number
    for r in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=5, max_col=5):
        for cell in r:
            cell.number_format = "0"

    wb.save(str(XLSX_OUT))
    print("Saved:", XLSX_OUT)
    return XLSX_OUT


def click_btn(page, text: str) -> bool:
    return page.evaluate(
        "(t) => { const b=[...document.querySelectorAll('button')].find(b=>!b.disabled&&(b.innerText||'').trim()===t); if(b){b.click();return true;} return false; }",
        text,
    )


def main() -> None:
    xlsx_path = build_xlsx()

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0]

        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        time.sleep(5)

        # Filter to 배송지시
        page.evaluate(
            "(s) => { const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s&&el.tagName.match(/BUTTON|A|LI|LABEL|SPAN/)); if(t)t.click(); }",
            "배송지시",
        )
        time.sleep(0.5)
        click_btn(page, "검색")
        time.sleep(4)

        # Dismiss any modals
        page.evaluate(
            "() => { [...document.querySelectorAll('button')].filter(b=>b.offsetParent&&['닫기','취소','확인'].includes((b.innerText||'').trim())).forEach(b=>b.click()); }"
        )
        time.sleep(0.5)

        # Click 엑셀 송장수정
        ok = click_btn(page, "엑셀 송장수정")
        print("opened 엑셀 송장수정:", ok)
        time.sleep(3)

        # Set file
        file_input = page.locator("input[type=file]").first
        file_input.set_input_files(str(xlsx_path))
        time.sleep(1)
        print("file set")

        # Click 등록하기
        ok2 = click_btn(page, "등록하기")
        print("clicked 등록하기:", ok2)
        time.sleep(6)

        # Read result
        result = page.evaluate(
            """() => {
            const visible = el => el.offsetWidth>0 && el.offsetHeight>0;
            const overlays = [...document.querySelectorAll('*')]
              .filter(el => {
                const s = getComputedStyle(el);
                return visible(el) && (el.getAttribute('role')==='dialog' || (s.position==='fixed'&&parseInt(s.zIndex||0)>200));
              })
              .map(el => (el.innerText||'').slice(0,3000));
            return {overlays};
        }"""
        )
        for ovl in result["overlays"]:
            if ovl.strip() and len(ovl) > 30:
                print("=== overlay ===")
                print(ovl[:1500])


if __name__ == "__main__":
    main()
