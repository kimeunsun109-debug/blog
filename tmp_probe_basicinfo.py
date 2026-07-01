from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
URL = "https://admin.blog.naver.com/AdminMain.naver?blogId=hsrw1011&Redirect=Basicinfo"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(CDP)
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(7000)
    print("URL", page.url)
    print("TITLE", page.title())
    print("FRAMES", len(page.frames))
    for i, fr in enumerate(page.frames):
        if fr.url != "about:blank":
            print("FRAME", i, fr.url)
    for i, fr in enumerate(page.frames):
        if fr.url == "about:blank":
            continue
        try:
            rows = fr.eval_on_selector_all(
                "input,textarea,button,select,label,th,dt,strong",
                """els => els.map(el => ({
                    tag: el.tagName,
                    id: el.id || '',
                    name: el.name || '',
                    type: el.type || '',
                    txt: (el.innerText || el.value || '').trim().slice(0,80),
                    ph: el.placeholder || ''
                })).filter(x => /별명|닉네임|소개|프로필|블로그명|저장|확인|기본/.test(x.txt + ' ' + x.ph + ' ' + x.name + ' ' + x.id)).slice(0,200)""",
            )
            if rows:
                print("MATCH_FRAME", i)
                for r in rows:
                    print(r)
            if "AdminUserBasic" in fr.url:
                all_inputs = fr.eval_on_selector_all(
                    "input,textarea",
                    """els => els.map(el => ({
                        tag: el.tagName,
                        id: el.id || '',
                        name: el.name || '',
                        type: el.type || '',
                        value: (el.value || '').slice(0,120),
                        ph: el.placeholder || '',
                        cls: (el.className || '').toString().slice(0,120)
                    }))""",
                )
                print("ALL_INPUTS_FRAME", i)
                for x in all_inputs:
                    print(x)
        except Exception:
            pass
