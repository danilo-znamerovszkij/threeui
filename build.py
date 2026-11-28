#!/usr/bin/env python3
"""Assemble index.html from src/ and prepare the plates in images/.

Plates come from images/raw/<collection>/ (not committed) with a manifest.json each.
Run: python3 build.py
"""
import json, re, html, os
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).parent
RAW = ROOT / "images" / "raw"
OUT = ROOT / "images"

manifest = {}
for coll in ("wellcome", "museums"):
    mf = RAW / coll / "manifest.json"
    if mf.exists():
        for e in json.loads(mf.read_text()):
            e["_coll"] = coll
            manifest[e["file"]] = e

import sys
sys.path.insert(0, str(ROOT / "src"))
from plates import FIGS

HERO = "sol-luna-dragon-1620.jpg"

def roman(n):
    out = ""
    for v, r in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += r; n -= v
    return out

used = []

def trim_dark(im, limit=0.07):
    import numpy as np
    a = np.asarray(im, dtype=float)
    h, w = a.shape
    t = 0; b = h; l = 0; r = w
    while t < h * limit and a[t, l:r].mean() < 110: t += 1
    while h - b < h * limit and a[b - 1, l:r].mean() < 110: b -= 1
    while l < w * limit and a[t:b, l].mean() < 110: l += 1
    while w - r < w * limit and a[t:b, r - 1].mean() < 110: r -= 1
    pad = 4 if (t or l or h - b or w - r) else 0
    return im.crop((min(w, l + pad) if l else 0, min(h, t + pad) if t else 0, r - pad if r < w else w, b - pad if b < h else h))

def clean(im):
    """Make the paper vanish and the ink stay: levels from the image's own histogram."""
    import numpy as np
    im = trim_dark(im)
    a = np.asarray(im, dtype=float)
    lo = np.percentile(a, 1.5)
    hi = min(250, max(lo + 60, np.percentile(a, 68)))
    a = np.clip((a - lo) / (hi - lo), 0, 1) ** 1.25 * 255
    return Image.fromarray(a.astype("uint8"))

def prep(fname, maxw=1150, maxh=1450):
    e = manifest[fname]
    src = RAW / e["_coll"] / fname
    dst = OUT / fname
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src)
        im = ImageOps.exif_transpose(im).convert("L")
        im = clean(im)
        im.thumbnail((maxw, maxh), Image.LANCZOS)
        im.save(dst, "JPEG", quality=70, optimize=True, progressive=True)
    w, h = Image.open(dst).size
    used.append(fname)
    return e, w, h

def museum_name(e):
    u = e.get("source_url", "")
    for k, v in (("rijksmuseum", "Rijksmuseum"), ("clevelandart", "Cleveland Museum of Art"), ("artic.edu", "Art Institute of Chicago")):
        if k in u:
            return v
    return "Open-access collection"

plate_no = [0]
def lqip(path):
    """A tiny blurred stand-in, inlined, shown until the plate arrives."""
    import base64, io
    im = Image.open(path).convert("L")
    im.thumbnail((20, 20))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=40)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def figure(key):
    layout, items = FIGS[key]
    out = []
    for fname, cap in items:
        if fname not in manifest:
            continue
        e, w, h = prep(fname)
        plate_no[0] += 1
        alt = html.escape(e.get("description", ""), quote=True)
        src_url = html.escape(e.get("source_url", ""), quote=True)
        coll = "Wellcome Collection" if e["_coll"] == "wellcome" else museum_name(e)
        ar = f"{w}/{h}"
        eager = plate_no[0] <= 2
        lq = lqip(OUT / fname)
        img = (f'<img src="images/{fname}" width="{w}" height="{h}" decoding="async" fetchpriority="high" alt="{alt}">' if eager else
               f'<img data-src="images/{fname}" width="{w}" height="{h}" decoding="async" alt="{alt}">'
               f'<noscript><img src="images/{fname}" width="{w}" height="{h}" alt="{alt}"></noscript>')
        out.append(
            f'<figure class="plate" style="--ar:{ar}"><div class="frame"><span class="ph" style="background-image:url({lq})">{img}</span></div>'
            f'<figcaption><span class="pl">Pl. {roman(plate_no[0])}</span><span>{cap}'
            f'<span class="src"><a href="{src_url}" target="_blank" rel="noopener">{coll}</a></span></span></figcaption></figure>')
    if not out:
        return ""
    return f'<div class="plates {layout}">' + "".join(out) + "</div>"

essay = (ROOT / "src" / "essay.html").read_text()
# furnace gets two groups
essay = essay.replace("{{FIG:furnace}}", "{{FIG:furnace}}\n{{FIG:furnace2}}", 1)
if "{{FIG:coda}}" not in essay:
    essay = essay.replace('<a class="begin-again"', '{{FIG:coda}}\n  <a class="begin-again"', 1)
essay = re.sub(r"\{\{FIG:([a-z0-9-]+)\}\}", lambda m: figure(m.group(1)), essay)

# Table of contents from chapter headers
toc, chapters = [], []
HOURS = ["Vigils", "Lauds", "Prime", "Terce", "Sext", "None", "Vespers", "Compline"]
heads = list(re.finditer(r'<section class="chapter[^"]*" id="([^"]+)">\s*<header class="ch-head">\s*<p class="ch-num">([^<]+)</p>\s*<h2>([^<]+)</h2>(?:\s*<p class="ch-sub">([^<]+)</p>)?', essay))
for k, m in enumerate(heads):
    cid, num, title, sub = m.group(1), m.group(2), m.group(3), m.group(4) or ""
    hour = HOURS[min(7, k * 8 // len(heads))]
    chapters.append({"id": cid, "num": num, "title": title})
    toc.append(f'<li><a href="#{cid}"><span class="t-num">{num}</span><span class="t-title">{title}</span>'
               f'<span class="t-hour">{hour}</span>' + (f'<span class="t-sub">{sub}</span>' if sub else "") + '</a></li>')

e, w, h = prep(HERO, 1000, 1000)
hero_img = f'<div class="plate-disc"><img src="images/{HERO}" width="{w}" height="{h}" alt=""></div>'

clocks_js = (ROOT / "src" / "clocks.js").read_text().replace("export const", "const").replace("export function", "function")
page = (ROOT / "src" / "shell.html").read_text()
page = (page.replace("{{ESSAY}}", essay).replace("{{CONTENTS}}", "".join(toc)).replace("{{CHAPTERS_JSON}}", json.dumps(chapters, ensure_ascii=False)).replace("{{HERO_IMG}}", hero_img)
        .replace("{{CLOCKS_JS}}", clocks_js).replace("{{CONTEXT_JS}}", (ROOT / "src" / "context.js").read_text()).replace("{{EXPLORER_JS}}", (ROOT / "src" / "explorer.js").read_text()).replace("{{PAGE_JS}}", (ROOT / "src" / "page.js").read_text()))
# Bare page for publishing as an artifact (the host adds the document skeleton) …
(ROOT / "dist").mkdir(exist_ok=True)
(ROOT / "dist" / "page.html").write_text(page)
# … and a standalone document for opening locally or hosting anywhere.
(ROOT / "index.html").write_text('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    + page.replace("<div id=\"top\"></div>", "</head>\n<body>\n<div id=\"top\"></div>", 1) + "\n</body>\n</html>\n")

# Remove processed plates no longer used
for f in OUT.glob("*.jpg"):
    if f.name not in used:
        f.unlink()
(OUT / "credits.json").write_text(json.dumps([{k: v for k, v in manifest[f].items() if not k.startswith("_")} for f in sorted(set(used))], indent=1, ensure_ascii=False))
total = sum(f.stat().st_size for f in OUT.glob("*.jpg"))
print(f"index.html written; {len(set(used))} plates, {total/1e6:.1f} MB")
