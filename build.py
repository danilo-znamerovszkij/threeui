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

# key -> (layout, [(file, caption_html)])
FIGS = {
    "arrival": ("one tall", [
        ("fludd-mind-head-1619.jpg", "<i>De triplici animae in corpore visione</i>. Robert Fludd’s map of the mind: senses, imagination and reason nested in the skull, rising toward God. Augustine looked for time in the same place."),
    ]),
    "sky": ("two", [
        ("egyptian-zodiac-barberini.jpg", "<i>The Ancient Zodiac of Egypt</i>, from the Barberini collection, engraved for Thomas Maurice. The sun at the centre, the twelve signs around it."),
        ("moon-phases-miotte-1646.jpg", "The twenty-eight faces of a lunar month, engraved by Pierre Miotte for Athanasius Kircher’s <i>Ars magna lucis et umbrae</i>, 1646."),
    ]),
    "seven": ("one", [
        ("pythagorean-celestial-orbs-1605.jpg", "<i>A perfit description of the Caelestiall Orbes</i>, after Thomas Digges, 1605. The planets in their spheres: the order behind the names of the week."),
    ]),
    "wheel": ("three", [
        ("reign-of-saturn-goltzius-1596.jpg", "<i>The Reign of Saturn</i>: the Golden Age, engraved by Jan Saenredam after Hendrik Goltzius, 1596."),
        ("bhavacakra-yama.jpg", "The Wheel of Life, <i>bhavacakra</i>, held in the jaws of Yama, lord of death."),
        ("ages-of-man-bertelli.jpg", "<i>L’échelle de la vie humaine</i>: the ages of a life as a staircase that rises and falls, after Cristofano Bertelli."),
    ]),
    "father-time": ("two", [
        ("saturn-scythe-dorigny-1695.jpg", "<i>Saturnus</i>. Saturn with his scythe, Capricorn and Aquarius at his feet. Nicolas Dorigny after Raphael, 1695."),
        ("chronos-passes-reading-woman.jpg", "Winged Time with scythe and hourglass strides past a woman who tries to hold him back."),
    ]),
    "arrow": ("two", [
        ("skeleton-nescitis-diem.jpg", "<i>Nescitis diem neque horam</i>: “Ye know neither the day nor the hour.” Death rises over an open grave with an hourglass."),
        ("hogarth-bathos-time-dying-1798.jpg", "William Hogarth, <i>Tailpiece, or The Bathos</i>, his last print. Time lies dying among ruins with a broken scythe and hourglass, and breathes out his last word: <i>Finis</i>."),
    ]),
    "strait-gate": ("one tall", [
        ("kircher-arithmologia-1665.jpg", "Frontispiece of Athanasius Kircher’s <i>Arithmologia</i>, 1665. The eye of God in a blaze of light above the turning sphere."),
    ]),
    "other-rooms": ("two", [
        ("kircher-catoptric-sundial-1635.jpg", "Kircher’s reflecting sundial, 1635: a vaulted hall whose ceiling is ruled with hour lines and read by a spot of reflected sun."),
        ("universal-sundial.jpg", "A universal dial: a globe on a pillar above a compass, meant to show the hour everywhere on Earth at once."),
    ]),
    "furnace": ("one wide", [
        ("melencolia-durer-facsimile.jpg", "Albrecht Dürer, <i>Melencolia I</i>, 1514 (nineteenth-century facsimile). The hourglass and bell overhead; the magic square whose bottom row gives the year."),
    ]),
    "furnace2": ("three", [
        ("atalanta-saturn-stone-1618.jpg", "Michael Maier, <i>Atalanta fugiens</i>, Emblem XII. The stone Saturn swallowed in place of his son is set up on Helicon “as a monument to mortals”."),
        ("sol-luna-dragon-1620.jpg", "Sun and Moon over a coiled dragon, from Maier’s circle, 1620."),
        ("basilius-serpents-alchemy-1618.jpg", "Serpents knotted in a ring, from the <i>Tripus aureus</i>, 1618."),
    ]),
    "bells": ("one tall", [
        ("time-is-time-was-woodcut-1700.jpg", "The brass head of Friar Bacon speaks three times: “Time is.” “Time was.” “Time is past.” The friar sleeps through it. Woodcut, c. 1700–1720."),
    ]),
    "escapement": ("two", [
        ("strasbourg-astronomical-clock.jpg", "The astronomical clock of Strasbourg Cathedral, a Gothic tower of dials, automata and calendar wheels."),
        ("time-and-death-clock-1746.jpg", "Time and Death flank a clock face on a memorial print for Emperor Charles VI, 1746."),
    ]),
    "money": ("two", [
        ("stimmer-skeleton-old-man-1580.jpg", "Tobias Stimmer, 1580. Death holds up the hourglass to a tired old man."),
        ("blindfolded-mower-17c.jpg", "A blindfolded mower scythes the grain without looking. Seventeenth-century emblem."),
    ]),
    "one-noon": ("one wide", [
        ("eclipse-london-1748.jpg", "The solar eclipse of 1748, its path and the motion of the Earth worked out over a panorama of London."),
    ]),
    "erasures": ("two", [
        ("old-man-hourglass-ancora-imparo-1538.jpg", "<i>Ancora imparo</i>, “I am still learning.” An old man with a walker and an hourglass. Antonio Salamanca, Rome, 1538."),
        ("amman-astronomer-woodcut-1568.jpg", "The astronomer, from Jost Amman’s <i>Book of Trades</i>, 1568."),
    ]),
    "shadows": ("two", [
        ("kircher-microcosm-macrocosm-1650.jpg", "Kircher, <i>Typus sympathicus microcosmi cum megacosmo</i>, 1650. A human body laid out inside the zodiac: the cosmos measured from the human outward."),
        ("fludd-hochma-cosmos-1626.jpg", "Robert Fludd, 1626. Light pours out of the centre through rings of cloud."),
    ]),
    "atom": ("one", [
        ("solar-system-comets.jpg", "The solar system with the orbits of five remarkable comets, eighteenth century."),
    ]),
    "abyss": ("two", [
        ("skull-timepiece-faithorne-1654.jpg", "A skull, a watch, a rose. William Faithorne after Philippe de Champaigne, c. 1654–62. CC BY 4.0, Wellcome Collection."),
        ("death-spear-hourglass-hondius-17c.jpg", "Death leans beside an hourglass above the motto <i>Post funera vita</i>, life after death. Hendrik Hondius, seventeenth century."),
    ]),
    "coda": ("one tall", [
        ("phoenix-droeshout.jpg", "The phoenix on its pyre beneath the sun: the old emblem of time that ends and begins again. John Droeshout."),
    ]),
}
HERO = "sol-luna-dragon-1620.jpg"

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII",
         "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII", "XXVIII", "XXIX", "XXX", "XXXI", "XXXII", "XXXIII", "XXXIV"]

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

plate_no = [0]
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
        coll = "Wellcome Collection" if e["_coll"] == "wellcome" else "Open-access museum collection"
        out.append(
            f'<figure class="plate"><div class="frame"><img src="images/{fname}" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}"></div>'
            f'<figcaption><span class="pl">Pl. {ROMAN[plate_no[0]-1]}</span><span>{cap}'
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
toc = []
for m in re.finditer(r'<section class="chapter[^"]*" id="([^"]+)">\s*<header class="ch-head">\s*<p class="ch-num">([^<]+)</p>\s*<h2>([^<]+)</h2>', essay):
    toc.append(f'<a href="#{m.group(1)}"><span>{m.group(2)}</span><span>{m.group(3)}</span></a>')

e, w, h = prep(HERO, 1000, 1000)
hero_img = f'<div class="plate-disc"><img src="images/{HERO}" width="{w}" height="{h}" alt=""></div>'

clocks_js = (ROOT / "src" / "clocks.js").read_text().replace("export const", "const").replace("export function", "function")
page = (ROOT / "src" / "shell.html").read_text()
page = (page.replace("{{ESSAY}}", essay).replace("{{CONTENTS}}", "".join(toc)).replace("{{HERO_IMG}}", hero_img)
        .replace("{{CLOCKS_JS}}", clocks_js).replace("{{PAGE_JS}}", (ROOT / "src" / "page.js").read_text()))
(ROOT / "index.html").write_text(page)

# Remove processed plates no longer used
for f in OUT.glob("*.jpg"):
    if f.name not in used:
        f.unlink()
(OUT / "credits.json").write_text(json.dumps([{k: v for k, v in manifest[f].items() if not k.startswith("_")} for f in sorted(set(used))], indent=1, ensure_ascii=False))
total = sum(f.stat().st_size for f in OUT.glob("*.jpg"))
print(f"index.html written; {len(set(used))} plates, {total/1e6:.1f} MB")
