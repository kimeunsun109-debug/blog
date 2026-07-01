from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
URL = "https://admin.blog.naver.com/AdminMain.naver?blogId=hsrw1011&Redirect=Basicinfo"

NEW_NAME = "SuN | 가전·IT 큐레이션"
NEW_NICK = "SuN | 가전·IT 큐레이션"
NEW_INTRO = "비용·관리·실사용까지\nSuN 기준으로 골라 씁니다."

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(6000)

    frame = None
    for fr in page.frames:
        if "AdminUserBasic.naver" in fr.url:
            frame = fr
            break
    if frame is None:
        raise RuntimeError("basic info frame not found")

    frame.locator("#papername").fill(NEW_NAME)
    frame.locator("#frmNickname").fill(NEW_NICK)
    frame.locator("#frmIntroduce").fill(NEW_INTRO)
    page.wait_for_timeout(800)

    # confirm/save button in inner frame
    btn = frame.locator("input._btnConfirm")
    if btn.count():
        btn.first.click()
    else:
        frame.get_by_role("button", name="확인").first.click()

    page.wait_for_timeout(1200)
    for sel in ("#changeConfirmSubmitBtn", "#confirmSubmitBtn", "#ly_alert_confirm", "#closeAlertLayerCallBack"):
        loc = page.locator(sel)
        if loc.count():
            try:
                if loc.first.is_visible():
                    loc.first.click()
                    page.wait_for_timeout(500)
            except Exception:
                pass

    page.wait_for_timeout(1800)
    print("[기본정보] 저장 클릭 완료")
