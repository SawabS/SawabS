"""Shared drawing kit for the profile cards.

Look: the "Ask the Footage" engine UI from the AI Olympiad 2026 repo. Dark
first, IBM Plex Sans and Mono, two-tone headlines, tracked mono eyebrows, the
azure-orange-green brand rule, 24px cards with a 1px rim and a soft top glow.
The light theme uses the engine's milk palette. Fonts are bundled in fonts/
(SIL OFL) and each SVG embeds only the glyphs it uses.

Motion uses Apple's spring model (WWDC23, "Animate with springs"): a spring is
a perceptual duration plus a bounce, with mass 1, stiffness (2*pi/duration)^2
and damping ratio 1 - bounce. spring() samples the real curve into a CSS
linear() easing, so the cards move on spring physics.
"""
import base64
import io
import json
import math
import os
from collections import defaultdict
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
USER = "SawabS"

WIDE, HALF, THIRD = 840, 412, 272

PALETTES = {
    "dark": dict(card="#17181F", card2="#20212A", well="#20212A", ink="#F5F6F8", ink2="#A3A6B4",
                 ink3="#858897", rim="#2B2D38", glow=("#FFFFFF", .055),
                 azure="#1D74FF", azureT="#5B8FFF", green="#11E7AA", greenT="#11E7AA",
                 orange="#F75D21", orangeT="#FF7A45", amber="#F7C843", amberT="#F7C843",
                 feat="#172025", feat_rim="#18886C", on_accent="#070709"),
    "light": dict(card="#FFFDF9", card2="#FFFEFB", well="#F2EFE8", ink="#1C1A17", ink2="#4E4A43",
                  ink3="#6B665D", rim="#E8E3D9", glow=("#1D74FF", .035),
                  azure="#1D74FF", azureT="#1559C7", green="#0BB889", greenT="#087A5C",
                  orange="#E04E16", orangeT="#B53A0D", amber="#D4A20F", amberT="#86670A",
                  feat="#F7FCF8", feat_rim="#86D8BD", on_accent="#FFFFFF"),
}
BRAND = ("#1D74FF", "#F75D21", "#11E7AA")   # azure, orange, green

FILES = {("sans", 400): "PlexSans-400", ("sans", 500): "PlexSans-500", ("sans", 600): "PlexSans-600",
         ("sans", 700): "PlexSans-700", ("mono", 400): "PlexMono-400", ("mono", 500): "PlexMono-500",
         ("arabic", 500): "PlexArabic-500", ("arabic", 600): "PlexArabic-600"}
FACE = {"sans": "S", "mono": "M", "arabic": "A"}
STACK = {"S": "S,'IBM Plex Sans',A,system-ui,sans-serif",
         "M": "M,'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,monospace",
         "A": "A,'IBM Plex Sans Arabic',S,system-ui,sans-serif"}

_fonts = {}


def font(family, weight):
    key = (family, weight)
    if key not in _fonts:
        _fonts[key] = TTFont(os.path.join(HERE, "fonts", FILES[key] + ".ttf"))
    return _fonts[key]


def measure(text, size, weight=400, family="sans", track=0.0):
    f = font(family, weight)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    w = sum(hmtx[cmap[ord(c)]][0] if ord(c) in cmap else upm * .5 for c in text) * size / upm
    return w + track * size * len(text)


def wrap(text, width, size, weight=400, family="sans"):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, size, weight, family) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


# ---------------------------------------------------------------- springs
def spring_value(t, duration, bounce):
    w0 = 2 * math.pi / duration
    zeta = 1 - bounce if bounce >= 0 else 1 / (1 + bounce)
    if abs(zeta - 1) < 1e-9:
        return 1 - math.exp(-w0 * t) * (1 + w0 * t)
    if zeta < 1:
        wd = w0 * math.sqrt(1 - zeta ** 2)
        return 1 - math.exp(-zeta * w0 * t) * (math.cos(wd * t) + zeta * w0 / wd * math.sin(wd * t))
    r = math.sqrt(zeta ** 2 - 1)
    a, b = -w0 * (zeta - r), -w0 * (zeta + r)
    return 1 - (b * math.exp(a * t) - a * math.exp(b * t)) / (b - a)


def spring(duration=0.5, bounce=0.0, eps=0.002, points=48):
    """(CSS linear() easing, settle time in s) for an Apple spring."""
    t, dt, settle = 0.0, 1 / 600, 0.0
    while t < duration * 6:
        if abs(1 - spring_value(t, duration, bounce)) > eps:
            settle = t
        t += dt
    settle += dt
    vals = [spring_value(settle * i / points, duration, bounce) for i in range(points)] + [1]
    return "linear(" + ",".join(f"{v:.4f}".rstrip("0").rstrip(".") or "0" for v in vals) + ")", settle


SMOOTH = dict(duration=0.5, bounce=0.0)   # Apple's .smooth
SNAPPY = dict(duration=0.5, bounce=0.15)  # .snappy
BOUNCY = dict(duration=0.5, bounce=0.3)   # .bouncy


# ---------------------------------------------------------------- svg
def _face(family, weight, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = []
    opts.notdef_outline = True
    # recalcTimestamp=False keeps builds byte-identical, so refreshes don't rewrite cards
    f = TTFont(os.path.join(HERE, "fonts", FILES[(family, weight)] + ".ttf"), recalcTimestamp=False)
    s = subset.Subsetter(opts)
    s.populate(text="".join(sorted(chars)) + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return (f"@font-face{{font-family:{FACE[family]};font-weight:{weight};"
            f"font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")


ICONS = json.load(open(os.path.join(HERE, "icons.json")))        # Simple Icons, CC0
LUCIDE = json.load(open(os.path.join(HERE, "lucide.json")))      # Lucide, ISC (LICENSE-lucide.txt)
# Official logos and favicons, per theme (see LOGOS.md for sources and licences)
LOGOS = json.load(open(os.path.join(HERE, "logos.json")))


def mix(a, b, t):
    """Blend hex colour a toward b by t (0 gives a, 1 gives b)."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


class Card:
    def __init__(self, w, h, theme, label):
        self.w, self.h, self.theme, self.label = w, h, theme, label
        self.p = PALETTES[theme]
        self.parts, self.css, self.defs = [], [], []
        self.used = defaultdict(set)
        self.ids = 0

    def uid(self, stem):
        self.ids += 1
        return f"{stem}{self.ids}"

    def add(self, raw):
        self.parts.append(raw)

    def color(self, c):
        return self.p.get(c, c)

    def text(self, x, y, s, size=14, weight=400, fill="ink", family="sans", anchor="start",
             track=None, cls=None, extra=""):
        self.used[(family, weight)].update(s)
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        c = f' class="{cls}"' if cls else ""
        if track is None:
            track = -0.04 if size >= 30 else (-0.02 if size >= 18 else 0)
        t = f' letter-spacing="{track}em"' if track else ""
        d = ' direction="rtl"' if family == "arabic" else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{STACK[FACE[family]]}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{self.color(fill)}"{a}{c}{t}{d}{extra}>{escape(s)}</text>')

    def eyebrow(self, x, y, s, fill="ink3", anchor="start"):
        """Tracked uppercase mono label, as in the engine's page header."""
        self.text(x, y, s.upper(), size=11, weight=500, family="mono", fill=fill, anchor=anchor, track=0.18)

    def two_tone(self, x, y, first, second, size, weight=600, cls=None):
        """A headline whose second half drops to the tertiary ink ('Upload. Index once.')."""
        self.used[("sans", weight)].update(first + second)
        c = f' class="{cls}"' if cls else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{STACK["S"]}" font-size="{size}" font-weight="{weight}" '
                 f'letter-spacing="-0.04em"{c}><tspan fill="{self.p["ink"]}">{escape(first)}</tspan>'
                 f'<tspan fill="{self.p["ink3"]}">{escape(second)}</tspan></text>')

    def icon(self, slug, x, y, size, color=None):
        ic = ICONS[slug]
        self.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" '
                 f'fill="{self.color(color) if color else "#" + ic["hex"]}" d="{ic["path"]}"/>')

    def glyph(self, name, x, y, size, color="ink", width=2):
        """A Lucide line icon in a size x size box."""
        k = size / 24
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="none" stroke="{self.color(color)}" '
                 f'stroke-width="{width / k * k:.2f}" stroke-linecap="round" stroke-linejoin="round">{LUCIDE[name]}</g>')

    def logo(self, key, x, y, size):
        """An official logo or favicon tile, embedded so the README makes no outside calls."""
        b64 = base64.b64encode(LOGOS[key][self.theme].encode()).decode()
        self.add(f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{b64}"/>')

    def tile(self, x, y, size, accent, name=None, brand=None, radius=None):
        """The engine's pictogram tile: a soft tinted square holding one icon."""
        p = self.p
        col = p.get(accent, accent)
        dark = self.theme == "dark"
        fill = mix(col, p["card"], .84 if dark else .88)
        rim = mix(col, p["card"], .62 if dark else .7)
        r = radius or size * .3
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{r:.1f}" fill="{fill}" stroke="{rim}"/>')
        g = size * .5
        if name:
            ink = col if dark else mix(col, "#000000", .18)
            self.glyph(name, x + (size - g) / 2, y + (size - g) / 2, g, ink, 2)
        elif brand:
            self.icon(brand, x + (size - g) / 2, y + (size - g) / 2, g, col)

    def frame(self, radius=24, featured=False, glow=True):
        """Card surface: 1px rim, generous radius, a soft light from the top edge."""
        p = self.p
        fill, rim = (p["feat"], p["feat_rim"]) if featured else (p["card"], p["rim"])
        self.add(f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="{radius}" fill="{fill}" stroke="{rim}"/>')
        if glow:
            g = self.uid("gw")
            col, op = p["glow"]
            self.defs.append(f'<radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="{self.w * .42:.0f}" cy="0" '
                             f'r="{min(self.w, 520) * .55:.0f}">'
                             f'<stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
                             f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
            self.add(f'<rect x="1" y="1" width="{self.w - 2}" height="{self.h - 2}" rx="{radius}" fill="url(#{g})"/>')

    def rule(self, x, y, w, cls=None):
        """The 2px azure, orange and green brand rule."""
        g = self.uid("br")
        self.defs.append(f'<linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="{BRAND[0]}"/>'
                         f'<stop offset=".5" stop-color="{BRAND[1]}"/><stop offset="1" stop-color="{BRAND[2]}"/></linearGradient>')
        c = f' class="{cls}"' if cls else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="2" rx="1" fill="url(#{g})"{c}/>')

    def chip(self, x, y, label, kind="outline", size=12.5, h=28, icon=None, glyph=None, brand_color=False):
        """Pill chip. icon = Simple Icons brand slug, glyph = Lucide name."""
        p = self.p
        lead = 20 if (icon or glyph) else 0
        w = measure(label, size, 500) + 24 + lead
        if kind == "outline":
            bg, fg, st = p["card"], p["ink2"], f' stroke="{p["rim"]}"'
        else:
            light = self.theme == "light"
            bg = {"green": "#D8FFF3", "azure": "#DCE9FF", "orange": "#FFE4D8"}[kind] if light else p[kind]
            fg = p[kind + "T"] if light else ("#F5F6F8" if kind == "azure" else "#070709")
            st = ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{bg}"{st}/>')
        tx = x + 12
        if icon:
            col = None if brand_color else "ink2"
            if brand_color and self.theme == "dark" and ICONS[icon]["hex"].upper() in ("000000", "181717", "222222", "02262B", "0F0F0F"):
                col = "ink2"
            self.icon(icon, tx, y + (h - 14) / 2, 14, col)
            tx += 20
        elif glyph:
            self.glyph(glyph, tx, y + (h - 14) / 2, 14, fg if kind != "outline" else "ink3", 2.2)
            tx += 20
        self.text(tx, y + h / 2 + size * .35, label, size=size, weight=500, fill=fg)
        return w

    def render(self):
        faces = "".join(_face(f, w, ch) for (f, w), ch in sorted(self.used.items()))
        style = (faces + ".sp{transform-box:fill-box;transform-origin:center}"
                 + "".join(self.css)
                 + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
        label = escape(self.label, {'"': "&quot;"})
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}">'
                f'<title>{label}</title><style>{style}</style>{defs}{"".join(self.parts)}</svg>')


def save(name, theme, svg):
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, f"{name}-{theme}.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)


def both(name, build):
    for theme in PALETTES:
        save(name, theme, build(theme).render())
