# -*- coding: utf-8 -*-
"""Build correction Excel and upload via 엑셀 대량배송 upload flow."""
from __future__ import annotations

import json
import time
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter
from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9233"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"
MISMATCHES_FILE = Path(r"c:\Users\user\OneDrive\Desktop\blog\tmp_tracking_mismatches.json")
TEMPLATE = Path(r"C:\Users\user\OneDrive\Desktop\formV4.xlsx")
OUT_XLSX = Path(r"C:\Users\user\OneDrive\Desktop\송장수정_20260720.xlsx")

# Carrier code used by Wing for 한진택배
CARRIER = "한진택배"

# We need to scrape order details (묶음배송번호) from Wing for each mismatch
# We already have this from the scan — orderId and orderer are in mismatches


def get_order_details_from_page(page, order_ids: list[str]) -> dict[str, dict]:
    """Collect 묶음배송번호 and other required fields for each order."""
    return page.evaluate(
        """(ids) => {
        const result = {};
        const rows = [...document.querySelectorAll('table tbody tr')];
        for (const row of rows) {
          const tds = [...row.querySelectorAll('td')];
          const t = s => (tds[s] ? tds[s].innerText.trim() : '');
          const orderId = t(1);
          if (!ids.includes(orderId)) continue;
          const courierSel = row.querySelector('select');
          result[orderId] = {
            orderId,
            courierText: courierSel ? courierSel.options[courierSel.selectedIndex]?.text : '',
            tracking: t(4).replace(/\\D/g,''),
            bundleId: t(11),
            recipient: t(7).split('\\n')[0].trim(),
            status: t(9),
          };
        }
        return result;
    }""",
        order_ids,
    )


def build_correction_xlsx(mismatches: list[dict], details: dict) -> Path:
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

    for i, m in enumerate(mismatches, start=1):
        detail = details.get(m["orderId"], {})
        row = [""] * len(headers)
        row[0] = i                               # 번호
        row[1] = detail.get("bundleId", "")     # 묶음배송번호
        row[2] = m["orderId"]                   # 주문번호
        row[3] = detail.get("courierText", CARRIER)  # 택배사
        row[4] = int(m["expected"])             # 운송장번호 (숫자)
        row[5] = "N"                             # 분리배송
        ws.append(row)
        print(f"  row {i}: order={m['orderId']} recipient={m['recipient']} {m['current']} -> {m['expected']}")

    # format tracking column (E=5) as number to avoid Excel text issues
    for r in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=5, max_col=5):
        for cell in r:
            cell.number_format = "0"

    wb.save(str(OUT_XLSX))
    print("saved:", OUT_XLSX)
    return OUT_XLSX


def main() -> None:
    mismatches = json.loads(MISMATCHES_FILE.read_text(encoding="utf-8"))["mismatches"]
    if not mismatches:
        print("No mismatches found - nothing to fix!")
        return

    print(f"Found {len(mismatches)} mismatches:")
    for m in mismatches:
        print(f"  {m['recipient']}: {m['current']} -> {m['expected']} (order {m['orderId']})")

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = browser.contexts[0].pages[0]

        # Navigate to delivery management and get to 배송지시 tab
        if "delivery/management" not in page.url:
            page.goto(URL, wait_until="domcontentloaded", timeout=120000)
            time.sleep(4)

        # Filter to 배송지시
        page.evaluate(
            """() => {
            const tab = [...document.querySelectorAll('a,button,li,span,div')]
              .find(n => (n.innerText||'').trim() === '배송지시');
            if (tab) tab.click();
        }"""
        )
        time.sleep(1)
        page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .find(b => (b.innerText||'').trim() === '검색');
            if (btn) btn.click();
        }"""
        )
        time.sleep(3)
        try:
            page.evaluate(
                """() => {
                const sel = [...document.querySelectorAll('select')]
                  .find(s => [...s.options].some(o => o.text.includes('개씩 보기')));
                if (sel) { sel.value='50'; sel.dispatchEvent(new Event('change',{bubbles:true})); }
            }"""
            )
            time.sleep(2)
        except Exception:
            pass

        # Load more pages until we find all target orders
        order_ids = [m["orderId"] for m in mismatches]
        details: dict = {}
        for _ in range(30):
            found = get_order_details_from_page(page, order_ids)
            details.update({k: v for k, v in found.items() if v})
            if all(oid in details for oid in order_ids):
                break
            more = page.evaluate(
                """() => {
                const btn = [...document.querySelectorAll('button')]
                  .find(b => (b.innerText||'').trim() === '더 불러오기');
                if (btn && !btn.disabled) { btn.click(); return true; }
                return false;
            }"""
            )
            if not more:
                break
            time.sleep(2)

        print("\nDetails collected:", {k: v for k, v in details.items()})

        # Build correction xlsx
        xlsx_path = build_correction_xlsx(mismatches, details)

        # Dismiss any open modal
        page.evaluate(
            """() => {
            const btns = [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent && ['닫기','취소','확인'].includes((b.innerText||'').trim()));
            btns.forEach(b => b.click());
        }"""
        )
        time.sleep(0.8)

        # Click 엑셀 대량배송 button — opens upload modal
        ok = page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .find(b => !b.disabled && (b.innerText||'').includes('엑셀 송장수정'));
            if (btn) { btn.click(); return true; }
            return false;
        }"""
        )
        print("opened 엑셀 송장수정:", ok)
        time.sleep(3)

        # Set file input
        file_input = page.locator("input[type=file]").first
        file_input.set_input_files(str(xlsx_path))
        time.sleep(1)
        print("file set")

        # Click 등록하기
        ok2 = page.evaluate(
            """() => {
            const btn = [...document.querySelectorAll('button')]
              .filter(b => b.offsetParent !== null)
              .find(b => (b.innerText||'').trim() === '등록하기');
            if (btn && !btn.disabled) { btn.click(); return true; }
            return false;
        }"""
        )
        print("clicked 등록하기:", ok2)
        time.sleep(5)

        # Read result
        result = page.evaluate(
            """() => ({
            alerts: [...document.querySelectorAll('.modal,[class*=modal],[role=dialog],[class*=popup]')]
              .filter(el => el.offsetParent !== null)
              .map(el => (el.innerText||'').slice(0,2000)),
            body: document.body.innerText.slice(0, 2000),
        })"""
        )
        print("\n=== RESULT ===")
        print("alerts:", result["alerts"])
        print("body:", result["body"][:500])


if __name__ == "__main__":
    main()
