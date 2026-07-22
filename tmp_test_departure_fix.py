# -*- coding: utf-8
"""Test fix on 배송지시 order."""
import time
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

ORDER = "22101721981518"
NEW = "462872830766"
URL = "https://wing.coupang.com/tenants/sfl-portal/delivery/management"

FETCH = """
async (args) => {
  const [oid, startDate, endDate] = args;
  const condition = {
    nextShipmentBoxId: null, startDate, endDate, deliveryStatus: null,
    detailConditionKey: "ORDER_ID", detailConditionValue: oid,
    deliveryMethod: null, selectedComplexConditionKey: null, deliverCode: null,
    storePickupStatus: null, isEsdToday: false, isEsdIn5d: false, isEsdTmr: null,
    countPerPage: 50, page: 1, shipmentType: null,
  };
  const url = '/tenants/sfl-portal/delivery/management/dashboard/search?condition='
    + encodeURIComponent(JSON.stringify(condition)) + '&mockingTestMode=false';
  const data = await (await fetch(url, {credentials:'include'})).json();
  return data && data[0] ? data[0].invoiceNumber : null;
}
"""

def click_btn(page, t):
    return page.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>(b.innerText||'').trim()===t);if(b&&!b.disabled){b.click();return true;}return false;}", t)

end, start = date.today(), date.today() - timedelta(days=30)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9233")
    page = browser.contexts[0].pages[0]
    before = page.evaluate(FETCH, [ORDER, start.isoformat(), end.isoformat()])
    print("before API:", before)

    page.goto(URL, wait_until="domcontentloaded", timeout=120000)
    time.sleep(5)
    click_btn(page, "지난 30일")
    page.evaluate("(s)=>{const t=[...document.querySelectorAll('*')].find(el=>(el.innerText||'').trim()===s);if(t)t.click();}", "배송지시")
    click_btn(page, "검색")
    time.sleep(4)

    for _ in range(20):
        if page.evaluate("(o)=>!![...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(o))", ORDER):
            break
        click_btn(page, "더 불러오기")
        time.sleep(2)

    page.evaluate("()=>{[...document.querySelectorAll('table tbody tr input[type=checkbox]')].forEach(cb=>{if(cb.checked)cb.click();});}")
    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));row?.querySelector('input[type=checkbox]')?.click();}""", ORDER)
    time.sleep(0.5)
    page.evaluate("""(oid)=>{const row=[...document.querySelectorAll('table tbody tr')].find(tr=>(tr.innerText||'').includes(oid));row?.querySelectorAll('td')[4]?.querySelector('i.wing-web-component')?.click();}""", ORDER)
    time.sleep(1)

    row = page.locator("table tbody tr").filter(has_text=ORDER).first
    inp = row.locator("td").nth(4).locator("input[type=text]")
    print("input count", inp.count())
    if inp.count():
        inp.click(force=True)
        inp.fill(NEW)
        inp.press("Tab")
    time.sleep(0.5)
    click_btn(page, "선택 송장수정")
    time.sleep(4)
    modal = page.evaluate("()=>document.body.innerText.slice(0,2000)")
    print("body snippet:", [l for l in modal.split('\n') if '송장' in l or '변경' in l or '성공' in l or '실패' in l][:10])
    after = page.evaluate(FETCH, [ORDER, start.isoformat(), end.isoformat()])
    print("after API:", after)
