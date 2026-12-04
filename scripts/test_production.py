"""Test the actual PHP package and SMTP transport, using temporary media and a local TLS mail server."""
from pathlib import Path
from tempfile import TemporaryDirectory
import email
import json
import shutil
import socket
import ssl
import subprocess
import time
from urllib.request import urlopen
from urllib.error import HTTPError
from PIL import Image
from aiosmtpd.controller import Controller
from aiosmtpd.smtp import AuthResult, LoginPassword
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return sock.getsockname()[1]

class Mailbox:
    messages=[]
    reject=False
    async def handle_DATA(self, server, session, envelope):
        if self.reject:
            return "550 Test rejection"
        self.messages.append((envelope.mail_from,envelope.rcpt_tos,envelope.content))
        return "250 Accepted by local test server"

def auth(server, session, envelope, mechanism, auth_data):
    valid=isinstance(auth_data,LoginPassword) and auth_data.login==b"gea-test" and auth_data.password==b"test-password"
    return AuthResult(success=valid,handled=False)

with TemporaryDirectory() as temp:
    temp=Path(temp)
    package=temp/"package"
    shutil.copytree(ROOT/"production-package",package)
    private=package/"gea-private"
    cert=temp/"cert.pem"
    key=temp/"key.pem"
    subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1","-subj","/CN=127.0.0.1","-addext","subjectAltName=IP:127.0.0.1","-keyout",str(key),"-out",str(cert)],check=True,capture_output=True)
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert,key)
    mailbox=Mailbox()
    smtp_port=port()
    smtp=Controller(mailbox,hostname="127.0.0.1",port=smtp_port,tls_context=context,require_starttls=True,auth_required=True,authenticator=auth)
    smtp.start()
    web_port=port()
    base=f"http://127.0.0.1:{web_port}/"
    log=(temp/"php.log").open("w+")
    server=subprocess.Popen(["php","-d",f"openssl.cafile={cert}","-d","display_errors=0","-d","opcache.enable_cli=0","-S",f"127.0.0.1:{web_port}","-t",str(package/"public_html")],stdout=log,stderr=log)
    try:
        for attempt in range(50):
            try:
                with urlopen(base,timeout=2) as res:
                    assert res.status==200
                break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("PHP server unavailable")
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for device,options in [("desktop",{"viewport":{"width":1440,"height":900}}),("mobile",dict(p.devices["Pixel 7"]))]:
                page=browser.new_page(**options,reduced_motion="reduce")
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                assert page.goto(base).ok
                assert page.locator("[data-contact]").count()==2
                assert page.locator(".header nav > *").all_inner_texts()==["Forside","Om GEA","Kontakt"]
                assert page.locator("footer [data-contact]").count()==0
                assert page.locator(".nav-contact").is_visible()
                assert page.locator(".brand img").get_attribute("src") == "images/logo-header.png?v=20261203-crop"
                assert page.locator(".trust-membership").get_attribute("href") == "https://www.xn--hndvrkergaranti-hlbu.dk/"
                assert page.locator(".trust > *").count() == 5
                for target in ("ejendomsservice.php","groen-pleje.php","anlaeg-og-brolaegning.php"):
                    assert page.locator(f'a.card-service-link[href="{target}"]').is_visible()
                assert page.locator(".home-local").is_visible()
                assert "noindex" in page.locator('meta[name="robots"]').get_attribute("content")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                home_trust = page.evaluate("""() => { const t=document.querySelector('.trust'), f=document.querySelector('.footer'), r=t.getBoundingClientRect(), c=getComputedStyle(t); return {width:r.width,x:r.x,height:r.height,gap:f.getBoundingClientRect().top-r.bottom,padding:c.padding,columns:c.gridTemplateColumns,lineHeight:c.lineHeight,radius:c.borderRadius} }""")
                assert abs(home_trust["gap"]) < 1
                home_height = page.evaluate("document.documentElement.scrollHeight")
                print(device,"Home layout",page.evaluate("""()=>Object.fromEntries(['.header','.hero','.hero-copy','.intro','.service-section','.service-grid','.gallery-cover','.card-copy','.trust','.footer'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[Math.round(r.top+scrollY),Math.round(r.height)]]}))"""),flush=True)
                home_bottom = page.evaluate("()=>[document.querySelector('.trust').getBoundingClientRect().top+scrollY,document.querySelector('.footer').getBoundingClientRect().top+scrollY]")
                data=page.evaluate("JSON.parse(document.querySelector('#gallery-data').textContent)")
                for group in ("property","green","paving","all"):
                    trigger=page.locator(f'[data-gallery="{group}"]')
                    if group!="all":
                        n=len(data[group])
                        assert trigger.locator(".gallery-badge").inner_text()==f"▧ Se {n} billeder"
                    trigger.click() if device=="desktop" else trigger.tap()
                    assert page.locator("#gallery").is_visible()
                    page.wait_for_function("url=>document.querySelector('.gallery-stage').dataset.currentImage===url",arg=data[group][0],timeout=20000)
                    assert page.locator(".gallery-stage img").evaluate("i=>i.naturalWidth>0")
                    page.locator("[data-gallery-next]").click()
                    page.wait_for_function("url=>document.querySelector('.gallery-stage').dataset.currentImage===url",arg=data[group][1],timeout=20000)
                    page.locator("#gallery .close").click()
                    assert not page.locator("#gallery").is_visible()
                for film in ("kim","anlaeg"):
                    trigger=page.locator(f'[data-film="{film}"]')
                    trigger.click() if device=="desktop" else trigger.tap()
                    player=page.locator(f'[data-film-player="{film}"]')
                    page.wait_for_function("key=>{const v=document.querySelector('[data-film-player='+key+']'); return !v.paused && v.currentTime>0 && !v.muted}",arg=film,timeout=20000)
                    page.locator("#film-dialog .close").click()
                    assert player.evaluate("v=>v.paused")
                for path in ("om-gea.php","privatliv.php","ejendomsservice.php","groen-pleje.php","anlaeg-og-brolaegning.php"):
                    assert page.goto(base+path).ok
                    assert page.locator("h1").count()==1
                    service_group={"ejendomsservice.php":"property","groen-pleje.php":"green","anlaeg-og-brolaegning.php":"paving"}.get(path)
                    assert page.locator("[data-contact]").count()==(2 if service_group else 1)
                    assert page.locator("footer [data-contact]").count()==0
                    if service_group:
                        assert page.locator(".service-thumb").count()==len(data[service_group])
                        assert page.locator(".trust > *").count()==5
                        assert page.locator(".service-cta [data-contact]").is_visible()
                        if data[service_group]:
                            thumb=page.locator(".service-thumb").last
                            thumb.click()
                            page.wait_for_function("url=>document.querySelector('.gallery-stage').dataset.currentImage===url",arg=data[service_group][-1],timeout=20000)
                            page.locator("#gallery .close").click()
                        page.locator(".service-cta [data-contact]").click()
                        assert page.locator("#contact").is_visible()
                        assert page.locator('[name="service"]').input_value()==page.locator(".service-cta [data-contact]").get_attribute("data-service")
                        page.locator("#contact .close").click()
                    assert page.locator('a[href^="ydelser."]').count()==0
                    page.locator(".nav-contact").click()
                    assert page.locator("#contact").is_visible()
                    page.locator("#contact .close").click()
                    page.wait_for_function("()=>document.activeElement?.classList.contains('nav-contact')")
                    if path == "om-gea.php":
                        assert page.evaluate("""() => { const t=document.querySelector('.trust'), f=document.querySelector('.footer'), r=t.getBoundingClientRect(), c=getComputedStyle(t); return {width:r.width,x:r.x,height:r.height,gap:f.getBoundingClientRect().top-r.bottom,padding:c.padding,columns:c.gridTemplateColumns,lineHeight:c.lineHeight,radius:c.borderRadius} }""") == home_trust
                        assert page.locator(".about-content").evaluate("el=>Math.abs(el.getBoundingClientRect().width-document.body.getBoundingClientRect().width)<1")
                        assert page.locator(".about-values article").count() == 4
                        assert page.locator(".about-section, .about-values article").evaluate_all("els=>els.every(el=>{const s=getComputedStyle(el);return s.backgroundColor==='rgba(0, 0, 0, 0)' && s.boxShadow==='none' && s.borderRightWidth==='0px' && s.borderBottomWidth==='0px' && parseFloat(s.borderTopWidth)+parseFloat(s.borderLeftWidth)<=1 && parseFloat(s.borderRadius)===0})")
                        assert page.locator(".about-photo img").count() == 1
                        assert page.locator(".about-photo").count() == 1
                        assert page.locator(".about-intro h1 span").is_visible()
                        assert page.locator(".about-recognition").count() == 0
                        assert page.locator("#gazelle, #sponsor, #anmeldelser").count() == 3
                        assert page.locator(".about-content [href*=trustpilot]").count() == 0
                        for phrase in ("grundejerforeninger","institutioner","faguddannede ejendomsserviceteknikere","anlægsgartnere","15 års brancheerfaring","individuelle behov","kundecases","39009307"):
                            assert phrase in page.locator(".about-content").inner_text(), (device,phrase)
                        assert page.locator('#anmeldelser[href="https://dk.trustpilot.com/review/www.g-e-a.dk"]').is_visible()
                        if device == "desktop":
                            print(device,"About layout",page.evaluate("()=>Object.fromEntries(['.header','.about-content','.about-grid','.about-hero','.about-detail-row','#moed-kim','.trust','.footer'].map(s=>{const r=document.querySelector(s).getBoundingClientRect();return [s,[Math.round(r.top+scrollY),Math.round(r.height)]]}))"),flush=True)
                            assert page.evaluate("document.documentElement.scrollHeight <= innerHeight + 4")
                            page.evaluate("window.scrollTo(0,0)")
                            about_height = page.evaluate("document.documentElement.scrollHeight")
                            about_bottom = page.evaluate("()=>[document.querySelector('.trust').getBoundingClientRect().top+scrollY,document.querySelector('.footer').getBoundingClientRect().top+scrollY]")
                            assert abs(about_height-home_height)<=4 and all(abs(a-b)<=4 for a,b in zip(home_bottom,about_bottom)), (home_height,about_height,home_bottom,about_bottom)
                            assert page.evaluate("()=>{const a=document.querySelector('#vaerdier').getBoundingClientRect(),b=document.querySelector('#garanti').getBoundingClientRect();return Math.abs(a.top-b.top)<1 && a.right<b.left}")
                            assert page.locator(".footer").evaluate("el=>Math.abs(el.getBoundingClientRect().bottom-innerHeight)<5")
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        assert page.locator('main a[href="https://www.linkedin.com/in/kimolsengea"]').is_visible()
                        assert page.locator('main a[href*="facebook.com/profile.php"]').is_visible()
                        assert page.locator("#garanti").is_visible()
                        assert "Håndværkergaranti" in page.locator("#garanti").inner_text()
                        assert page.locator("#garanti a").count() == 1
                        assert page.locator("#garanti img").count() == 0
                        assert page.locator("#garantivilkaar img").count() == 1
                        assert page.locator("main [data-film=kim]").is_visible()
                        assert "39009307" in page.locator("#virksomhedsoplysninger").inner_text()
                page.locator('.header nav a[href="index.php"]').click()
                page.wait_for_url(base+"index.php")
                assert page.locator("#kompetencer").is_visible()
                page.goto(base+"ydelser.php#anlaeg")
                page.wait_for_url(base+"index.php#anlaeg")
                assert page.locator("#anlaeg [data-gallery]").is_visible()
                assert not errors,errors
                page.close()
                print(device,"PHP galleries, films and pages passed",flush=True)
            # The packaged PHP site must also satisfy the desktop height contract.
            for w,h in ((1366,768),(1440,900),(1920,1080),(2560,1440),(3840,2160)):
                review=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce")
                dimensions=[]
                for path in ("","om-gea.php"):
                    assert review.goto(base+path).ok
                    measurements=review.evaluate("""()=>{const r=s=>document.querySelector(s).getBoundingClientRect();return {width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,header:r('.header').height,band:r('.trust').top,footerTop:r('.footer').top,footerBottom:r('.footer').bottom}}""")
                    assert measurements["width"]<=w and abs(measurements["height"]-h)<=4 and abs(measurements["footerBottom"]-h)<=4,(w,h,path,measurements)
                    dimensions.append(measurements)
                assert all(abs(dimensions[0][k]-dimensions[1][k])<=4 for k in ("header","band","footerTop")),(w,h,dimensions)
                print("Production layout",w,h,dimensions,flush=True)
                review.close()
            page=browser.new_page()
            page.goto(base)
            def gallery():
                return page.evaluate("JSON.parse(document.querySelector('#gallery-data').textContent)")
            before=gallery()
            file=private/"gallery/ejendomsservice/000-ci-test.png"
            Image.new("RGB",(1800,1200),"red").save(file)
            page.reload()
            added=gallery()
            assert len(added["property"])==len(before["property"])+1
            assert len(added["all"])==len(before["all"])+1
            assert page.locator('[data-gallery="property"] .gallery-badge').inner_text()==f"▧ Se {len(added['property'])} billeder"
            first=added["property"][0]
            with urlopen(base+first) as res:
                assert res.headers.get_content_type()=="image/webp"
                from io import BytesIO
                with Image.open(BytesIO(res.read())) as photo:
                    assert max(photo.size)==1440
            Image.new("RGB",(100,100),"blue").save(file)
            page.reload()
            changed=gallery()
            assert len(changed["property"])==len(added["property"])
            assert changed["property"][0]!=first
            file.unlink()
            page.reload()
            assert gallery()==before
            for path in [first,"gallery-image.php?g=property&f=..%2Fconfig.php&v=x","gea-private/config.example.php"]:
                try:
                    urlopen(base+path)
                    raise AssertionError("Unexpected public resource "+path)
                except HTTPError as exc:
                    assert exc.code==404
            print("SFTP-style additions, replacements, deletions, counts, WebP and path isolation passed",flush=True)
            # Exercise the actual browser form; mail is disabled until configured.
            page.locator(".hero-btn").click()
            def fill():
                page.locator('[name="name"]').fill("CI test")
                page.locator('[name="email"]').fill("customer@example.invalid")
                page.locator('[name="message"]').fill("Testbesked – ingen virkelig modtager.")
            def send(expected):
                with page.expect_response(lambda response: response.url.endswith("/contact.php")) as response:
                    page.locator('#contact-form button[type="submit"]').click()
                assert response.value.status==expected,response.value.text()
                page.wait_for_function("()=>!document.querySelector('#contact-form button[type=submit]').disabled")
                return response.value.json()
            fill()
            assert not send(503)["ok"]
            assert not mailbox.messages
            # Only modify the disposable copy, never the distribution package.
            (private/"config.php").write_text("<?php return ['contact_enabled'=>true,'rate_secret'=>'ci-only-secret-not-for-production-123456789','recipient'=>'gea@example.invalid','smtp'=>['host'=>'127.0.0.1','port'=>"+str(smtp_port)+",'username'=>'gea-test','password'=>'test-password','from'=>'gea@example.invalid']];")
            assert send(200)["ok"]
            assert len(mailbox.messages)==1
            sender,recipients,content=mailbox.messages[0]
            assert sender=="gea@example.invalid" and recipients==["gea@example.invalid"]
            msg=email.message_from_bytes(content)
            assert msg["Reply-To"]=="customer@example.invalid"
            assert "CI test" in msg.get_payload(decode=True).decode("utf-8")
            fill()
            # Honeypot and CSRF must reject before any SMTP submission.
            page.locator('[name="website"]').evaluate("(el)=>el.value='spam'")
            assert not send(422)["ok"]
            page.locator('[name="website"]').evaluate("(el)=>el.value=''")
            csrf=page.locator('[name="csrf"]').input_value()
            page.locator('[name="csrf"]').evaluate("(el)=>el.value='bad'")
            assert not send(403)["ok"]
            page.locator('[name="csrf"]').evaluate("(el,value)=>el.value=value",csrf)
            mailbox.reject=True
            assert not send(502)["ok"]
            assert not send(502)["ok"]
            assert not send(429)["ok"]
            assert len(mailbox.messages)==1
            print("TLS SMTP acceptance, reply-to, disabled transport, CSRF, honeypot, SMTP rejection and rate limiting passed",flush=True)
            # Verify production SEO metadata and XML are gated by the same config switch.
            with urlopen(base+"robots.php") as response:
                robots=response.read()
                assert b"Sitemap:" not in robots
                assert b"User-agent: GPTBot\nDisallow: /" in robots
            with urlopen(base) as response:
                assert "noindex" in response.headers["X-Robots-Tag"]
            try:
                urlopen(base+"sitemap.php")
                raise AssertionError("Staging sitemap must not be public")
            except HTTPError as exc:
                assert exc.code==404
            config_file=private/"config.php"
            original_config=config_file.read_text()
            config_file.write_text("<?php return ['indexing'=>true];")
            # Restart the disposable PHP server after changing the launch configuration.
            server.terminate()
            server.wait(timeout=10)
            server=subprocess.Popen(["php","-d",f"openssl.cafile={cert}","-d","display_errors=0","-d","opcache.enable_cli=0","-S",f"127.0.0.1:{web_port}","-t",str(package/"public_html")],stdout=log,stderr=log)
            for attempt in range(50):
                try:
                    with urlopen(base,timeout=2) as res:
                        assert res.status==200
                    break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("PHP server unavailable after config change")
            try:
                import xml.etree.ElementTree as ET
                with urlopen(base+"sitemap.php") as response:
                    urls=[x.text for x in ET.fromstring(response.read()).findall(".//{*}loc")]
                assert len(urls)==6 and len(set(urls))==6
                with urlopen(base+"robots.php") as response:
                    robots=response.read()
                    assert b"https://g-e-a.dk/sitemap.xml" in robots
                    assert b"User-agent: OAI-SearchBot\nDisallow:\n" in robots
                    assert b"User-agent: GPTBot\nDisallow: /" in robots
                for target in ("","om-gea.php","privatliv.php","ejendomsservice.php","groen-pleje.php","anlaeg-og-brolaegning.php"):
                    with urlopen(base+target) as response:
                        html=response.read().decode()
                    assert 'content="index, follow"' in html
                    assert f'rel="canonical" href="https://g-e-a.dk/{target}"' in html
                    assert '%%GEA_SEO_' not in html
                    if not target:
                        assert 'application/ld+json' in html and 'Porschevej 14' in html and 'Hovedvejen 7' in html
                        assert 'aggregateRating' not in html
                    if target in ("ejendomsservice.php","groen-pleje.php","anlaeg-og-brolaegning.php"):
                        import re
                        records=[json.loads(raw) for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html)]
                        assert len(records)==1 and records[0]["@type"]=="Service"
                        assert records[0]["provider"]["@id"]=="https://g-e-a.dk/#gea"
                        assert html.count('class="faq-item"')==4
                        assert "FAQPage" not in html
                config_file.write_text("<?php return ['indexing'=>true,'allow_ai_training'=>true];")
                with urlopen(base+"robots.php") as response:
                    assert b"User-agent: GPTBot\nDisallow: /" not in response.read()
            finally:
                config_file.write_text(original_config)
            browser.close()
    except Exception:
        log.seek(0)
        print(log.read()[-6000:])
        raise
    finally:
        server.terminate()
        server.wait(timeout=10)
        log.close()
        smtp.stop()
