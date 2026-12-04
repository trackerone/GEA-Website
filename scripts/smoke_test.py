"""Browser checks and review screenshots; no messages are sent."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import shutil
import os
import time
from urllib.request import urlopen
from hashlib import sha256
from gallery import FOLDERS, EXTENSIONS

root = Path(__file__).resolve().parents[1]
# Serve under the actual project-style URL prefix to catch root-relative links.
live = os.environ.get("GEA_LIVE_URL")
server = None
if live:
    base = live.rstrip("/") + "/"
    revision = os.environ["GITHUB_SHA"]
    # Allow Pages edge caches to converge before testing the actual deployed URL.
    for attempt in range(24):
        try:
            with urlopen(base + "?verify=" + revision, timeout=15) as response:
                html = response.read().decode("utf-8")
            if f'<meta name="gea-build" content="{revision}">' in html:
                break
        except Exception as exc:
            print("Waiting for deployed revision:", exc)
        time.sleep(5)
    else:
        raise AssertionError("Live Pages does not serve the expected revision")
else:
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
        home_trust = None
        home_height = None
        home_bottom = None
        for path in ["index.html","om-gea.html","privatliv.html","ejendomsservice.html","groen-pleje.html","anlaeg-og-brolaegning.html"]:
            assert page.goto(base+path).ok
            assert page.locator("h1").count()==1
            assert page.locator(".header nav > *").all_inner_texts() == ["Forside","Om GEA","Kontakt"]
            service_group={"ejendomsservice.html":"property","groen-pleje.html":"green","anlaeg-og-brolaegning.html":"paving"}.get(path)
            assert page.locator("[data-contact]").count() == (2 if path == "index.html" or service_group else 1)
            assert page.locator("footer [data-contact]").count() == 0
            assert page.locator('a[href^="ydelser.html"]').count() == 0
            assert page.locator("#contact").count() == 1
            assert page.locator(".footer-phone").get_attribute("href") == "tel:+4528969860"
            header_contact = page.locator(".nav-contact")
            header_contact.tap() if touch else header_contact.click()
            assert page.locator("#contact").is_visible()
            page.locator("#contact .close").click()
            page.wait_for_function("()=>document.activeElement?.classList.contains('nav-contact')")
            assert not page.locator("#contact").is_visible()
            assert page.locator(".brand img").get_attribute("src") == "images/logo-header.png?v=20261203-crop"
            assert page.locator(".brand").evaluate("el=>getComputedStyle(el).backgroundColor") == "rgba(0, 0, 0, 0)"
            if path in ("index.html","om-gea.html"):
                assert page.locator(".trust-membership").get_attribute("href") == "https://www.xn--hndvrkergaranti-hlbu.dk/"
                assert page.locator(".trust > *").count() == 5
                metrics = page.evaluate("""() => { const t=document.querySelector('.trust'), f=document.querySelector('.footer'), r=t.getBoundingClientRect(), c=getComputedStyle(t); return {width:r.width,x:r.x,height:r.height,gap:f.getBoundingClientRect().top-r.bottom,padding:c.padding,columns:c.gridTemplateColumns,lineHeight:c.lineHeight,radius:c.borderRadius} }""")
                assert abs(metrics["gap"]) < 1 and abs(metrics["width"]-page.evaluate("document.body.getBoundingClientRect().width")) < 1 and abs(metrics["x"]-page.evaluate("document.body.getBoundingClientRect().x")) < 1, (name,path,metrics)
                if path == "index.html":
                    home_trust = metrics
                    home_height = page.evaluate("document.documentElement.scrollHeight")
                    print(name,"Home layout",page.evaluate("""()=>Object.fromEntries(['.header','.hero','.hero-copy','.intro','.service-section','.service-grid','.gallery-cover','.card-copy','.trust','.footer'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[Math.round(r.top+scrollY),Math.round(r.height)]]}))"""),flush=True)
                    home_bottom = page.evaluate("()=>[document.querySelector('.trust').getBoundingClientRect().top+scrollY,document.querySelector('.footer').getBoundingClientRect().top+scrollY]")
                else:
                    assert home_trust == metrics, (name,"trust band differs",home_trust,metrics)
                    assert page.locator(".about-content").evaluate("el=>Math.abs(el.getBoundingClientRect().width-document.body.getBoundingClientRect().width)<1")
                    assert page.locator(".about-values article").count() == 4
                    assert page.locator(".about-photo img").count() == 1
                    assert page.locator(".about-recognition").count() == 0
                    assert page.locator("#gazelle, #sponsor, #anmeldelser").count() == 3
                    assert page.locator(".about-content [href*=trustpilot]").count() == 0
                    for phrase in ("grundejerforeninger","institutioner","faguddannede ejendomsserviceteknikere","anlægsgartnere","15 års brancheerfaring","individuelle behov","kundecases","39009307"):
                        assert phrase in page.locator(".about-content").inner_text(), (name,phrase)
                    assert page.locator('#anmeldelser[href="https://dk.trustpilot.com/review/www.g-e-a.dk"]').is_visible()
                    assert page.locator(".about-values article").first.evaluate("el=>getComputedStyle(el).borderTopWidth==='0px' && getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)'")
                    assert page.locator(".about-section").count() == 3
                    assert page.locator(".about-section, .about-values article").evaluate_all("els=>els.every(el=>{const s=getComputedStyle(el);return s.backgroundColor==='rgba(0, 0, 0, 0)' && s.boxShadow==='none' && s.borderRightWidth==='0px' && s.borderBottomWidth==='0px' && parseFloat(s.borderTopWidth)+parseFloat(s.borderLeftWidth)<=1 && parseFloat(s.borderRadius)===0})")
                    assert page.locator(".about-values").evaluate("el=>getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
                    if name in ("desktop","laptop"):
                        assert page.evaluate("()=>{const a=document.querySelector('#vaerdier').getBoundingClientRect(),b=document.querySelector('#garanti').getBoundingClientRect();return Math.abs(a.top-b.top)<1 && a.right<b.left}")
            if path == "om-gea.html":
                assert "Håndværkergaranti" in page.locator("#garanti").inner_text()
                assert page.locator("#garanti a").count() == 1
                assert page.locator("#garanti img").count() == 0
                assert page.locator("#garantivilkaar img").count() == 1
            if path == "om-gea.html":
                for section in ("faglighed","vaerdier","garanti","gazelle","sponsor","anmeldelser","moed-kim","virksomhedsoplysninger"):
                    assert page.locator("#"+section).is_visible()
                for url in ("https://www.linkedin.com/in/kimolsengea","https://www.facebook.com/profile.php?id=100064471968807&sk=photos","https://dk.trustpilot.com/review/www.g-e-a.dk"):
                    assert page.locator(f'main a[href="{url}"]').first.is_visible()
                assert page.locator("main [data-film=kim]").is_visible()
                assert "39009307" in page.locator("#virksomhedsoplysninger").inner_text()
            if path == "om-gea.html":
                page.screenshot(path=str(screens/f"about-{name}.png"),full_page=True)
                if name in ("desktop","laptop"):
                    layout = page.evaluate("()=>Object.fromEntries(['.header','.about-content','.about-grid','.about-hero','.about-detail-row','#moed-kim','.trust','.footer'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[Math.round(r.top+scrollY),Math.round(r.height)]]}))")
                    print(name,"About layout",layout,flush=True)
                    assert page.locator(".about-grid").evaluate("el=>getComputedStyle(el).display==='flex' && getComputedStyle(el).flexDirection==='column'")
                    assert page.locator(".about-detail-row").evaluate_all("els=>els.every(el=>getComputedStyle(el).alignItems==='start')")
                    assert page.evaluate("document.documentElement.scrollHeight <= innerHeight + 4"), (name,"About exceeds viewport",page.evaluate("document.documentElement.scrollHeight"),h)
                    page.evaluate("window.scrollTo(0,0)")
                    about_height = page.evaluate("document.documentElement.scrollHeight")
                    about_bottom = page.evaluate("()=>[document.querySelector('.trust').getBoundingClientRect().top+scrollY,document.querySelector('.footer').getBoundingClientRect().top+scrollY]")
                    print(name,"home height",home_height,"about height",about_height,"home bottom",home_bottom,"about bottom",about_bottom,flush=True)
                    assert abs(about_height-home_height)<=4 and all(abs(a-b)<=4 for a,b in zip(home_bottom,about_bottom)), (name,home_height,about_height,home_bottom,about_bottom)
                    assert page.locator(".footer").evaluate("el=>Math.abs(el.getBoundingClientRect().bottom-innerHeight)<5")
            assert "noindex" in page.locator('meta[name="robots"]').get_attribute("content")
            if path in ("ejendomsservice.html","groen-pleje.html","anlaeg-og-brolaegning.html"):
                assert page.locator(".service-faq h3").count()==4
                assert all(len(q.strip())>10 for q in page.locator(".service-faq h3").all_inner_texts())
                assert all(len(a.strip())>40 for a in page.locator(".service-faq p").all_inner_texts())
                assert page.locator(".service-faq").is_visible()
                assert page.locator(".service-explanation > section").count()==4
                assert page.evaluate("""()=>{const p=document.querySelector('.service-detail'),r=p.getBoundingClientRect(),c=getComputedStyle(p),left=r.left+parseFloat(c.paddingLeft),right=r.right-parseFloat(c.paddingRight);return ['.service-explanation','.service-gallery','.service-cta','.service-faq','.related-services'].every(s=>{const q=document.querySelector(s).getBoundingClientRect();return Math.abs(q.left-left)<2 && Math.abs(q.right-right)<2})}""")
                assert page.evaluate("()=>getComputedStyle(document.querySelector('.service-explanation')).gridTemplateColumns.split(' ').length") == (1 if w<=700 else 2)
                gallery_data=page.evaluate("JSON.parse(document.querySelector('#gallery-data').textContent)")
                assert page.locator(".service-thumb").count()==len(gallery_data[service_group])
                assert page.locator(".trust > *").count()==5
                assert "ønsker at servicere" not in page.locator("main").inner_text()
                if gallery_data[service_group]:
                    page.locator(".service-thumb").last.click()
                    page.wait_for_function("url=>document.querySelector('.gallery-stage').dataset.currentImage===url",arg=gallery_data[service_group][-1])
                    page.locator("#gallery .close").click()
                page.locator(".service-cta [data-contact]").click()
                assert page.locator("#contact").is_visible()
                assert page.locator('[name="service"]').input_value()==page.locator(".service-cta [data-contact]").get_attribute("data-service")
                page.locator("#contact .close").click()
                assert page.locator('script[type="application/ld+json"]').count()==0
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name,path,"horizontal overflow")
            for image in page.locator("img").all():
                image.scroll_into_view_if_needed()
                try:
                    page.wait_for_function(
                        "(i) => i.complete && i.naturalWidth > 0",
                        arg=image.element_handle(), timeout=15000
                    )
                except PlaywrightTimeout as exc:
                    details = image.evaluate("(i) => ({src:i.currentSrc || i.src, complete:i.complete, naturalWidth:i.naturalWidth, loading:i.loading})")
                    raise AssertionError((name,path,"image failed to load within 15 seconds",details)) from exc
        assert page.locator("main .related-services a").count() == 3
        assert page.locator('link[rel="canonical"]').count() == 0
        # Navigation from an inner page and legacy deep links must reach the home cards.
        page.locator('.header nav a[href="index.html"]').click()
        page.wait_for_url(base+"index.html")
        assert page.locator("#kompetencer").is_visible()
        for target in ("ejendomsservice.html","groen-pleje.html","anlaeg-og-brolaegning.html"):
            assert page.locator(f'a.card-service-link[href="{target}"]').is_visible()
        assert page.locator(".home-local").is_visible()
        assert len(page.locator(".intro").inner_text().split())>=30
        assert all(len(p.split())>=18 for p in page.locator(".card-description").all_inner_texts())
        for anchor in ("serviceaftaler","groen-pleje","anlaeg"):
            page.goto(base+"ydelser.html#"+anchor)
            page.wait_for_url(base+"index.html#"+anchor)
            assert page.locator("#"+anchor+" [data-gallery]").is_visible()
        page.goto(base+"ydelser.html")
        page.wait_for_url(base+"index.html#kompetencer")
        assert page.goto(base+"index.html").ok
        assert page.locator('meta[name="gea-build"]').get_attribute("content") == os.environ.get("GITHUB_SHA",page.locator('meta[name="gea-build"]').get_attribute("content"))
        for key in ("kim","anlaeg"):
            assert page.locator(f'[data-film="{key}"]').count() == 1
            assert page.locator(f'[data-film="{key}"]').is_visible()
        for key in ("property","green","paving","all"):
            assert page.locator(f'[data-gallery="{key}"]').is_visible()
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
        # Independently compare every published entry and visible count against the source folders.
        expected = {}
        for key, folder in FOLDERS.items():
            files = sorted((root / "assets/gallery" / folder).iterdir(), key=lambda p:(p.name.casefold(),p.name))
            expected[key] = ["images/gallery-" + sha256(f.read_bytes()).hexdigest()[:24] + ".webp"
                             for f in files if f.is_file() and not f.name.startswith(".") and f.suffix.lower() in EXTENSIONS]
        expected["all"] = list(dict.fromkeys(url for urls in expected.values() for url in urls))
        del expected["shared"]
        assert data == expected, (name,"gallery differs from folders")
        for key in ("property","green","paving"):
            count = len(expected[key])
            label = f"{count} billede" if count == 1 else f"{count} billeder"
            assert page.locator(f'[data-gallery="{key}"] .gallery-badge').inner_text() == "▧ Se " + label
        priority = list(dict.fromkeys(url for k in ("property","green","paving","all") for url in data[k][:2]))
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
            if not data[group]:
                assert page.locator("#gallery-count").inner_text() == "0 / 0"
                assert page.locator("[data-gallery-next]").is_disabled()
                assert "ingen billeder" in page.locator("#gallery-error").inner_text()
                page.keyboard.press("Escape")
                assert not page.locator("#gallery").is_visible()
                continue
            image=page.locator(".gallery-stage img")
            image.wait_for()
            page.wait_for_function("document.querySelector('.gallery-stage img')?.naturalWidth > 0")
            page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][0])
            assert page.locator("#gallery-count").inner_text().startswith("1 / ")
            height = page.locator(".gallery-stage").bounding_box()["height"]
            if len(data[group]) > 1:
                page.locator("[data-gallery-next]").click()
                assert page.locator(".gallery-stage img").count() == 1
                page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][1])
                assert page.locator("#gallery-count").inner_text().startswith("2 / ")
                assert abs(page.locator(".gallery-stage").bounding_box()["height"] - height) < 1
                page.keyboard.press("ArrowLeft")
                page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[group][0])
                assert page.locator("#gallery-count").inner_text().startswith("1 / ")
            else:
                assert page.locator("[data-gallery-next]").is_disabled()
                assert page.locator("[data-gallery-prev]").is_disabled()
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
        for path, key in [("index.html","kim"),("index.html","anlaeg"),("om-gea.html","kim")]:
            filename = {"kim":"moed-kim.mp4","anlaeg":"anlaeg-brolaegning.mp4"}[key]
            if not live:
                assert (root/"dist"/"videos"/filename).is_file(), filename
            assert page.goto(base+path).ok
            trigger = page.locator(f'[data-film="{key}"]')
            trigger.tap() if touch else trigger.click()
            assert page.locator("#film-dialog").is_visible()
            player = page.locator(f'[data-film-player="{key}"]')
            assert player.is_visible()
            page.wait_for_function("key => document.querySelector('[data-film-player='+key+']').readyState >= 1",arg=key,timeout=20000)
            # Require actual playback from the single visitor click, without forcing play or muting.
            page.wait_for_function("key => { const v=document.querySelector('[data-film-player='+key+']'); return !v.paused && v.currentTime > 0 && v.duration > 0 && !v.muted; }",arg=key,timeout=20000)
            page.locator("#film-dialog .close").click()
            assert player.evaluate("(v)=>v.paused")
            page.wait_for_function("key => document.activeElement?.dataset.film === key",arg=key)
            assert page.url == base+path
        # Open each gallery again AFTER playing both films; catch interaction regressions.
        assert page.goto(base+"index.html").ok
        for key in ("kim","anlaeg"):
            trigger = page.locator(f'[data-film="{key}"]')
            trigger.tap() if touch else trigger.click()
            assert page.locator("#film-dialog").is_visible()
            page.wait_for_function("key => { const v=document.querySelector('[data-film-player='+key+']'); return !v.paused && v.currentTime > 0; }",arg=key,timeout=20000)
            if key == "kim":
                page.keyboard.press("Escape")
            else:
                page.locator("#film-dialog .close").click()
            assert page.locator(f'[data-film-player="{key}"]').evaluate("(v)=>v.paused")
            page.wait_for_function("key => document.activeElement?.dataset.film === key",arg=key)
        for key in ("property","green","paving","all"):
            trigger = page.locator(f'[data-gallery="{key}"]')
            target = trigger if key == "all" else trigger.locator(".gallery-cover img")
            target.tap() if touch else target.click()
            assert page.locator("#gallery").is_visible()
            if data[key]:
                page.wait_for_function("url => document.querySelector('.gallery-stage').dataset.currentImage === url",arg=data[key][0])
            else:
                assert page.locator("#gallery-count").inner_text() == "0 / 0"
            page.locator("#gallery .close").click()
            assert not page.locator("#gallery").is_visible()
        assert not errors,errors
        print(name,"galleries and both films passed; homepage height",page.evaluate("document.documentElement.scrollHeight"),"viewport",h,flush=True)
        page.close()
    # Large-screen visual regression: actual originals, same footer rails, fluid type and photos.
    for name,w,h in [("full-hd",1920,1080),("qhd-32-inch",2560,1440),("uhd",3840,2160),("desktop-mode-portrait",980,1880)]:
        page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce")
        assert page.goto(base+"index.html").ok
        for image in page.locator(".gallery-cover img").all():
            image.scroll_into_view_if_needed()
            page.wait_for_function("(i)=>i.complete && i.naturalWidth>0",arg=image.element_handle())
        page.evaluate("window.scrollTo(0,0)")
        home_metrics=page.evaluate("""()=>({height:document.documentElement.scrollHeight,width:document.documentElement.scrollWidth,footer:document.querySelector('.footer').getBoundingClientRect().bottom,body:parseFloat(getComputedStyle(document.querySelector('.intro')).fontSize),card:parseFloat(getComputedStyle(document.querySelector('.card-description')).fontSize),photo:document.querySelector('.gallery-cover img').getBoundingClientRect().height,hero:document.querySelector('.hero').getBoundingClientRect().height,heading:parseFloat(getComputedStyle(document.querySelector('.hero h1')).fontSize),columns:getComputedStyle(document.querySelector('.service-grid')).gridTemplateColumns.split(' ').length})""")
        print(name,"Home responsive metrics",home_metrics,flush=True)
        page.screenshot(path=str(screens/f"home-{name}.png"),full_page=True)
        assert home_metrics["width"]<=w
        assert abs(home_metrics["footer"]-home_metrics["height"])<=4 and home_metrics["footer"]>=h-4
        if w>=1920:
            assert home_metrics["height"]<=h+4,(name,home_metrics)
            assert home_metrics["body"]>=15
            assert home_metrics["card"]>=13
            assert home_metrics["photo"]>=h*.16-1,(name,home_metrics)  # fractional CSS pixel rounding
            assert home_metrics["hero"]>=h*.32,(name,home_metrics)
            assert home_metrics["columns"]==3
            assert page.evaluate("""()=>{const a=document.querySelector('.hero-actions').getBoundingClientRect(),b=document.querySelector('.slider-controls').getBoundingClientRect(),h=document.querySelector('.hero').getBoundingClientRect();return a.bottom<=h.bottom && (a.right<=b.left || a.bottom<=b.top || b.right<=a.left)}"""),(name,"hero controls overlap")
        else:
            assert home_metrics["columns"]==1 and home_metrics["body"]>=20
        home_bottom=page.evaluate("()=>[document.querySelector('.trust').getBoundingClientRect().top,document.querySelector('.footer').getBoundingClientRect().top]")
        assert page.goto(base+"om-gea.html").ok
        assert page.locator('meta[name="gea-build"]').get_attribute("content")==os.environ.get("GITHUB_SHA",page.locator('meta[name="gea-build"]').get_attribute("content"))
        for image in page.locator(".about-photo img").all():
            image.scroll_into_view_if_needed()
            page.wait_for_function("(i)=>i.complete && i.naturalWidth>0",arg=image.element_handle())
        page.evaluate("window.scrollTo(0,0)")
        metrics=page.evaluate("""()=>({height:document.documentElement.scrollHeight,width:document.documentElement.scrollWidth,footer:document.querySelector('.footer').getBoundingClientRect().bottom,body:parseFloat(getComputedStyle(document.querySelector('.about-intro .lede')).fontSize),photo:document.querySelector('.about-photo').getBoundingClientRect().height,band:document.querySelector('.trust').getBoundingClientRect().top,footerTop:document.querySelector('.footer').getBoundingClientRect().top})""")
        print(name,"About responsive metrics",metrics,flush=True)
        page.screenshot(path=str(screens/f"about-{name}.png"),full_page=True)
        assert metrics["width"]<=w
        assert abs(metrics["footer"]-metrics["height"])<=4 and metrics["footer"]>=h-4
        if w>=1920:
            assert metrics["height"]<=h+4,(name,metrics)
            assert all(abs(a-b)<=4 for a,b in zip(home_bottom,[metrics["band"],metrics["footerTop"]])),(name,home_bottom,metrics)
            assert metrics["body"]>=14  # Approved compact About typography on wide desktops
            assert metrics["photo"]>=h*.22,(name,metrics)
            assert page.locator(".about-detail-row").evaluate("el=>getComputedStyle(el).gridTemplateColumns.split(' ').length")==3
        else:
            assert metrics["body"]>=20
            assert page.locator(".about-detail-row").evaluate("el=>getComputedStyle(el).gridTemplateColumns.split(' ').length")==1
        page.close()
    browser.close()
if server:
    server.shutdown()
