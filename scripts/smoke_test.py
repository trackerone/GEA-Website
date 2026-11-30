"""Browser checks and review screenshots; no messages are sent."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import shutil

root = Path(__file__).resolve().parents[1]
# Serve under the actual project-style URL prefix to catch root-relative links.
sandbox = root / ".preview"
sandbox.mkdir(exist_ok=True)
target = sandbox / "GEA-Website"
if target.exists():
    shutil.rmtree(target)
shutil.copytree(root / "dist", target)
server = ThreadingHTTPServer(("127.0.0.1",0), partial(SimpleHTTPRequestHandler,directory=sandbox))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/GEA-Website/"
screens=root/"screenshots"
screens.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for name,w,h in [("desktop",1440,900),("laptop",1366,768),("tablet",768,1024),("mobile",390,844),("mobile-small",360,720),("desktop-mode-portrait",980,1880)]:
        touch = name in ("mobile","mobile-small","tablet")
        page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce",is_mobile=touch,has_touch=touch,device_scale_factor=2 if touch else 1)
        errors=[]
        page.on("pageerror",lambda exc: errors.append(str(exc)))
        for path in ["index.html","ydelser.html","om-gea.html","privatliv.html"]:
            assert page.goto(base+path).ok
            assert page.locator("h1").count()==1
            assert "noindex" in page.locator('meta[name="robots"]').get_attribute("content")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name,path,"horizontal overflow")
            for image in page.locator("img").all():
                image.scroll_into_view_if_needed()
                assert image.evaluate("(i) => i.complete && i.naturalWidth > 0"), (name,path,"image failed")
        page.goto(base+"index.html")
        page.wait_for_timeout(200)
        spacing = page.evaluate("""() => { const a=document.querySelector(".service-section"), b=a.querySelector(".section-head"), c=a.querySelector(".service-grid"); return { top:b.getBoundingClientRect().top-a.getBoundingClientRect().top, bottom:a.getBoundingClientRect().bottom-c.getBoundingClientRect().bottom }; }""")
        assert max(spacing.values()) <= 36, (name, "excess service whitespace", spacing)
        if name in ("desktop","laptop"):
            assert page.evaluate("document.documentElement.scrollHeight <= innerHeight + 4"), (name,"homepage exceeds viewport")
        page.screenshot(path=str(screens/f"{name}.png"),full_page=True)
        page.locator("[data-next]").click()
        assert page.locator('[data-slide="1"]').get_attribute("aria-pressed")=="true"
        page.locator(".hero-btn").click()
        assert page.locator("#contact").is_visible()
        page.locator('[name="name"]').fill("Test")
        page.locator('[name="email"]').fill("test@example.invalid")
        page.locator('[name="message"]').fill("Test af formular")
        page.locator('form button[type="submit"]').click()
        assert "intet er sendt" in page.locator("#form-status").inner_text()
        page.keyboard.press("Escape")
        assert not page.locator("#contact").is_visible()
        assert page.locator(".hero-btn").evaluate("(el)=>el===document.activeElement")
        assert "Hovedvejen 7, 5500 Middelfart" in page.locator("footer").inner_text()
        # Verify the initial gallery pictures are requested before any gallery is opened.
        data = page.evaluate("JSON.parse(document.querySelector('#gallery-data').textContent)")
        priority = list(dict.fromkeys(data[k][i] for k in ("property","green","paving","all") for i in (0,1)))
        page.wait_for_function("urls => urls.every(url => performance.getEntriesByName(new URL(url,location.href).href).length > 0)",arg=priority,timeout=15000)
        print(name,"gallery priority images loaded before click",len(priority))
        for group in ("property","green","paving","all"):
            trigger=page.locator(f'[data-gallery="{group}"]')
            if group == "all":
                trigger.tap() if touch else trigger.click()
            else:
                target = trigger.locator(".card-title")
                target.tap() if touch else target.click()
            assert page.locator("#gallery").is_visible()
            assert page.url == base+"index.html"
            image=page.locator(".gallery-stage img")
            image.wait_for()
            page.wait_for_function("document.querySelector('.gallery-stage img')?.naturalWidth > 0")
            page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][0])
            assert page.locator("#gallery-count").inner_text().startswith("1 / ")
            height = page.locator(".gallery-stage").bounding_box()["height"]
            page.locator("[data-gallery-next]").click()
            assert page.locator(".gallery-stage img").count() == 1
            page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][1])
            assert page.locator("#gallery-count").inner_text().startswith("2 / ")
            assert abs(page.locator(".gallery-stage").bounding_box()["height"] - height) < 1
            page.keyboard.press("ArrowLeft")
            page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][0])
            assert page.locator("#gallery-count").inner_text().startswith("1 / ")
            page.keyboard.press("Escape")
            assert not page.locator("#gallery").is_visible()
            assert trigger.evaluate("(el)=>el===document.activeElement")
            if group != "all":
                target = trigger.locator(".gallery-cover img")
                target.tap() if touch else target.click()
                assert page.locator("#gallery").is_visible()
                assert page.url == base+"index.html"
                page.locator("#gallery .close").click()
                assert not page.locator("#gallery").is_visible()
        # Run film checks on all intended placements once the original MP4s exist.
        for path, key in [("index.html","kim"),("index.html","anlaeg"),("om-gea.html","kim"),("ydelser.html","anlaeg")]:
            filename = {"kim":"moed-kim.mp4","anlaeg":"anlaeg-brolaegning.mp4"}[key]
            if not (root/"dist"/"videos"/filename).exists():
                continue
            assert page.goto(base+path).ok
            trigger = page.locator(f'[data-film="{key}"]')
            trigger.tap() if touch else trigger.click()
            assert page.locator("#film-dialog").is_visible()
            player = page.locator(f'[data-film-player="{key}"]')
            assert player.is_visible()
            page.wait_for_function("key => document.querySelector('[data-film-player='+key+']').readyState >= 1",arg=key,timeout=20000)
            assert player.evaluate("(v)=>v.paused && v.duration > 0")
            # Exercise playback without audible sound in CI.
            player.evaluate("async v => { v.muted = true; await v.play(); }")
            page.wait_for_function("key => document.querySelector('[data-film-player='+key+']').currentTime > 0",arg=key)
            page.locator("#film-dialog .close").click()
            assert player.evaluate("(v)=>v.paused")
            page.wait_for_function("key => document.activeElement?.dataset.film === key",arg=key)
            assert page.url == base+path
        assert not errors,errors
        print(name,"homepage height",page.evaluate("document.documentElement.scrollHeight"),"viewport",h)
        page.close()
    browser.close()
server.shutdown()
