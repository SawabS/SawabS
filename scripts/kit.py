"""Shared drawing kit for the profile cards.

Every card is a plain SVG with a light and a dark version. Text is set in
Vazirmatn (SIL OFL, see fonts/OFL.txt), a family that covers both Latin and
Kurdish Arabic script. Each SVG embeds only the glyphs it uses, so the cards
look the same for every visitor while staying small.
"""
import base64
import io
import json
import os
from collections import defaultdict
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
USER = "SawabS"

WIDE = 840          # full-row card width
HALF = 412          # two cards per row at width="49%"
THIRD = 272         # three cards per row at width="32%"

# Slate night for dark mode, cool paper for light mode. The three accents are
# the colours of the Kurdish flag: the sun, the green and the red.
PALETTES = {
    "dark": dict(bg="#111C26", edge="#22323F", ink="#E7EEF3", muted="#8FA2B1",
                 faint="#18252F", line="#263846",
                 sun="#F2B53A", green="#3DB36C", red="#EA5A50",
                 heat=["#1A2731", "#1D4A33", "#23703F", "#2E9A52", "#4CC873"]),
    "light": dict(bg="#F5F8FA", edge="#D4DDE4", ink="#14212B", muted="#55687A",
                  faint="#E9EEF2", line="#CBD6DE",
                  sun="#A86F00", green="#1C8048", red="#C2362F",
                  heat=["#E3E9EE", "#B5DEC3", "#7CC496", "#3E9E63", "#1C7340"]),
}
ACCENTS = ("sun", "green", "red")

WEIGHTS = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
_fonts = {}


def font(weight):
    if weight not in _fonts:
        _fonts[weight] = TTFont(os.path.join(HERE, "fonts", f"Vazirmatn-{WEIGHTS[weight]}.ttf"))
    return _fonts[weight]


def measure(text, size, weight=400):
    """Width of a single line of text in px (no kerning, close enough for layout)."""
    f = font(weight)
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    total = 0
    for ch in text:
        gid = cmap.get(ord(ch))
        total += hmtx[gid][0] if gid else upm * 0.5
    return total * size / upm


def wrap(text, width, size, weight=400):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, size, weight) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _face(weight, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]       # keep Arabic-script joining forms
    opts.name_IDs = []
    opts.notdef_outline = True
    f = TTFont(os.path.join(HERE, "fonts", f"Vazirmatn-{WEIGHTS[weight]}.ttf"))
    s = subset.Subsetter(opts)
    s.populate(text="".join(sorted(chars)) + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:V;font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")


ICONS = json.load(open(os.path.join(HERE, "icons.json")))


class Card:
    """Collects shapes and text, then writes one themed SVG."""

    def __init__(self, w, h, theme, label):
        self.w, self.h, self.theme, self.label = w, h, theme, label
        self.p = PALETTES[theme]
        self.parts, self.css = [], []
        self.used = defaultdict(set)

    def add(self, raw):
        self.parts.append(raw)

    def text(self, x, y, s, size=14, weight=400, fill="ink", anchor="start", cls=None, extra=""):
        self.used[weight].update(s)
        color = self.p.get(fill, fill)
        c = f' class="{cls}"' if cls else ""
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{color}"{a}{c}{extra}>{escape(s)}</text>')

    def icon(self, slug, x, y, size, color=None):
        """Draw a Simple Icons glyph (CC0) scaled into a size x size box."""
        ic = ICONS[slug]
        fill = color or "#" + ic["hex"]
        k = size / 24
        self.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="{fill}" d="{ic["path"]}"/>')

    def render(self, frame=True):
        faces = "".join(_face(w, chars) for w, chars in sorted(self.used.items()))
        style = (faces + "text{font-family:V,'Segoe UI',Tahoma,sans-serif;"
                 "font-feature-settings:'tnum' 1}"
                 + "".join(self.css)
                 + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
        bg = ""
        if frame:
            bg = (f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="14" '
                  f'fill="{self.p["bg"]}" stroke="{self.p["edge"]}"/>')
        label = escape(self.label)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}">'
                f'<title>{label}</title><style>{style}</style>{bg}{"".join(self.parts)}</svg>')


def save(name, theme, svg):
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, f"{name}-{theme}.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)


def both(name, build):
    """Render build(theme) -> Card for both themes and save them."""
    for theme in PALETTES:
        save(name, theme, build(theme).render())
