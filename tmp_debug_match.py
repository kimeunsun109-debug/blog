# -*- coding: utf-8 -*-
"""Debug why Excel match fails."""
import json, re
from pathlib import Path
import openpyxl
from playwright.sync_api import sync_playwright
import time

XLSX = Path(r"C:\Users\user\OneDrive\Desktop\재출력관리_합포장_20260720_182231.xlsx")
NAME_COL, ADDR_COL, TRACK_COL = 19, 26, 3

def norm_name(s):
    return re.sub(r"\s+", " ", str(s or "").strip())

def norm_addr(s):
    s = re.sub(r"\s+", " ", str(s or "").strip())
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\d{3,5}-\d{3,4}", "", s)
    s = re.sub(r"[^\w\uac00-\ud7a3\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# load excel names
wb = openpyxl.load_workbook(XLSX, read_only=True)
ws = wb.active
excel_names = set()
for row in ws.iter_rows(min_row=2, values_only=True):
    excel_names.add(norm_name(row[NAME_COL]))
wb.close()

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = next(pg for pg in browser.contexts[0].pages if "delivery/management" in pg.url)
    captured = []
    def on_resp(resp):
        if "/dashboard/search" in resp.url:
            try:
                d = resp.json()
                if isinstance(d, list): captured.extend(d)
            except: pass
    page.on("response", on_resp)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='초기화');if(b)b.click();}")
    time.sleep(1)
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='지난 30일');if(b)b.click();}")
    page.evaluate("()=>{const r=document.querySelector('#radio-status-배송지시');if(r)r.click();}")
    page.evaluate("()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='검색');if(b)b.click();}")
    time.sleep(5)
    
    wing_samples = []
    for item in captured[:5]:
        wing_samples.append({
            "orderId": item.get("orderId"),
            "receiverName": item.get("receiverName"),
            "memberName": item.get("memberName"),
            "addr": f"{item.get('addr1','')} {item.get('addr2','')}"[:60],
            "tracking": item.get("invoiceNumber"),
            "in_excel": norm_name(item.get("receiverName","")) in excel_names,
        })
    
    overlap = sum(1 for item in captured if norm_name(item.get("receiverName","")) in excel_names)
    print(json.dumps({"api_count": len(captured), "overlap_names": overlap, "samples": wing_samples}, ensure_ascii=False, indent=2))
