"""Folder-driven gallery; original uploads are never modified."""
from pathlib import Path
from hashlib import sha256
from PIL import Image, ImageOps
import shutil

FOLDERS = {"property": "ejendomsservice", "green": "groen-pleje", "paving": "anlaeg-brolaegning", "shared": "faelles"}
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

def build_gallery(root, output, aliases=None):
    """Return one URL per supported file; deduplicate the combined gallery by content."""
    output.mkdir(parents=True, exist_ok=True)
    data = {}
    seen = {}
    for key, folder in FOLDERS.items():
        directory = root / folder
        if not directory.is_dir():
            raise FileNotFoundError(f"Gallery folder missing: {directory}")
        urls = []
        for source in sorted(directory.iterdir(), key=lambda p: (p.name.casefold(), p.name)):
            if not source.is_file() or source.name.startswith(".") or source.suffix.lower() not in EXTENSIONS:
                continue
            digest = sha256(source.read_bytes()).hexdigest()
            if digest not in seen:
                filename = f"gallery-{digest[:24]}.webp"\n                thumbname = f"gallery-{digest[:24]}-thumb.webp"
                try:
                    with Image.open(source) as original:
                        image = ImageOps.exif_transpose(original).convert("RGB")
                        image.thumbnail((1440, 1440), Image.Resampling.LANCZOS)
                        image.save(output / filename, "WEBP", quality=82, method=4)
                        thumbnail = image.copy()
                        thumbnail.thumbnail((480, 480), Image.Resampling.LANCZOS)
                        thumbnail.save(output / filename.replace(".webp", "-thumb.webp"), "WEBP", quality=78, method=4)\n                        thumbnail = image.copy()\n                        thumbnail.thumbnail((480, 480), Image.Resampling.LANCZOS)\n                        thumbnail.save(output / thumbname, "WEBP", quality=78, method=4)
                except (OSError, ValueError) as exc:
                    raise ValueError(f"Invalid gallery image: {source}") from exc
                seen[digest] = "images/" + filename
                # Preserve old cached HTML references only while the photo is still present.
                if aliases and digest in aliases:
                    shutil.copyfile(output / filename, output / aliases[digest])
            urls.append(seen[digest])
        data[key] = urls
    data["all"] = list(dict.fromkeys(url for urls in data.values() for url in urls))
    del data["shared"]
    return data
