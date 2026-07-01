from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
URL = "https://admin.blog.naver.com/hsrw1011/skin/list"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    page = browser.contexts[0].pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(7000)
    print("URL", page.url)
    print("TITLE", page.title())
    for i, fr in enumerate(page.frames):
        if fr.url != "about:blank":
            print("FRAME", i, fr.url)
            try:
                items = fr.eval_on_selector_all(
                    "button,a,label,span,strong,h3",
                    """els => els.map(e => (e.innerText||'').trim()).filter(Boolean)
                    .filter(t => /스킨|레이아웃|적용|저장|선택|1단|2단|화이트|베이지/.test(t)).slice(0,120)""",
                )
                if items:
                    print("HITS", items)
            except Exception:
                pass
