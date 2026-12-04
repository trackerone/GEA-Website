"""Build a self-contained static GitHub Pages preview."""
from pathlib import Path
from html import escape
from PIL import Image, ImageOps
import shutil
import json
import hashlib
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
(OUT / "images").mkdir()
originals = ROOT / "assets/images/originals"
# Provisional selection based on source-page provenance; refine after visual review.
widths = {}
photos = {
    "hero-1": "2025/03/Forside-scaled.jpg",
    "hero-2": "2025/03/Ejendomsservice-scaled.jpg",
    "hero-3": "2025/02/421937580_784211610404564_8772938183902243682_n.jpg",
    "hero-4": "2026/06/GEA-Groen-Ejendomsservice-Anlaegsgartner-11.jpg",
    "property": "2025/03/Ejendomsservice-scaled.jpg",
    "green": "2025/02/425500235_781750383984020_5895016660366392589_n.jpg",
    "paving": "2026/06/GEA-Groen-Ejendomsservice-Anlaegsgartner-11.jpg",
    "about-turf": "2025/03/423863433_781750130650712_9208690965680738689_n-1.jpg",
    "about-paving": "2025/03/96381610_3066711333349801_6573453700000382976_n.jpg",
    "about-planting": "2025/02/132326818_3698149516872643_8669711987228577453_n.jpg",
}
for name, source in photos.items():
    with Image.open(originals / source) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        for width in ((768, 1600) if name.startswith("hero") else (640, 1000)):
            copy = image.copy()
            copy.thumbnail((width, width), Image.Resampling.LANCZOS)
            copy.save(OUT / "images" / f"{name}-{width}.webp", "WEBP", quality=82, method=6)
            widths[(name,width)] = copy.width

# Gallery content is controlled entirely by the editable folders.
from gallery import build_gallery
legacy_aliases = json.loads((ROOT / "docs/gallery-legacy-aliases.json").read_text(encoding="utf-8"))
gallery_data = build_gallery(ROOT / "assets/gallery", OUT / "images", legacy_aliases)
(OUT / "gallery.json").write_text(json.dumps(gallery_data), encoding="utf-8")
print("Gallery:", {key:len(value) for key,value in gallery_data.items()})

def photo_count(key):
    count = len(gallery_data[key])
    return f"{count} billede" if count == 1 else f"{count} billeder"

for name, source, size in [
    ("logo.png", "2025/02/GEA-Logo-fuld-transparant.png", 400),
    ("logo-header.png", "2025/02/GEA-Logo-fuld-transparant.png", 400),
    ("dag-logo.png", "brand/danske-anlaegsgartnere.png", 187),
    ("favicon.png", "2025/02/GEA-Fav.png", 64),
    ("about-guarantee.png", "2025/02/download.png", 210),
    ("about-gazelle.png", "2025/02/nyh_24-7838478d.jpeg", 260),
    ("about-golf.png", "2025/02/Picture11.jpg", 204),
    ("about-trustpilot.png", "2025/02/Trustpilot-Logo.jpg", 260),
    ("about-facebook.png", "2025/02/Facebook_Logo_Primary.png", 64),
]:
    with Image.open(originals / source) as original:
        image = original.convert("RGBA")
        image.thumbnail((size, size), Image.Resampling.LANCZOS)
        image.save(OUT / "images" / name, optimize=True)
asset_names = {}
for file in ("style.css", "site.js"):
    source = ROOT / "site" / file
    digest = hashlib.sha256(source.read_bytes()).hexdigest()[:12]
    name = f"{source.stem}-{digest}{source.suffix}"
    shutil.copyfile(source, OUT / name)
    asset_names[file] = name
    # A cached HTML document can still reference an older hashed asset.
    # Preserve all previously published versions, without changing their bytes.
    commits = subprocess.check_output(
        ["git", "log", "--format=%H", "--", f"site/{file}"], cwd=ROOT, text=True
    ).splitlines()
    for commit in commits:
        old = subprocess.run(
            ["git", "show", f"{commit}:site/{file}"], cwd=ROOT,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
        )
        if old.returncode:
            continue
        old_digest = hashlib.sha256(old.stdout).hexdigest()[:12]
        (OUT / f"{source.stem}-{old_digest}{source.suffix}").write_bytes(old.stdout)
    shutil.copyfile(source, OUT / file)
build_revision = os.environ.get("GITHUB_SHA") or subprocess.check_output(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
).strip()

(OUT / ".nojekyll").touch()
# Allow crawlers to read the noindex meta tag rather than blocking access via robots.txt.
(OUT / "robots.txt").write_text("User-agent: *\nDisallow:\n\nUser-agent: GPTBot\nDisallow: /\n", encoding="utf-8")

def icon(name):
    paths = {
        "building": '<path d="M3 21h18M5 21V7l9-4v18M14 9l5 2v10M8 10v2m0 3v2m3-7v2m0 3v2"/>',
        "leaf": '<path d="M20 4c-8 0-15 4-15 11a5 5 0 0 0 5 5c7 0 10-8 10-16ZM4 21l10-10"/>',
        "paving": '<path d="M3 4h18v16H3zM3 9h18M3 15h18M9 4v5m6 0v6m-6 0v5"/>',
        "phone": '<path d="m6 3 4 5-3 3c2 3 3 4 6 6l3-3 5 4-1 3C10 22 2 14 3 4Z"/>',
        "star": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9Z"/>',
        "trophy": '<path d="M8 3h8v8a4 4 0 0 1-8 0V3ZM8 5H4v2a4 4 0 0 0 4 4m8-6h4v2a4 4 0 0 1-4 4m-4 4v5m-5 1h10"/>',
        "flag": '<path d="M5 22V3m0 1c4-4 8 4 15 0v11c-7 4-11-4-15 0"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
    }
    return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">' + paths[name] + '</svg>'

def img(name, alt="", hero=False, first=False, lead=False):
    a,b = (768,1600) if hero else (640,1000)
    sizes = "(min-width: 1400px) and (orientation: landscape) 70vw, 100vw" if hero else "(max-width: 900px) 100vw, (min-width: 1400px) and (orientation: landscape) 23vw, 34vw"
    if lead:
        sizes = "(max-width: 700px) 100vw, (min-width: 1400px) and (orientation: landscape) 33vw, 45vw"
    priority = 'fetchpriority="high"' if first else ('loading="eager" fetchpriority="low"' if hero else 'loading="lazy"')
    candidates = f"images/{name}-{a}.webp {widths[(name,a)]}w"
    if widths[(name,b)] > widths[(name,a)]:
        candidates += f", images/{name}-{b}.webp {widths[(name,b)]}w"
    return f'<img src="images/{name}-{a}.webp" srcset="{candidates}" sizes="{sizes}" alt="{escape(alt)}" {priority} decoding="async">'

contact = """
<dialog id="contact" aria-labelledby="contact-title">
  <div class="dialog-head"><h2 id="contact-title">Tal med Kim om din opgave</h2><button type="button" class="close" aria-label="Luk kontaktformular">×</button></div>
  <p>Ring på <a href="tel:+4528969860">28 96 98 60</a> eller skriv til <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a>.</p>
  <p class="preview-note" id="preview-note">Testversion: formularen sender ikke oplysninger. Du kan prøve layoutet uden at indtaste rigtige personoplysninger.</p>
  <form id="contact-form" method="dialog" aria-describedby="preview-note">
    <div class="form-grid"><label>Navn *<input required name="name" autocomplete="name"></label><label>Virksomhed<input name="company" autocomplete="organization"></label><label>E-mail *<input type="email" required name="email" autocomplete="email"></label><label>Telefon<input type="tel" name="phone" autocomplete="tel"></label><label>Postnummer<input name="postcode" inputmode="numeric" autocomplete="postal-code"></label><label>Ydelse<select name="service"><option value="">Vælg ydelse</option><option>Fast serviceaftale</option><option>Ejendomsservice</option><option>Grøn pleje</option><option>Brolægning og anlæg</option><option>Andet</option></select></label></div>
    <label>Beskriv din opgave *<textarea name="message" required rows="4"></textarea></label>
    <p class="small">Se <a href="privatliv.html">privatliv og kontakt</a>.</p>
    <button type="submit" class="btn">Afprøv formular</button>
    <p role="status" id="form-status"></p>
  </form>
</dialog>"""

# Only expose film controls once the corresponding MP4 has been uploaded.
film_specs = {
    "kim": ("moed-kim.mp4", "Mød Kim", "0:40"),
    "anlaeg": ("anlaeg-brolaegning.mp4", "Se anlægsfilm", "0:20"),
}
films = {}
for key, (filename, title, duration) in film_specs.items():
    source = ROOT / "assets/videos" / filename
    if source.is_file():
        (OUT / "videos").mkdir(exist_ok=True)
        shutil.copyfile(source, OUT / "videos" / filename)
        films[key] = (filename, title, duration)
    else:
        raise FileNotFoundError(f"Required GEA film missing: {source}")

def film_button(key, extra_class=""):
    if key not in films:
        return ""
    filename, title, duration = films[key]
    return f'<button type="button" class="film-button {extra_class}" data-film="{key}" aria-haspopup="dialog"><span class="film-play" aria-hidden="true">▶</span> {title} <span class="film-duration">· {duration}</span></button>'

def film_popup(body):
    selected = {key: value for key, value in films.items() if f'data-film="{key}"' in body}
    if not selected:
        return ""
    videos = "".join(f'<video hidden controls playsinline preload="none" data-film-player="{key}" data-title="{escape(title)}" aria-label="{escape(title)}"><source src="videos/{filename}" type="video/mp4">Din browser kan ikke afspille filmen. <a href="videos/{filename}">Åbn MP4</a>.</video>' for key,(filename,title,duration) in selected.items())
    return f'<dialog id="film-dialog" aria-labelledby="film-title"><div class="dialog-head"><h2 id="film-title">Film fra GEA</h2><button type="button" class="close" aria-label="Luk film">×</button></div><div class="film-stage">{videos}</div><p id="film-status" role="status"></p></dialog>'

def layout(title, description, body, page):
    return f"""<!doctype html>
<html lang="da">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><meta name="description" content="{escape(description)}">
<meta name="gea-build" content="{build_revision}"><title>{escape(title)}</title><link rel="icon" href="images/favicon.png"><link rel="stylesheet" href="{asset_names['style.css']}"><script src="{asset_names['site.js']}" defer></script>
</head><body class="{page}">
<a class="skip" href="#main">Gå til indhold</a>
<header class="header"><a class="brand" href="index.html" aria-label="GEA – forside"><img src="images/logo-header.png?v=20261203-crop" alt="GEA Grøn – Din Havepartner" width="160" height="76"></a><span class="header-specialties">Ejendomsservice <span>&amp;</span> Anlægsgartner</span>
<nav aria-label="Hovedmenu"><a href="index.html">Forside</a><a href="om-gea.html">Om GEA</a><button type="button" class="nav-contact" data-contact aria-haspopup="dialog">Kontakt</button></nav></header>
{body}
<footer class="footer" id="kontaktoplysninger"><div><strong>Kontakt GEA</strong><a class="footer-phone" href="tel:+4528969860">28 96 98 60</a></div><div class="footer-contact"><a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a></div><div class="address">GEA · Porschevej 14, 7100 Vejle<br>Hovedvejen 7, 5500 Middelfart<br><a href="privatliv.html">Privatliv &amp; kontakt</a> <span class="preview-label">· Testversion</span></div></footer>
{contact}{film_popup(body)}</body></html>"""

services = [
    ("property","building","Ejendomsservice","Faste aftaler til virksomheder, boligforeninger, institutioner og private. Vi planlægger pasning af udearealer og fællesarealer ud fra ejendommens behov.","serviceaftaler"),
    ("green","leaf","Grøn pleje","Græsslåning, hækklipning, beskæring og pleje af bede. Vi hjælper med private haver og grønne fællesarealer – som enkeltopgaver eller løbende vedligeholdelse.","groen-pleje"),
    ("paving","paving","Anlæg & brolægning","Terrasser, indkørsler og belægninger til erhverv og private. Vi afklarer materialer, underlag og funktion, så anlægsarbejdet passer til arealets anvendelse.","anlaeg"),
]
service_routes = {"property":"ejendomsservice.html","green":"groen-pleje.html","paving":"anlaeg-og-brolaegning.html"}
cards = "".join(f'<article class="service-card" id="{anchor}"><button type="button" class="gallery-trigger" data-gallery="{photo}" aria-label="Åbn galleri: {escape(name)} – {photo_count(photo)}" aria-haspopup="dialog"><span class="gallery-cover">{img(photo)}<span class="gallery-badge" aria-hidden="true">▧ Se {photo_count(photo)}</span></span><span class="card-copy">{icon(symbol)}<span class="card-text"><span class="card-title">{escape(name)}</span><span class="card-description">{escape(desc)}</span></span><span class="card-arrow" aria-hidden="true">↗</span></span></button>' + f'<a class="services-link card-service-link" href="{service_routes[photo]}">Læs om {escape(name.lower())} <span aria-hidden="true">↗</span></a></article>' for photo,symbol,name,desc,anchor in services)
gallery_dialog = """
<dialog id="gallery" aria-labelledby="gallery-title">
  <div class="dialog-head"><h2 id="gallery-title">Galleri</h2><button type="button" class="close" aria-label="Luk galleri">×</button></div>
  <div class="gallery-stage"></div>
  <div class="gallery-controls"><button type="button" data-gallery-prev aria-label="Forrige galleribillede">‹</button><span id="gallery-count" role="status" aria-live="polite"></span><button type="button" data-gallery-next aria-label="Næste galleribillede">›</button></div>
  <p id="gallery-error" role="status"></p>
</dialog>""" + '<script type="application/json" id="gallery-data">' + json.dumps(gallery_data) + "</script>"

slides = "".join(f'<div class="slide">{img("hero-"+str(i), hero=True, first=i==1)}</div>' for i in range(1,5))
trust = f"""<aside class="trust" aria-label="Derfor GEA">
<div id="gazelle">{icon("trophy")}<span><strong>Børsen Gazelle</strong><small>2017</small></span></div>
<div id="sponsor">{icon("flag")}<span><strong>Vejen Golfklub</strong><small>Stolt sponsor</small></span></div>
<a id="anmeldelser" href="https://dk.trustpilot.com/review/www.g-e-a.dk">{icon("star")}<span><strong>Trustpilot 4,7 / 5</strong><small>Se anmeldelser</small></span></a>
<div>{icon("clock")}<span><strong>Erfaring siden 2008</strong><small>Grønne og grå løsninger</small></span></div>
<a id="garantivilkaar" class="trust-membership" href="https://www.xn--hndvrkergaranti-hlbu.dk/" aria-label="Håndværkergaranti – læs vilkårene"><img class="association-logo" src="images/about-guarantee.png" alt="Håndværkergaranti" width="210" height="165"><span><small>Se garantivilkår</small></span></a>
</aside>"""
home = f"""<main id="main" class="home-main">
<section class="hero" aria-label="GEA i billeder">
<div class="slides" id="slides" aria-hidden="true">{slides}</div>
<div class="hero-shade"></div><div class="hero-copy"><p class="eyebrow">GEA · Grøn ejendomsservice &amp; anlægsgartner</p>
<h1>Fast ejendomsservice til erhverv og private <span>i hele Region Syddanmark</span></h1>
<p class="intro">GEA samler ejendomsservice, grøn pleje og anlægsarbejde hos én samarbejdspartner. Med base i Vejle og Middelfart tilbyder vi faste serviceaftaler og enkeltopgaver i hele Region Syddanmark, tilpasset ejendommen, sæsonen og dine behov.</p>
<div class="hero-actions"><button class="btn hero-btn" data-contact>Tal med Kim om en aftale <span aria-hidden="true">↗</span></button>{film_button("kim")}{film_button("anlaeg")}</div></div>
<div class="slider-controls" aria-label="Billedslider"><button type="button" data-prev aria-label="Forrige billede">‹</button><div class="dots">{''.join(f'<button type="button" data-slide="{i}" aria-label="Vis billede {i+1}" aria-pressed="{"true" if i==0 else "false"}"></button>' for i in range(4))}</div><button type="button" data-next aria-label="Næste billede">›</button><button type="button" data-pause aria-label="Sæt billedskift på pause" aria-pressed="false">Ⅱ</button></div>
</section>
<section class="service-section" id="kompetencer" aria-labelledby="services-title"><div class="section-head"><h2 id="services-title">Tre stærke kompetencer</h2><div class="section-actions"><button type="button" class="gallery-all" data-gallery="all">Se hele galleriet <span aria-hidden="true">↗</span></button></div></div><div class="service-grid">{cards}</div><p class="home-local">Faguddannede ejendomsserviceteknikere og anlægsgartnere med over 15 års brancheerfaring. Fra Trekantområdet og Fyn til resten af Region Syddanmark – <a href="om-gea.html">læs om GEA og vores faglighed</a>.</p></section>
{trust}{gallery_dialog}</main>"""
about = f"""<main id="main" class="about-page"><div class="about-content"><div class="about-grid">
<section class="about-hero" aria-labelledby="about-title">
<figure class="about-photo">{img("hero-4","Brolægning og grønne udearealer udført af GEA",hero=True,first=True)}</figure>
<div class="about-intro"><p class="eyebrow">Om GEA</p><h1 id="about-title">Faglighed, erfaring <span>og ordentlighed</span></h1>
<p class="lede">GEA Grøn Ejendomsservice &amp; Anlægsgartner løser store og små opgaver for virksomheder, grundejerforeninger, institutioner og private i hele Region Syddanmark.</p>
<div id="moed-kim"><div class="about-actions">{film_button("kim")}<a class="film-button" href="https://www.linkedin.com/in/kimolsengea" rel="noopener noreferrer"><span class="social-mark" aria-hidden="true">in</span> LinkedIn ↗</a><a class="film-button" href="https://www.facebook.com/profile.php?id=100064471968807&amp;sk=photos" rel="noopener noreferrer"><img class="social-image" src="images/about-facebook.png" alt="" width="20" height="20"> Facebook ↗</a></div></div></div></section>
<div class="about-detail-row">
<section id="vaerdier" class="about-section"><h2>Vores principper</h2><p class="principle-intro">Vi tilpasser vores indsats til jeres individuelle behov.</p><div class="about-values">
<article>{icon("building")}<div><h3>Service</h3><p>God service og et tæt samarbejde.</p></div></article>
<article>{icon("star")}<div><h3>Pris</h3><p>En konkurrencedygtig pris tilpasset opgaven.</p></div></article>
<article>{icon("leaf")}<div><h3>Kvalitet</h3><p>Den rette kvalitet og omhyggelig udførelse.</p></div></article>
<article>{icon("clock")}<div><h3>Levering</h3><p>Arbejdet udføres til aftalt tid.</p></div></article>
</div></section>
<section id="garanti" class="about-section"><h2>Din tryghed</h2><div class="about-assurance"><p>Vi lægger vægt på klare aftaler om arbejdets omfang, pris og levering. GEA er omfattet af Håndværkergaranti for private forbrugere efter ordningens gældende vilkår.</p><p><a href="#garantivilkaar">Se Håndværkergaranti og vilkår i bjælken nedenfor.</a></p></div></section>
<section id="faglighed" class="about-section"><h2>Faglighed</h2><p>Vores faguddannede ejendomsserviceteknikere og anlægsgartnere har over 15 års brancheerfaring.</p><p>Vi leverer omhyggeligt håndværk til konkurrencedygtige priser – fra enkeltopgaver til faste aftaler i Trekantområdet, på Fyn, i Sydvestjylland og Sønderjylland.</p><p>Følg vores inspiration og kundecases på Facebook.</p><p id="virksomhedsoplysninger" class="about-cvr">CVR: 39009307</p></section>
</div></div></div>{trust}</main>"""
privacy = """<main id="main" class="inner"><p class="eyebrow">Testversion</p><h1>Privatliv og kontakt</h1><p>Dette er en offentlig design- og funktionstest på GitHub Pages. Kontaktformularen sender ikke oplysninger og er ikke tilsluttet en mailtjeneste. Indtast ikke rigtige personoplysninger i testformularen.</p><p>Ved direkte kontakt via telefon eller e-mail skal GEA håndtere henvendelsen. GitHub leverer testhosting. Der anvendes ingen analyseværktøjer eller tredjepartsindlejringer i denne version.</p><p>Den endelige privatlivspolitik skal færdiggøres, når kontaktformularens produktionsløsning og hosting er besluttet.</p><p>GEA · Porschevej 14, 7100 Vejle<br>Hovedvejen 7, 5500 Middelfart · <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a></p></main>"""
pages = [
    ("index.html","GEA | Ejendomsservice, anlæg og brolægning i Region Syddanmark","Fast ejendomsservice til erhverv og private i hele Region Syddanmark. Grøn pleje, brolægning og anlæg. Tal med Kim.",home,"home"),
    ("om-gea.html","Om GEA | Grøn ejendomsservice og anlægsgartner","GEA i Vejle og Middelfart: faguddannede anlægsgartnere og ejendomsserviceteknikere til erhverv og private i Region Syddanmark.",about,"about-view"),
    ("privatliv.html","Privatliv og kontakt | GEA","Information om GEA's testhjemmeside og kontakt.",privacy,"subpage"),
]
# Substantive service pages, separate from the compact homepage and its galleries.
service_details = [
    ("ejendomsservice", "property", "Ejendomsservice og faste serviceaftaler i Vejle og Middelfart",
     "Ejendomsservice og serviceaftaler i Vejle & Middelfart | GEA",
     "GEA tilbyder ejendomsservice og faste serviceaftaler til erhverv, boligforeninger og private fra Vejle og Middelfart.",
     "Få en fast samarbejdspartner til den løbende pasning af ejendommens udearealer. GEA tilpasser opgaver og hyppighed til den enkelte ejendom, så udendørsarealer fremstår velholdte året rundt.",
     [
       ("Faste aftaler til virksomheder og boligforeninger", "En serviceaftale gør det lettere at planlægge tilbagevendende opgaver og samle ansvaret hos én leverandør. Vi afstemmer de konkrete opgaver, forventninger til kvalitet og intervaller med jer. Det kan eksempelvis være pleje af fællesarealer, græsslåning, ukrudtsbekæmpelse og løbende vedligeholdelse af belægninger."),
       ("Ejendommens praktiske vedligeholdelse", "GEA kan hjælpe med praktiske ejendomsopgaver som rensning af tagrender, algebekæmpelse og flyttesyn. Vi aftaler omfanget ud fra ejendommens behov. Grøn pleje og anlægsarbejde kan kombineres med den løbende service, så forskellige opgaver kan planlægges samlet."),
       ("Ejendomsservice til private", "Har du brug for hjælp til vedligeholdelse omkring din bolig, kan GEA blandt andet hjælpe med tagrender, algebekæmpelse og udearealer. Vi aftaler, om opgaven skal løses én gang eller løbende."),
       ("Vintervedligeholdelse", "Snerydning og glatførebekæmpelse kan indgå efter nærmere aftale om arealer, adgangsforhold, responstid og omfang. Kontakt os, hvis I ønsker at samle sommer- og vintervedligeholdelsen hos samme leverandør.")
     ]),
    ("groen-pleje", "green", "Grøn pleje af haver og fællesarealer",
     "Grøn pleje, hækklipning og træfældning | GEA",
     "Grøn vedligeholdelse, græsslåning, beskæring og pleje af udearealer for virksomheder, foreninger og private. Kontakt GEA.",
     "Velplejede grønne områder giver et godt førstehåndsindtryk af en ejendom. GEA hjælper med den løbende vedligeholdelse af græs, beplantning og fællesarealer, både som enkeltopgaver og som en del af en fast aftale.",
     [
       ("Græsslåning og pleje af grønne fællesarealer", "Vi tilpasser plejen til arealernes anvendelse og årstiden. Græsslåning og vertikalskæring kan indgå i vedligeholdelsen af græsarealer ved erhvervsejendomme, institutioner og boligforeninger."),
       ("Hækklipning, beskæring og træarbejde", "GEA tilbyder beskæring af træer og buske, hækklipning og træfældning efter aftale. Omfanget fastlægges ud fra beplantning, adgangsforhold og den ønskede vedligeholdelsesstandard."),
       ("Hjælp til den private have", "Som haveejer kan du få hjælp til hækklipning, græsslåning, beskæring og træfældning efter aftale. Vi tager udgangspunkt i havens størrelse, beplantning og dine ønsker – både ved en enkelt opgave og ved tilbagevendende pleje."),
       ("Ukrudtsbekæmpelse og sæsonpleje", "Lugning, ukrudtsbekæmpelse og pasning af bede kan planlægges gennem sæsonen. Vi afklarer metode og behov med kunden, så grøn pleje passer til ejendommens anvendelse. Ønsker I en fast løsning, kan opgaverne samles med ejendomsservice.")
     ]),
    ("anlaeg-og-brolaegning", "paving", "Brolægning og anlægsarbejde til erhverv og private",
     "Brolægning i Vejle, Middelfart og Trekantområdet | GEA",
     "GEA udfører brolægning og anlægsarbejde for erhverv og private i Region Syddanmark. Belægninger i betonsten, klinker og granit.",
     "GEA udfører gråt anlæg og brolægning med fokus på funktion, materialevalg og omhyggelig udførelse. Vi hjælper både virksomheder og private med at etablere eller forny udearealer.",
     [
       ("Belægninger til erhvervsarealer og private ejendomme", "Fra adgangsveje, indgangspartier og gangarealer til terrasser og indkørsler. Vi afstemmer belægningens anvendelse, belastning og det ønskede udtryk, så løsningen passer til opgaven."),
       ("Ny terrasse eller indkørsel ved din bolig", "Skal haven have en ny terrasse, eller trænger indkørslen til en ny belægning? Vi afklarer materialer, areal, underlag og adgang med dig, så projektet passer til boligen og den måde, du bruger udearealerne på."),
       ("Materialevalg: betonsten, klinker og granit", "Valg af sten og belægning har betydning for både udtryk, anvendelse og den efterfølgende vedligeholdelse. Vi tager udgangspunkt i jeres ønsker og de praktiske forhold på stedet, når løsningen planlægges."),
       ("Underlag, fald og afvanding", "En velfungerende belægning kræver et egnet underlag og hensyn til terræn og overfladevand. Vi afklarer opbygning, gravearbejde og afvanding i forhold til projektet. Eventuelle autorisationskrævende arbejder skal aftales særskilt med en relevant autoriseret virksomhed.")
     ]),
]
# M4: answer genuine customer questions in visible HTML, without AI-only content.
service_faq = {
    "ejendomsservice": [
        ("Hvem tilbyder fast ejendomsservice i Region Syddanmark?", "GEA Grøn Ejendomsservice & Anlægsgartner tilbyder faste serviceaftaler til erhverv, boligforeninger, institutioner og private. GEA har aktive adresser i Vejle og Middelfart og aftaler dækningen af den konkrete ejendom med kunden."),
        ("Hvad kan en fast ejendomsserviceaftale omfatte?", "En aftale kan omfatte tilbagevendende græsslåning, pleje af fællesarealer, ukrudtsbekæmpelse, vedligeholdelse af belægninger og vintervedligeholdelse. Opgaver, hyppighed og responstid aftales individuelt."),
        ("Kan vi samle grøn pleje, brolægning og ejendomsservice hos GEA?", "Ja. GEA arbejder med alle tre kompetencer. En kombination af løbende service og særskilte anlægsopgaver kan aftales med Kim ud fra ejendommens behov."),
        ("Hvordan får vi et tilbud på ejendomsservice?", "Kontakt Kim med ejendommens adresse, arealer, ønskede opgaver og forventet frekvens. GEA kan derefter afklare omfang og pris; der er ikke én standardpris for alle ejendomme."),
    ],
    "groen-pleje": [
        ("Hvem kan vedligeholde grønne arealer for virksomheder og boligforeninger?", "GEA tilbyder grøn pleje til virksomheder, boligforeninger, institutioner og private. Opgaver kan omfatte græsslåning, hækklipning, beskæring og ukrudtsbekæmpelse."),
        ("Kan grøn vedligeholdelse aftales som fast service?", "Ja. Grøn pleje kan indgå i en fast serviceaftale med opgaver og intervaller tilpasset arealernes anvendelse og årstiden."),
        ("Tilbyder GEA beskæring og træfældning?", "GEA tilbyder beskæring og træfældning efter nærmere aftale. Beplantning, adgangsforhold og arbejdets omfang skal afklares før udførelse."),
        ("Hvor udfører GEA grøn pleje?", "GEA tilbyder grøn pleje i hele Region Syddanmark med adresser på Porschevej 14 i Vejle og Hovedvejen 7 i Middelfart. Den konkrete opgave og besøgsplan aftales med kunden."),
    ],
    "anlaeg-og-brolaegning": [
        ("Hvem udfører brolægning og anlægsarbejde i Region Syddanmark?", "GEA udfører brolægning og gråt anlæg for erhverv og private. Virksomheden har adresser i Vejle og Middelfart og aftaler opgaver i regionen med den enkelte kunde."),
        ("Hvilke belægninger arbejder GEA med?", "GEA arbejder med blandt andet betonsten, klinker og granit. Materialevalget afhænger af arealets anvendelse, belastning og det ønskede udtryk."),
        ("Hvad skal vi afklare før et brolægningsprojekt?", "Arealets størrelse, adgangsforhold, forventet belastning, eksisterende underlag, terræn og afvanding er relevante for planlægning og pris. Autorisationskrævende arbejder skal aftales særskilt med en relevant autoriseret virksomhed."),
        ("Kan GEA også vedligeholde udearealer efter et anlægsprojekt?", "GEA tilbyder både anlægsarbejde og løbende ejendomsservice. Muligheden for en efterfølgende serviceaftale afklares sammen med anlægsopgaven."),
    ],
}
service_local = {
    "ejendomsservice": ("Fra vores adresser i Vejle og Middelfart tilbyder vi ejendomsservice i hele Region Syddanmark. For virksomheder og ejendomsadministratorer i Trekantområdet og på Fyn planlægger vi opgaver og besøgsintervaller ud fra den enkelte ejendom.", "Få et tilbud på en fast serviceaftale", "Fortæl Kim om ejendommens adresse, udearealer og de opgaver, I ønsker løst. Sammen afklarer vi serviceomfang, intervaller og pris.", "Fast serviceaftale", "Billeder fra GEA's ejendomsservice"),
    "groen-pleje": ("GEA tilbyder grøn pleje i hele Region Syddanmark med udgangspunkt i Vejle og Middelfart. Fra haver på Vestfyn til grønne fællesarealer i Trekantområdet tilpasses plejen sæsonen, beplantningen og kundens behov.", "Få hjælp til haven eller de grønne arealer", "Beskriv, hvad der skal klippes, beskæres eller vedligeholdes, og om du ønsker en enkelt opgave eller løbende pleje. Kontakt Kim, så vi kan afklare en løsning.", "Grøn pleje", "Billeder fra GEA's grønne arbejde"),
    "anlaeg-og-brolaegning": ("GEA tilbyder brolægning og anlægsarbejde i hele Region Syddanmark fra Vejle og Middelfart. Vi hjælper med projekter i blandt andet Fredericia, Kolding og på Vestfyn, hvor arealets brug og underlag er afgørende for planlægningen.", "Tal med Kim om dit anlægsprojekt", "Send gerne oplysninger om arealets størrelse, den ønskede belægning og hvordan arealet skal bruges. Så kan vi afklare projektets omfang og næste skridt.", "Brolægning og anlæg", "Billeder fra GEA's anlægsarbejde"),
}
def service_thumbnails(group, label):
    return "".join(f'<button type="button" class="service-thumb" data-gallery="{group}" data-gallery-index="{i}" aria-label="Åbn {escape(label)} – billede {i+1}" aria-haspopup="dialog"><img src="{escape(url.replace(".webp","-thumb.webp"))}" alt="{escape(label)} – billede {i+1}" loading="lazy" decoding="async" width="480" height="360"></button>' for i,url in enumerate(gallery_data[group])) or '<p>Der er endnu ingen billeder i dette galleri.</p>'

for slug, photo, heading, title, description, intro, sections in service_details:
    local, cta_title, cta_text, form_service, gallery_title = service_local[slug]
    faq_html = "".join(f'<div class="faq-item"><h3>{escape(q)}</h3><p>{escape(a)}</p></div>' for q,a in service_faq[slug])
    sections_html = "".join(f'<section><h2>{escape(h)}</h2><p>{escape(p)}</p></section>' for h,p in sections)
    related = " · ".join(f'<a href="{other}.html">{escape(label)}</a>' for other,_,label,*_ in service_details if other != slug)
    body = f"""<main id="main" class="inner service-detail">
<p class="eyebrow">GEA · Kompetencer</p><h1>{escape(heading)}</h1>
<div class="service-lead"><div><p class="lede">{escape(intro)}</p><p>{escape(local)}</p></div>{img(photo,gallery_title,lead=True)}</div>
<div class="service-explanation">{sections_html}</div>
<section class="service-gallery" aria-labelledby="service-gallery-title"><h2 id="service-gallery-title">{escape(gallery_title)}</h2><p>Se GEA's egne billeder. Vælg et billede for at åbne galleriet i stor visning.</p><div class="service-thumbnails">{service_thumbnails(photo,gallery_title)}</div></section>
<section class="service-cta"><h2>{escape(cta_title)}</h2><p>{escape(cta_text)}</p><button class="btn" type="button" data-contact data-service="{escape(form_service)}">{escape(cta_title)} ↗</button><p>Ring på <a href="tel:+4528969860">28 96 98 60</a> eller skriv til <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a>.</p></section>
<section class="service-faq" aria-labelledby="faq-title"><h2 id="faq-title">Spørgsmål og svar om {escape(heading.lower())}</h2><div class="faq-grid">{faq_html}</div></section>
<section class="related-services"><h2>Andre kompetencer</h2><p>{related} · <a href="om-gea.html">Om GEA</a></p></section></main>{trust}{gallery_dialog}"""
    pages.append((slug+".html",title,description,body,"subpage"))
for filename,title,desc,body,cls in pages:
    (OUT / filename).write_text(layout(title,desc,body,cls),encoding="utf-8")
# GitHub Pages cannot issue HTTP redirects. Preserve old bookmarks with a tiny
# compatibility document; never expose this as a separate content page.
(OUT / "ydelser.html").write_text("""<!doctype html><html lang="da"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="2;url=index.html#kompetencer"><title>GEA – Vores kompetencer</title><script>const anchors=["#serviceaftaler","#groen-pleje","#anlaeg","#kompetencer"];location.replace("index.html"+(anchors.includes(location.hash)?location.hash:"#kompetencer"));</script></head><body><p>Siden er flyttet. <a href="index.html#kompetencer">Se vores kompetencer</a>.</p></body></html>""",encoding="utf-8")
print("Built", len(pages), "pages and",len(list((OUT/"images").iterdir())),"image derivatives.")
