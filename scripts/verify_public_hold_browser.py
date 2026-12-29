"""Browser acceptance for actual public hold assets, not the development app."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18082"
ROUTES = ["/" if p.parent == Path("apps/public-hold") else
          "/" + str(p.parent.relative_to("apps/public-hold")) + "/"
          for p in Path("apps/public-hold").rglob("index.html")]
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    for width in (320,390,768,1440):
        page = browser.new_page(viewport={"width":width,"height":900})
        errors, external = [], []
        page.on("pageerror",lambda err: errors.append(str(err)))
        def route(r):
            if r.request.url.startswith(BASE+"/"):
                r.continue_()
            else:
                external.append(r.request.url)
                r.abort()
        page.route("**/*",route)
        for path in ROUTES if width==1440 else ["/"]:
            res = page.goto(BASE+path, wait_until="load")
            assert res.status==200
            assert page.get_by_role("heading",name="Under development",exact=True).is_visible()
            assert page.locator(".social a").count()==8
            assert page.locator(".social img").count()==8
            assert page.locator(".social img").evaluate_all("imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert not page.locator("script, form").count()
        assert not errors,errors
        assert not external,external
        page.close()
        print(f"PASS {width}px")
    browser.close()
