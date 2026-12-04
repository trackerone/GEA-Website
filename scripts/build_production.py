"""Package the verified design into an independent PHP installation."""
from pathlib import Path
import shutil
import re
import json

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUT = ROOT / "production-package"
if not (DIST / "index.html").is_file():
    raise RuntimeError("Run scripts/build_site.py first")
if OUT.exists():
    shutil.rmtree(OUT)
public = OUT / "public_html"
private = OUT / "gea-private"
shutil.copytree(ROOT / "production/private", private)
shutil.copytree(ROOT / "production/public", public)
shutil.copytree(ROOT / "assets/gallery", private / "gallery", ignore=shutil.ignore_patterns("README.md"))
(private / "templates").mkdir()
for folder in ("images","videos"):
    shutil.copytree(DIST / folder, public / folder, ignore=shutil.ignore_patterns("gallery-*.webp") if folder=="images" else None)
for asset in DIST.glob("style*.css"):
    shutil.copy2(asset,public / asset.name)
# Keep preview JavaScript unchanged; production gets a narrowly scoped variant.
for asset in DIST.glob("site*.js"):
    shutil.copy2(asset,public / asset.name)
script = (DIST / "site.js").read_text()
old = '  form.addEventListener("submit", event => {'
assert script.count(old)==1
script = script.replace(old,'  if (!form.dataset.live) form.addEventListener("submit", event => {')
import hashlib
scriptname = "site-production-" + hashlib.sha256(script.encode()).hexdigest()[:12] + ".js"
(public / scriptname).write_text(script)
contact_js=(public/"contact-live.js").read_bytes()
contact_name="contact-live-"+hashlib.sha256(contact_js).hexdigest()[:12]+".js"
(public/contact_name).write_bytes(contact_js)
(public/"contact-live.js").unlink()
data = json.loads((DIST / "gallery.json").read_text())
pages = ("index","om-gea","privatliv","ejendomsservice","groen-pleje","anlaeg-og-brolaegning")
domain = "https://g-e-a.dk"
canonical = {page: domain + ("/" if page == "index" else "/" + page + ".php") for page in pages}
address = lambda street,city,postcode: {"@type":"PostalAddress","streetAddress":street,"addressLocality":city,"postalCode":postcode,"addressCountry":"DK"}
vejle = address("Porschevej 14","Vejle","7100")
middelfart = address("Hovedvejen 7","Middelfart","5500")
business = {"@context":"https://schema.org","@type":"LocalBusiness","@id":domain+"/#gea","name":"GEA Grøn Ejendomsservice & Anlægsgartner","url":domain+"/","telephone":"+4528969860","email":"info@g-e-a.dk","address":middelfart,"location":[{"@type":"Place","address":vejle},{"@type":"Place","address":middelfart}],"areaServed":{"@type":"AdministrativeArea","name":"Region Syddanmark"},"image":domain+"/images/hero-1-1600.webp","logo":domain+"/images/logo.png","sameAs":["https://dk.trustpilot.com/review/www.g-e-a.dk","https://www.facebook.com/profile.php?id=100064471968807&sk=photos"]}
service_names = {"ejendomsservice":"Ejendomsservice og faste serviceaftaler","groen-pleje":"Grøn pleje og vedligeholdelse","anlaeg-og-brolaegning":"Brolægning og anlægsarbejde"}
for page in pages:
    html=(DIST / (page+".html")).read_text()
    html=re.sub(r'src="site-[a-f0-9]+\.js"',f'src="{scriptname}"',html,count=1)
    html=html.replace('</head>',f'<script src="{contact_name}" defer></script></head>')
    html=html.replace('content="noindex, nofollow"','content="%%GEA_ROBOTS%%"')
    if page=="privatliv":
        html=html.replace("Information om GEA&#x27;s testhjemmeside og kontakt.","Læs om GEA's kontaktformular og behandling af henvendelser.")
    # Only emit production-domain metadata when indexing is explicitly enabled.
    seo = f'<link rel="canonical" href="{canonical[page]}"><meta property="og:url" content="{canonical[page]}"><meta property="og:type" content="website"><meta property="og:locale" content="da_DK"><meta property="og:site_name" content="GEA">'
    title = re.search(r'<title>(.*?)</title>',html).group(1)
    description = re.search(r'<meta name="description" content="([^"]*)">',html).group(1)
    seo += f'<meta property="og:title" content="{title}"><meta property="og:description" content="{description}">'
    cover = {"ejendomsservice":"property-1000","groen-pleje":"green-1000","anlaeg-og-brolaegning":"paving-1000"}.get(page,"hero-1-1600")
    seo += f'<meta property="og:image" content="{domain}/images/{cover}.webp">'
    if page=="index":
        seo += '<script type="application/ld+json">'+json.dumps(business,ensure_ascii=False).replace("<","\\u003c")+'</script>'
    if page in service_names:
        service = {"@context":"https://schema.org","@type":"Service","@id":canonical[page]+"#service","name":service_names[page],"serviceType":service_names[page],"url":canonical[page],"provider":{"@id":domain+"/#gea"},"areaServed":business["areaServed"]}
        seo += '<script type="application/ld+json">'+json.dumps(service,ensure_ascii=False).replace("<","\\u003c")+'</script>'
    html=html.replace('</head>', '%%GEA_SEO_START%%'+seo+'%%GEA_SEO_END%%</head>')
    for target in pages:
        html=html.replace(f'href="{target}.html',f'href="{target}.php')
    html=html.replace('· Testversion','%%GEA_STAGE%%')
    html=html.replace('Testversion: formularen sender ikke oplysninger. Du kan prøve layoutet uden at indtaste rigtige personoplysninger.','Oplysningerne bruges til at besvare din henvendelse. Læs mere under privatliv og kontakt.')
    html=html.replace('method="dialog" aria-describedby="preview-note"','method="post" action="contact.php" data-live="true" aria-describedby="preview-note"><input type="hidden" name="csrf" value="%%GEA_CSRF%%"><div hidden aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div',1)
    # The original closing > completes the inserted hidden div.
    html=html.replace('Afprøv formular','Send henvendelse')
    if page=="index" or page in service_names:
        html,n=re.subn(r'(<script type="application/json" id="gallery-data">).*?(</script>)',r'\1%%GEA_GALLERY%%\2',html,count=1,flags=re.S)
        assert n==1
        for group in (("property","green","paving") if page=="index" else ()):
            count=len(data[group])
            label=f"{count} billede" if count==1 else f"{count} billeder"
            marker=f'%%GEA_COUNT_{group}%%'
            pattern=rf'(data-gallery="{group}"[^>]*?){re.escape(label)}(" aria-haspopup="dialog".*?class="gallery-badge"[^>]*>▧ Se ){re.escape(label)}'
            html,n=re.subn(pattern,lambda m:m.group(1)+marker+m.group(2)+marker,html,count=1,flags=re.S)
            assert n==1,group
    if page in service_names:
        html,n=re.subn(r'(<div class="service-thumbnails">).*?(</div>)',r'\1%%GEA_SERVICE_THUMBS%%\2',html,count=1,flags=re.S)
        assert n==1
    if page=="privatliv":
        html,n=re.subn(r'<main id="main".*?</main>', '''<main id="main" class="inner"><h1>Privatliv og kontakt</h1><p>GEA Grøn Ejendomsservice &amp; Anlægsgartner, Porschevej 14, 7100 Vejle og Hovedvejen 7, 5500 Middelfart. Kontakt: <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a>.</p><h2>Kontaktformularen</h2><p>Vi bruger de oplysninger, du selv indsender, til at behandle din henvendelse. De sendes til GEA via webhotellets mailserver. Hjemmesiden bruger en nødvendig sessionscookie til beskyttelse af kontaktformularen og kortvarige pseudonymiserede oplysninger til begrænsning af spam. Der anvendes ingen analyseværktøjer eller eksterne videoindlejringer.</p><p>Kontakt GEA ved spørgsmål om behandling af dine oplysninger.</p></main>''',html,count=1,flags=re.S)
        assert n==1
    assert 'data-live="true"' in html and '%%GEA_CSRF%%' in html and 'Afprøv formular' not in html
    (private/"templates"/(page+".html")).write_text(html,encoding="utf-8")
    (public/(page+".php")).write_text("<?php\nrequire dirname(__DIR__) . '/gea-private/bootstrap.php';\ngea_render('"+page+"');\n")
# The sitemap and robots directive follow the same launch switch as HTML.
urls = "".join("<url><loc>"+url+"</loc></url>" for url in canonical.values())
xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>'
(public/"sitemap.php").write_text("<?php\nrequire dirname(__DIR__).'/gea-private/bootstrap.php';\nif (!gea_config()['indexing']) { http_response_code(404); exit; }\nheader('Content-Type: application/xml; charset=UTF-8');\nheader('Cache-Control: no-store');\necho '"+xml+"';\n")
# Search crawling and training crawling are separate preferences. Keep staging
# crawlable so noindex can be read; never advertise the production sitemap there.
(public/"robots.php").write_text("""<?php
require dirname(__DIR__).'/gea-private/bootstrap.php';
header('Content-Type: text/plain; charset=UTF-8');
header('Cache-Control: no-store');
$config = gea_config();
echo "User-agent: *\\nDisallow:\\n";
if ($config['indexing']) {
    echo "\\nUser-agent: OAI-SearchBot\\nDisallow:\\n";
}
echo "\\nUser-agent: GPTBot\\nDisallow: " . ($config['allow_ai_training'] ? '' : '/') . "\\n";
if ($config['indexing']) echo "\\nSitemap: https://g-e-a.dk/sitemap.xml\\n";
""",encoding="utf-8")
shutil.copy2(ROOT/"production/INSTALLATION.md",OUT/"INSTALLATION.md")
print("Production package staged; install Composer dependencies in gea-private before distribution.")
