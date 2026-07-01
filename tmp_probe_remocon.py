from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
URL = "https://admin.blog.naver.com/Remocon.naver?blogId=hsrw1011&Redirect=Remocon"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=40000)
    page.wait_for_timeout(8000)
    print("URL", page.url)
    print("TITLE", page.title())
    print("FRAMES", len(page.frames))
    try:
        body = page.eval_on_selector("body", "b => (b.innerText || '').slice(0, 1200)")
        print("BODY", body)
    except Exception:
        pass
    for i, fr in enumerate(page.frames):
        if fr.url == "about:blank":
            continue
        print("FRAME", i, fr.url)
        try:
            hits = fr.eval_on_selector_all(
                "a,button,label,span,input,strong,h3,li",
                """els => els.map(e => ((e.innerText || e.value || '').trim()))
                    .filter(Boolean)
                    .filter(t => /디자인|색|컬러|배경|폰트|글꼴|타이틀|헤더|메뉴|스킨|적용|저장|미리보기|레이아웃|사이드/.test(t))
                    .slice(0, 240)
                """,
            )
            if hits:
                print(hits)
        except Exception:
            pass
