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
    ("logo-header.png", "2025/02/GEA-logo-simpel-1.png", 400),
    ("dag-logo.png", "brand/danske-anlaegsgartnere.png", 187),
    ("favicon.png", "2025/02/GEA-Fav.png", 64),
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
(OUT / "robots.txt").write_text("User-agent: *\nDisallow:\n", encoding="utf-8")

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

def img(name, alt="", hero=False, first=False):
    a,b = (768,1600) if hero else (640,1000)
    sizes = "100vw" if hero else "(max-width: 700px) 100vw, 34vw"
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
<header class="header"><a class="brand" href="index.html" aria-label="GEA – forside"><img src="images/logo-header.png" alt="GEA Grøn Ejendomsservice og Anlægsgartner" width="124" height="64"></a>
<nav aria-label="Hovedmenu"><a href="ydelser.html#serviceaftaler">Serviceaftaler</a><a href="ydelser.html#groen-pleje">Grøn pleje</a><a href="ydelser.html#anlaeg">Anlæg &amp; brolægning</a><a href="om-gea.html">Om GEA</a></nav>
<a class="btn call" href="tel:+4528969860">{icon("phone")} Ring til Kim</a></header>
{body}
<footer class="footer"><div><strong>Skal vi se på jeres ejendom?</strong><a class="footer-phone" href="tel:+4528969860">28 96 98 60</a></div><div class="footer-contact"><button class="btn" data-contact>Få et tilbud <span aria-hidden="true">↗</span></button><a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a></div><div class="address">GEA · Porschevej 14, 7100 Vejle<br>Hovedvejen 7, 5500 Middelfart<br><a href="privatliv.html">Privatliv &amp; kontakt</a> <span class="preview-label">· Testversion</span></div></footer>
{contact}{film_popup(body)}</body></html>"""

services = [
    ("property","building","Ejendomsservice","Faste serviceaftaler til erhverv og private.","serviceaftaler"),
    ("green","leaf","Grøn pleje","Pleje og vedligeholdelse af grønne områder.","groen-pleje"),
    ("paving","paving","Anlæg & brolægning","Gråt anlæg, belægninger og anlægsarbejde.","anlaeg"),
]
cards = "".join(f'<article class="service-card"><button type="button" class="gallery-trigger" data-gallery="{photo}" aria-label="Åbn galleri: {escape(name)} – {photo_count(photo)}" aria-haspopup="dialog"><span class="gallery-cover">{img(photo)}<span class="gallery-badge" aria-hidden="true">▧ Se {photo_count(photo)}</span></span><span class="card-copy">{icon(symbol)}<span class="card-text"><span class="card-title">{escape(name)}</span><span class="card-description">{escape(desc)}</span></span><span class="card-arrow" aria-hidden="true">↗</span></span></button>' + "</article>" for photo,symbol,name,desc,anchor in services)
gallery_dialog = """
<dialog id="gallery" aria-labelledby="gallery-title">
  <div class="dialog-head"><h2 id="gallery-title">Galleri</h2><button type="button" class="close" aria-label="Luk galleri">×</button></div>
  <div class="gallery-stage"></div>
  <div class="gallery-controls"><button type="button" data-gallery-prev aria-label="Forrige galleribillede">‹</button><span id="gallery-count" role="status" aria-live="polite"></span><button type="button" data-gallery-next aria-label="Næste galleribillede">›</button></div>
  <p id="gallery-error" role="status"></p>
</dialog>""" + '<script type="application/json" id="gallery-data">' + json.dumps(gallery_data) + "</script>"

slides = "".join(f'<div class="slide">{img("hero-"+str(i), hero=True, first=i==1)}</div>' for i in range(1,5))
trust = f"""<aside class="trust" aria-label="Derfor GEA">
<div>{icon("trophy")}<span><strong>Børsen Gazelle</strong><small>2017</small></span></div>
<div>{icon("flag")}<span><strong>Vejen Golfklub</strong><small>Stolt sponsor</small></span></div>
<a href="https://dk.trustpilot.com/review/www.g-e-a.dk">{icon("star")}<span><strong>Trustpilot 4,7 / 5</strong><small>Se anmeldelser</small></span></a>
<div>{icon("clock")}<span><strong>Erfaring siden 2008</strong><small>Grønne og grå løsninger</small></span></div>
<a class="trust-membership" href="https://www.dag.dk/" aria-label="Medlem af Danske Anlægsgartnere – besøg dag.dk"><img class="association-logo" src="images/dag-logo.png" alt="Danske Anlægsgartnere" width="187" height="83"><span><small>Medlem</small></span></a>
</aside>"""
home = f"""<main id="main" class="home-main">
<section class="hero" aria-label="GEA i billeder">
<div class="slides" id="slides" aria-hidden="true">{slides}</div>
<div class="hero-shade"></div><div class="hero-copy"><p class="eyebrow">GEA · Grøn ejendomsservice &amp; anlægsgartner</p>
<h1>Fast ejendomsservice til erhverv og private <span>i hele Region Syddanmark</span></h1>
<p class="intro">Faste aftaler, grøn pleje, brolægning og anlægsarbejde. Én samarbejdspartner til dine udearealer.</p>
<div class="hero-actions"><button class="btn hero-btn" data-contact>Tal med Kim om en aftale <span aria-hidden="true">↗</span></button>{film_button("kim")}{film_button("anlaeg")}</div></div>
<div class="slider-controls" aria-label="Billedslider"><button type="button" data-prev aria-label="Forrige billede">‹</button><div class="dots">{''.join(f'<button type="button" data-slide="{i}" aria-label="Vis billede {i+1}" aria-pressed="{"true" if i==0 else "false"}"></button>' for i in range(4))}</div><button type="button" data-next aria-label="Næste billede">›</button><button type="button" data-pause aria-label="Sæt billedskift på pause" aria-pressed="false">Ⅱ</button></div>
</section>
<section class="service-section" aria-labelledby="services-title"><div class="section-head"><h2 id="services-title">Tre stærke kompetencer</h2><div class="section-actions"><button type="button" class="gallery-all" data-gallery="all">Se hele galleriet <span aria-hidden="true">↗</span></button></div></div><div class="service-grid">{cards}</div></section>
{trust}{gallery_dialog}</main>"""
service_content = f"""<main id="main" class="inner"><p class="eyebrow">GEA · Region Syddanmark</p><h1>Ejendomsservice, grøn pleje og anlæg</h1><p class="lede">Til erhverv og private i hele Region Syddanmark. Få en fast aftale eller kontakt os om en konkret opgave.</p>
<section class="detail" id="serviceaftaler">{img("property")}<div><h2>Ejendomsservice og faste serviceaftaler</h2><p>Et fast samarbejde om pleje og vedligeholdelse af ejendommens udearealer. Kontakt Kim om en løsning tilpasset ejendommens behov.</p><button class="btn" data-contact data-service="Fast serviceaftale">Tal med Kim om en aftale</button></div></section>
<section class="detail" id="groen-pleje">{img("green")}<div><h2>Grøn pleje og vedligeholdelse</h2><p>Pleje af grønne områder, haver og udendørsarealer. Vi hjælper med at holde arealerne præsentable og anvendelige.</p><button class="btn" data-contact data-service="Grøn pleje">Få et tilbud på grøn pleje</button></div></section>
<section class="detail" id="anlaeg">{img("paving","Buet flisebelægning ved en have")}<div><h2>Anlæg og brolægning</h2><p>Gråt anlæg og belægninger til udearealer. Kontakt GEA om anlægsarbejde, brolægning og dit næste projekt.</p><button class="btn" data-contact data-service="Brolægning og anlæg">Få et tilbud på anlæg</button> {film_button("anlaeg")}</div></section>
<section class="region"><h2>Hele Region Syddanmark</h2><p>Med adresser i Vejle og Middelfart ønsker GEA at servicere kunder i Trekantområdet, på Fyn, i Sydvestjylland og Sønderjylland. Kontakt os om din opgave og en aftale, der passer til din ejendom.</p></section></main>"""
about = f"""<main id="main" class="inner about-page"><p class="eyebrow">Om GEA</p>
<h1>Faglighed, ordentlighed og grønne og grå løsninger</h1>
<p class="lede">GEA Grøn Ejendomsservice &amp; Anlægsgartner løser store og små opgaver for virksomheder, grundejerforeninger, institutioner og private. Med adresser i Vejle og Middelfart tilbyder vi løsninger i hele Region Syddanmark.</p>
{trust}
<section class="detail" id="faglighed">{img("paving","Flisebelægning i en have")}<div>
<h2>Faguddannede medarbejdere og praktisk erfaring</h2>
<p>Hos GEA arbejder faguddannede ejendomsserviceteknikere og anlægsgartnere. Med mere end 15 års brancheerfaring lægger vi vægt på grundigt håndværk, konkurrencedygtige løsninger og aftaler, der passer til den enkelte kunde.</p>
<p>Fra en enkelt anlægsopgave til løbende pasning af udearealer: vi tilpasser indsatsen til ejendommen og jeres behov.</p>
<div class="about-actions"><a class="btn" href="ydelser.html">Se vores ydelser</a><button type="button" class="film-button" data-contact>Tal med Kim</button></div></div></section>
<section class="region" id="vaerdier"><h2>Fire principper i vores samarbejde</h2><div class="about-values">
<article>{icon("building")}<h3>Service</h3><p>En løsning med udgangspunkt i kundens behov.</p></article>
<article>{icon("star")}<h3>Pris</h3><p>En konkurrencedygtig pris, der passer til opgaven.</p></article>
<article>{icon("leaf")}<h3>Kvalitet</h3><p>Fagligt funderet og omhyggeligt udført arbejde.</p></article>
<article>{icon("clock")}<h3>Levering</h3><p>Vi lægger vægt på at holde den aftalte tidsplan.</p></article>
</div></section>
<section class="region" id="troværdighed"><h2>Tryghed og engagement</h2><div class="about-facts">
<article id="garanti"><a class="association-link" href="https://www.dag.dk/" aria-label="Besøg Danske Anlægsgartnere"><img class="association-logo" src="images/dag-logo.png" alt="Danske Anlægsgartnere" width="187" height="83"></a><h3>Medlem af Danske Anlægsgartnere</h3><p>GEA er medlem af brancheforeningen Danske Anlægsgartnere og omfattet af Håndværkergaranti. Ordningen giver private kunder ekstra tryghed og kan dække op til 150.000 kr. inkl. moms pr. sag ved fejl og mangler, når garantiordningens betingelser er opfyldt.</p><p><a href="https://www.dag.dk/">Læs mere hos Danske Anlægsgartnere ↗</a></p><p><a class="guarantee-secondary" href="https://www.xn--hndvrkergaranti-hlbu.dk/">Se garantiordningens vilkår ↗</a></p></article>
<article id="gazelle"><h3>Børsen Gazelle 2017</h3><p>GEA modtog Gazelle-udmærkelsen i 2017 – en milepæl i virksomhedens udvikling.</p></article>
<article id="sponsor"><h3>Vejen Golfklub</h3><p>Vi er sponsor i Vejen Golfklub og bakker op om det lokale foreningsliv.</p></article>
<article id="anmeldelser"><h3>Kundernes erfaringer</h3><p>Læs kundernes egne vurderinger af GEA og vores arbejde på Trustpilot.</p><a href="https://dk.trustpilot.com/review/www.g-e-a.dk">Læs anmeldelser på Trustpilot ↗</a></article>
</div></section>
<section class="region about-follow" id="moed-kim"><h2>Mød Kim og følg GEA</h2><p>Se præsentationsfilmen, følg Kims faglige netværk på LinkedIn, eller find inspiration og eksempler på vores opgaver på Facebook.</p>
<div class="about-actions">{film_button("kim")}<a class="film-button" href="https://www.linkedin.com/in/kimolsengea" rel="noopener noreferrer"><span class="social-mark" aria-hidden="true">in</span> Kim på LinkedIn ↗</a><a class="film-button" href="https://www.facebook.com/profile.php?id=100064471968807&amp;sk=photos" rel="noopener noreferrer"><span class="social-mark" aria-hidden="true">f</span> GEA på Facebook ↗</a></div>
</section>
<section class="region" id="kontakt"><h2>Kontakt GEA</h2><p>GEA Grøn Ejendomsservice &amp; Anlægsgartner<br>Porschevej 14, 7100 Vejle<br>Hovedvejen 7, 5500 Middelfart<br>CVR: 39009307<br><a href="tel:+4528969860">28 96 98 60</a> · <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a></p><button class="btn" data-contact>Tal med Kim om din opgave</button></section>
</main>"""
privacy = """<main id="main" class="inner"><p class="eyebrow">Testversion</p><h1>Privatliv og kontakt</h1><p>Dette er en offentlig design- og funktionstest på GitHub Pages. Kontaktformularen sender ikke oplysninger og er ikke tilsluttet en mailtjeneste. Indtast ikke rigtige personoplysninger i testformularen.</p><p>Ved direkte kontakt via telefon eller e-mail skal GEA håndtere henvendelsen. GitHub leverer testhosting. Der anvendes ingen analyseværktøjer eller tredjepartsindlejringer i denne version.</p><p>Den endelige privatlivspolitik skal færdiggøres, når kontaktformularens produktionsløsning og hosting er besluttet.</p><p>GEA · Porschevej 14, 7100 Vejle<br>Hovedvejen 7, 5500 Middelfart · <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a></p></main>"""
pages = [
    ("index.html","GEA | Ejendomsservice, anlæg og brolægning i Region Syddanmark","Fast ejendomsservice til erhverv og private i hele Region Syddanmark. Grøn pleje, brolægning og anlæg. Tal med Kim.",home,"home"),
    ("ydelser.html","Ydelser | GEA – Ejendomsservice og anlæg","Faste serviceaftaler, grøn pleje, brolægning og anlægsarbejde i Region Syddanmark.",service_content,"subpage"),
    ("om-gea.html","Om GEA | Grøn ejendomsservice og anlægsgartner","GEA i Vejle: ejendomsservice og anlæg til erhverv og private i Region Syddanmark.",about,"subpage"),
    ("privatliv.html","Privatliv og kontakt | GEA","Information om GEA's testhjemmeside og kontakt.",privacy,"subpage"),
]
for filename,title,desc,body,cls in pages:
    (OUT / filename).write_text(layout(title,desc,body,cls),encoding="utf-8")
print("Built", len(pages), "pages and",len(list((OUT/"images").iterdir())),"image derivatives.")
