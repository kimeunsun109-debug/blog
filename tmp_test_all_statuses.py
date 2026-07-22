# -*- coding: utf-8 -*-
"""Fetch all Wing orders by status via API."""
import json, re
from datetime import date, timedelta
from pathlib import Path
import openpyxl
from playwright.sync_api import sync_playwright

XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3
end = date.today()
start = end - timedelta(days=30)

FETCH = """
async (args) => {
  const [status, startDate, endDate, nextId] = args;
  const condition = {
    nextShipmentBoxId: nextId, startDate, endDate,
    deliveryStatus: status,
    deliveryMethod: null, detailConditionKey: "NAME", detailConditionValue: null,
    selectedComplexConditionKey: null, deliverCode: null, storePickupStatus: null,
    isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  return await (await fetch(url, {credentials:'include'})).json();
}
"""

def norm_name(s):
    return re.sub(r"\s+", " ", str(s or "").strip())

def load_excel_names():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb.active
    names = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        names.add(norm_name(row[NAME_COL]))
    wb.close()
    return names

def fetch_all(page, status):
    all_o, next_id = [], None
    for _ in range(50):
        batch = page.evaluate(FETCH, [status, start.isoformat(), end.isoformat(), next_id])
        if not batch:
            break
        all_o.extend(batch)
        if len(batch) < 50:
            break
        next_id = batch[-1].get("shipmentBoxId")
    return all_o

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    excel_names = load_excel_names()
    for status in ["DEPARTURE", "DELIVERING", "ACCEPT", "INSTRUCT"]:
        try:
            orders = fetch_all(page, status)
        except Exception as e:
            print(status, "error", e)
            continue
        overlap = sum(1 for o in orders if norm_name(o.get("receiverName","")) in excel_names)
        print(f"{status}: {len(orders)} orders, excel overlap: {overlap}")
