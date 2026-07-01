from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://blog.naver.com/MyBlog.naver?blogId=hsrw1011", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(7000)
    print("URL", page.url)
    print("TITLE", page.title())
    print("FRAMES", len(page.frames))
    for i, fr in enumerate(page.frames):
        print("FRAME", i, fr.url)
    print("BODY_LEN", len(page.content()))
    text = page.eval_on_selector("body", "b => (b.innerText || '').slice(0, 1000)")
    print("BODY_TEXT", text)
    links = page.eval_on_selector_all("a", "els => els.map(a => ({t:(a.innerText||'').trim(), h:a.href})).filter(x => /관리|프로필|블로그|꾸미기|스킨|카테고리/.test(x.t) || /admin|manage|blog\\.naver\\.com\\/.+\\?/.test(x.h)).slice(0,120)")
    print("PAGE_LINKS", links)
    for i, fr in enumerate(page.frames):
        if fr.url == "about:blank":
            continue
        try:
            fr_links = fr.eval_on_selector_all(
                "a",
                "els => els.map(a => ({t:(a.innerText||'').trim(), h:a.href})).filter(x => /관리|프로필|블로그|꾸미기|스킨|카테고리|이웃/.test(x.t) || /admin|manage|PostWriteForm|Prologue|MyBlog/.test(x.h)).slice(0,80)",
            )
            if fr_links:
                print("FRAME_LINKS", i, fr.url)
                for l in fr_links:
                    print(l)
        except Exception:
            pass
    hits = page.eval_on_selector_all(
        "a,button,span,h2,h3,label",
        """els => els
            .map(e => (e.innerText || '').trim())
            .filter(Boolean)
            .filter(t => /기본|프로필|별명|소개|꾸미기|스킨|레이아웃|카테고리|관리/.test(t))
            .slice(0, 150)
        """,
    )
    for h in hits:
        print(h)
