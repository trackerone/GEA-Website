#!/usr/bin/env python3
"""Import publicly referenced GEA-owned photos from the existing website."""
import concurrent.futures
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote, urlunsplit
from urllib.request import Request, urlopen

BASE = "https://g-e-a.dk/"
HOSTS = {"g-e-a.dk", "www.g-e-a.dk"}
ROOT = Path("assets/images/originals")
MANIFEST = Path("docs/image-import.json")
MAX_BYTES = 30 * 1024 * 1024
URL_RE = re.compile(r"""(?:https?://(?:www\.)?g-e-a\.dk)?/wp-content/uploads/[^\s"'<>(),;\\]+?\.(?:jpe?g|png|webp|avif|gif|svg)(?=[\s"'<>(),;?\\]|$)""", re.I)
LINK_RE = re.compile(r"""href\s*=\s*["']([^"']+)["']""", re.I)
CSS_RE = re.compile(r"""(?:https?://(?:www\.)?g-e-a\.dk)?/wp-content/uploads/[^\s"'<>(),;\\]+?\.css(?:\?[^\s"'<>(),;\\]*)?""", re.I)
def read(url):
    if urlsplit(url).hostname not in HOSTS:
        raise ValueError("External host")
    with urlopen(Request(url, headers={"User-Agent": "GEA-Website-Migration/1.0"}), timeout=25) as response:
        if urlsplit(response.geturl()).hostname not in HOSTS:
            raise ValueError("External redirect")
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("File exceeds size limit")
        return data, response.headers.get_content_type()
def decode(data):
    return html.unescape(data.decode("utf-8", errors="replace")).replace(r"\/", "/")
def canonical(url):
    p = urlsplit(url)
    return urlunsplit(("https", p.netloc, p.path, "", ""))
def page_link(url):
    p = urlsplit(url)
    return p.hostname in HOSTS and not p.query and not p.fragment and not any(x in p.path for x in ("/wp-content/", "/wp-admin", "/wp-json", "/wp-includes/", "/feed", "/author/", "/tag/", "/category/")) and not re.search(r"\.[a-z0-9]{2,5}$", p.path, re.I)
pending = [BASE]
visited = set()
sources = {}
errors = []
while pending and len(visited) < 50:
    page = pending.pop(0)
    if page in visited:
        continue
    visited.add(page)
    try:
        raw, mime = read(page)
        if mime != "text/html":
            continue
        text = decode(raw)
        for href in LINK_RE.findall(text):
            target = urljoin(page, href)
            if page_link(target):
                target = canonical(target)
                if target not in visited and target not in pending:
                    pending.append(target)
        for css in sorted(set(CSS_RE.findall(text))):
            try:
                css_data, _ = read(urljoin(page, css))
                text += "\n" + decode(css_data)
            except Exception as exc:
                errors.append({"url": css, "error": str(exc)})
        for match in URL_RE.findall(text):
            image_url = canonical(urljoin(page, match))
            sources.setdefault(image_url, set()).add(page)
    except Exception as exc:
        errors.append({"url": page, "error": str(exc)})

# Prefer original WordPress uploads over generated resized versions where available.
# Keep the referenced version too if the original cannot be found.
def download(item):
    url, pages = item
    p = urlsplit(url)
    # WordPress typically generates thumbnails by appending -WIDTHxHEIGHT.
    original_path = re.sub(r"-\d+x\d+(?=\.[^.]+$)", "", p.path)
    candidates = [urlunsplit((p.scheme, p.netloc, original_path, "", "")), url]
    for candidate in dict.fromkeys(candidates):
        try:
            data, mime = read(candidate)
            if not mime.startswith("image/"):
                raise ValueError("Not an image: " + mime)
            if mime == "image/svg+xml" or candidate.lower().endswith(".svg"):
                raise ValueError("SVG requires manual review")
            rel = unquote(urlsplit(candidate).path).split("/wp-content/uploads/", 1)[1]
            parts = Path(rel).parts
            if not parts or any(x in (".", "..", "/") for x in parts):
                raise ValueError("Unsafe image path")
            return (url, candidate, sorted(pages), ROOT.joinpath(*parts), data, None)
        except Exception as exc:
            failure = str(exc)
    return (url, url, sorted(pages), None, None, failure)
records, seen = [], {}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
    for url, actual, pages, path, data, error in executor.map(download, sorted(sources.items())):
        if error:
            errors.append({"url": url, "error": error})
            continue
        digest = hashlib.sha256(data).hexdigest()
        if digest in seen:
            path = seen[digest]
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            seen[digest] = path
        records.append({"reference": url, "source": actual, "file": path.as_posix(), "bytes": len(data), "sha256": digest, "pages": pages})
MANIFEST.parent.mkdir(parents=True, exist_ok=True)
MANIFEST.write_text(json.dumps({"pages_checked": sorted(visited), "pending_pages": pending, "discovered": len(sources), "downloaded_unique": len(seen), "files": records, "errors": errors}, indent=2, ensure_ascii=False) + "\n")
print(f"Checked {len(visited)} pages; imported {len(seen)} unique images; {len(errors)} errors.")
if not seen:
    raise SystemExit("No images imported. Check network access, website and logs.")
