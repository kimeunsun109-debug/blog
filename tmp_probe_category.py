from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
URL = "https://admin.blog.naver.com/AdminMain.naver?blogId=hsrw1011&Redirect=Categoryinfo"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    page = browser.contexts[0].pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(7000)
    print("URL", page.url)
    print("TITLE", page.title())
    for i, fr in enumerate(page.frames):
        if fr.url == "about:blank":
            continue
        print("FRAME", i, fr.url)
        try:
            rows = fr.eval_on_selector_all(
                "button,a,label,span,strong,input",
                """els => els
                .map(e => ({t:(e.innerText||e.value||'').trim(), id:e.id||'', name:e.name||'', tag:e.tagName}))
                .filter(x => /카테고리|추가|저장|확인|수정|삭제|순서/.test(x.t))
                .slice(0,160)
                """,
            )
            if rows:
                print(rows)
        except Exception:
            pass
