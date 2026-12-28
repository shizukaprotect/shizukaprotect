#!/usr/bin/env python3
"""Draws assets/buttons/*.svg and assets/cards/*.svg.

Text is turned into outlines, so it looks the same on every device; an SVG in a README cannot load
fonts. Needs fontTools and the Inter fonts (SIL Open Font License, https://rsms.me/inter/).
Usage: python3 scripts/build-assets.py [folder with Inter-*.otf]
"""
import pathlib
import random
import re
import sys
from html import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONTS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/opentype/inter")

NIGHT, DEEP, LINE = "#0d1730", "#070a14", "#3a5190"
ICE, VIOLET, SNOW = "#9fd8ff", "#8b7bff", "#eaf4ff"


class Font:
    def __init__(self, name):
        self.font = TTFont(FONTS / f"{name}.otf")
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()
        self.em = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.em

    def path(self, text, x, y, size, fill):
        k = size / self.em
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


BOLD, SEMI, REG = Font("Inter-ExtraBold"), Font("Inter-SemiBold"), Font("Inter-Medium")


def icon(name, x, y, size, stroke):
    svg = (ROOT / "icons" / f"{name}.svg").read_text()
    body = re.sub(r"\s+", " ", re.search(r"<svg.*?>(.*)</svg>", svg, re.S).group(1)).strip()
    return (f'<g transform="translate({x} {y}) scale({size / 24:.4g})" fill="none" stroke="{stroke}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</g>')


def svg(path, w, h, label, body):
    path.parent.mkdir(exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
                    f'aria-label="{escape(label, True)}">{body}</svg>\n')


def button(file, name, label, primary=False):
    # Badge size, so that a row of four fits on one line on a phone. The empty 2 px at the sides are the gaps.
    size, pad, gap, h, ico = 11, 6, 4, 24, 12
    w = round(pad + ico + gap + SEMI.width(label, size) + pad)
    ink = "#0a1024" if primary else SNOW
    face = "url(#f)" if primary else NIGHT
    edge = "#ffffff" if primary else LINE
    body = (f'<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ICE}"/>'
            f'<stop offset="1" stop-color="#a79bff"/></linearGradient></defs><g transform="translate(2 2)">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7" fill="{face}" stroke="{edge}" '
            f'stroke-opacity="{".45" if primary else "1"}"/>'
            + icon(name, pad, 6, ico, ink if primary else ICE) + SEMI.path(label, pad + ico + gap, 16, size, ink) + "</g>")
    svg(ROOT / "buttons" / f"{file}.svg", w + 4, h + 4, label, body)


def pine(x, y, k):
    """A snow-tipped pine whose foot is at x, y."""
    p = lambda pts: " ".join(f"{x + a * k:.1f},{y - b * k:.1f}" for a, b in pts)
    return (f'<polygon points="{p([(-26, 0), (26, 0), (0, 44)])}" fill="#0b1328"/>'
            f'<polygon points="{p([(-21, 24), (21, 24), (0, 64)])}" fill="#0d1730"/>'
            f'<polygon points="{p([(-15, 46), (15, 46), (0, 84)])}" fill="#101c3a"/>'
            f'<polygon points="{p([(-6.5, 67), (-2, 70), (2, 66.5), (6.5, 67), (0, 84)])}" fill="#eaf4ff"/>')


def winter(w, h, glow, seed):
    """Night sky, moon, pines, snowy hills and falling snow."""
    r = random.Random(seed)
    stars = "".join(f"M{r.randint(20, w - 20)} {r.randint(12, h - 90)}h.01" for _ in range(46))
    flakes = ""
    for _ in range(34):
        x, size, secs = r.randint(0, w), r.uniform(1.4, 3.6), r.uniform(7, 15)
        # A negative delay starts each flake part-way down; cy is where it rests when motion is reduced.
        flakes += (f'<circle class="s" cx="{x}" cy="{r.randint(0, h)}" r="{size:.1f}" '
                   f'style="animation-duration:{secs:.1f}s;animation-delay:-{r.uniform(0, secs):.1f}s"/>')
    return (f'<style>.s{{fill:#fff;fill-opacity:.6;animation:f linear infinite}}@keyframes f{{from{{transform:translate(0,-{h}px)}}'
            f'to{{transform:translate(26px,{h}px)}}}}@media(prefers-reduced-motion:reduce){{.s{{animation:none}}}}</style>'
            f'<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{DEEP}"/>'
            f'<stop offset=".65" stop-color="#121a33"/><stop offset="1" stop-color="#26335f"/></linearGradient>'
            f'<radialGradient id="g" cx=".1" cy=".4" r=".5"><stop offset="0" stop-color="{glow}" stop-opacity=".28"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="o"><stop offset=".5" stop-color="#f4f8ff"/><stop offset=".56" stop-color="#cfe3ff" stop-opacity=".3"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="m" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="24"><stop offset="0" stop-color="#e3f3ff"/>'
            f'<stop offset="1" stop-color="{glow}"/></linearGradient>'
            f'<linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3deff"/><stop offset="1" stop-color="{glow}"/></linearGradient>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs><g clip-path="url(#c)">'
            f'<rect width="{w}" height="{h}" fill="url(#b)"/><rect width="{w}" height="{h}" fill="url(#g)"/>'
            f'<path d="{stars}" stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="{w - 82}" cy="62" r="52" fill="url(#o)"/>'
            f'<path d="M0 {h - 40}Q200 {h - 74} 430 {h - 42}T{w} {h - 56}V{h}H0z" fill="#3a4a7d"/>'
            + pine(w - 190, h - 22, .8) + pine(w - 48, h - 22, 1.15) + pine(w - 122, h - 16, 1.35)
            + f'<path d="M0 {h - 20}Q240 {h - 40} 520 {h - 20}T{w} {h - 24}V{h}H0z" fill="#dbe8fb"/>'
            f'<path d="M0 {h - 8}Q300 {h - 24} 600 {h - 9}T{w} {h - 12}V{h}H0z" fill="#fff"/>{flakes}</g>')


def card(file, name, tagline, glow, chips, mark):
    """mark(x, y, size) draws the project's icon."""
    w, h = 960, 232
    body = winter(w, h, glow, name)
    body += (f'<rect x="32" y="38" width="104" height="104" rx="24" fill="{NIGHT}" stroke="{glow}" stroke-opacity=".7" '
             f'stroke-width="2.5"/>') + mark(56, 62, 56)
    body += BOLD.path(name, 160, 80, 50, "#ffffff") + REG.path(tagline, 162, 118, 27, "#c6d2ec")
    x = 162
    for c in chips:
        cw = SEMI.width(c, 22) + 30
        body += (f'<rect x="{x:.1f}" y="136" width="{cw:.1f}" height="36" rx="18" fill="{NIGHT}" fill-opacity=".8" stroke="#fff" '
                 f'stroke-opacity=".22"/>') + SEMI.path(c, x + 15, 162, 22, SNOW)
        x += cw + 10
    assert x < w - 200, (name, x)
    svg(ROOT / "cards" / f"{file}.svg", w, h, f"{name}: {tagline}. {', '.join(chips)}.", body)


def lucide(name):
    return lambda x, y, size: icon(name, x, y, size, "url(#m)")


def dog(x, y, size):
    d = re.search(r' d="([^"]+)"', (ROOT / "icons" / "sniffing-dog.svg").read_text()).group(1)
    return f'<g transform="translate({x - 9} {y - 9}) scale({(size + 18) / 512:.4f})" fill="url(#d)"><path d="{d}"/></g>'


def logo(x, y, size):
    """FrostKey's own logo, without its background."""
    svg = (ROOT / "icons" / "frostkey.svg").read_text()
    defs = re.search(r"<clipPath.*?</clipPath>", svg, re.S).group(0) + re.search(r'<linearGradient id="hub".*?</linearGradient>', svg, re.S).group(0)
    mark = re.search(r'<g transform="translate\(256 256\).*</g>(?=</svg>)', svg, re.S).group(0)
    # Clip path and gradient names must not clash with those of the scenery.
    body = (f"<defs>{defs}</defs>" + mark).replace('id="r"', 'id="fr"').replace("url(#r)", "url(#fr)")
    return f'<g transform="translate({x - 19} {y - 19}) scale({(size + 38) / 512:.4f})">{body}</g>'


card("hushhound", "hushhound", "Finds leaked keys and passwords in code and git", VIOLET,
     ["254 rules + ML", "2.1× gitleaks", "Live-key checks"], dog)
card("frostkey", "FrostKey", "A crypto toolkit that runs on your own device", ICE,
     ["Argon2id", "AES-256-GCM", "age files", "JWT"], logo)
card("shizukalab", "ShizukaProtect", "Compile, inspect and protect your own Lua code", "#58d6c0",
     ["Lua 5.1 / 5.3 / 5.4", "C++17 engine", "Android"], lucide("code-xml"))
card("sentineld", "sentineld", "Spots web attacks in logs, requests and code", "#ff9ab0",
     ["15 agents", "No dependencies", "Live demo"], lucide("radar"))
card("mediashizu", "MediaShizu", "Downloads video and audio on your own device", "#ffd08a",
     ["Android", "Windows", "macOS", "Linux"], lucide("clapperboard"))
card("fotoshizu", "FotoShizu", "Delete or keep, the moment a photo arrives", "#8fe3a8",
     ["Android 11+", "No internet access", "Undo"], lucide("images"))

for args in [
    ("projects", "layers", "Projects"), ("about", "user", "About"), ("stack", "terminal", "Tech stack"), ("stats", "chart-column", "Stats"),
    ("repositories", "folder-git-2", "Repositories"),
    ("install", "download", "Install", True), ("website", "globe", "Website"), ("benchmark", "chart-column", "Benchmark"),
    ("action", "store", "Action"), ("security", "shield-check", "Security"),
    ("live-demo", "play", "Live demo", True), ("download", "download", "Download", True),
    ("source", "code-xml", "Source"), ("changelog", "scroll-text", "Changelog"),
]:
    button(*args)
