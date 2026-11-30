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
for page in ("index","ydelser","om-gea","privatliv"):
    html=(DIST / (page+".html")).read_text()
    html=re.sub(r'src="site-[a-f0-9]+\.js"',f'src="{scriptname}"',html,count=1)
    html=html.replace('</head>',f'<script src="{contact_name}" defer></script></head>')
    html=html.replace('content="noindex, nofollow"','content="%%GEA_ROBOTS%%"')
    for target in ("index","ydelser","om-gea","privatliv"):
        html=html.replace(f'href="{target}.html',f'href="{target}.php')
    html=html.replace('· Testversion','%%GEA_STAGE%%')
    html=html.replace('Testversion: formularen sender ikke oplysninger. Du kan prøve layoutet uden at indtaste rigtige personoplysninger.','Oplysningerne bruges til at besvare din henvendelse. Læs mere under privatliv og kontakt.')
    html=html.replace('method="dialog" aria-describedby="preview-note"','method="post" action="contact.php" data-live="true" aria-describedby="preview-note"><input type="hidden" name="csrf" value="%%GEA_CSRF%%"><div hidden aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div',1)
    # The original closing > completes the inserted hidden div.
    html=html.replace('Afprøv formular','Send henvendelse')
    if page=="index":
        html,n=re.subn(r'(<script type="application/json" id="gallery-data">).*?(</script>)',r'\1%%GEA_GALLERY%%\2',html,count=1,flags=re.S)
        assert n==1
        for group in ("property","green","paving"):
            count=len(data[group])
            label=f"{count} billede" if count==1 else f"{count} billeder"
            marker=f'%%GEA_COUNT_{group}%%'
            pattern=rf'(data-gallery="{group}"[^>]*?){re.escape(label)}(" aria-haspopup="dialog".*?class="gallery-badge"[^>]*>▧ Se ){re.escape(label)}'
            html,n=re.subn(pattern,lambda m:m.group(1)+marker+m.group(2)+marker,html,count=1,flags=re.S)
            assert n==1,group
    if page=="privatliv":
        html,n=re.subn(r'<main id="main".*?</main>', '''<main id="main" class="inner"><h1>Privatliv og kontakt</h1><p>GEA Grøn Ejendomsservice &amp; Anlægsgartner, Porschevej 14, 7100 Vejle og Hovedvejen 7, 5500 Middelfart. Kontakt: <a href="mailto:info@g-e-a.dk">info@g-e-a.dk</a>.</p><h2>Kontaktformularen</h2><p>Vi bruger de oplysninger, du selv indsender, til at behandle din henvendelse. De sendes til GEA via webhotellets mailserver. Hjemmesiden bruger en nødvendig sessionscookie til beskyttelse af kontaktformularen og kortvarige pseudonymiserede oplysninger til begrænsning af spam. Der anvendes ingen analyseværktøjer eller eksterne videoindlejringer.</p><p>Kontakt GEA ved spørgsmål om behandling af dine oplysninger.</p></main>''',html,count=1,flags=re.S)
        assert n==1
    assert 'data-live="true"' in html and '%%GEA_CSRF%%' in html and 'Afprøv formular' not in html
    (private/"templates"/(page+".html")).write_text(html,encoding="utf-8")
    (public/(page+".php")).write_text("<?php\nrequire dirname(__DIR__) . '/gea-private/bootstrap.php';\ngea_render('"+page+"');\n")
(public/"robots.txt").write_text("User-agent: *\nDisallow:\n")
shutil.copy2(ROOT/"production/INSTALLATION.md",OUT/"INSTALLATION.md")
print("Production package staged; install Composer dependencies in gea-private before distribution.")
