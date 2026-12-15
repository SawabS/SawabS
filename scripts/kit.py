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

# ---------------------------------------------------------------- seasons
# The cards dress for the season they are drawn in. The refresh workflow redraws
# them every few hours, so the decoration changes on its own. Set PROFILE_SEASON
# to preview another season.
import datetime as _dt
import random as _random
import zlib as _zlib

SEASONS = {
    "winter": dict(particles="snow", cap=True, orn=("#7FB6FF", "#5B8FD9"), tint="#8EC5FF"),
    "spring": dict(particles="petals", cap=False, orn=("#FF8FB1", "#D9577F"), tint="#FFD36E"),   # Newroz
    "summer": dict(particles="sparkles", cap=False, orn=("#FFC857", "#C98A00"), tint="#FFC857"),
    "autumn": dict(particles="leaves", cap=False, orn=("#F2994A", "#C46A1C"), tint="#F2994A"),
}


def season_now():
    forced = os.environ.get("PROFILE_SEASON")
    if forced in SEASONS:
        return forced
    m = _dt.datetime.now(_dt.timezone.utc).month
    return {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
            6: "summer", 7: "summer", 8: "summer"}.get(m, "autumn")


SEASON = season_now()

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
        self.top_layer = []
        self.capped = False
        self.radius = 24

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

    def frame(self, radius=24, featured=False, glow=True, particles=0, on_top=False, ornaments=True):
        """Card surface: 1px rim, generous radius, a soft light from the top edge,
        then the season: a frosted tint, zakhrafa rosettes and falling particles."""
        p = self.p
        self.radius = radius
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
        self.clip_id = self.uid("cc")
        self.defs.append(f'<clipPath id="{self.clip_id}"><rect x="1" y="1" width="{self.w - 2}" height="{self.h - 2}" rx="{radius}"/></clipPath>')
        season = SEASONS[SEASON]
        # frost: a cool sheen falling from the top edge
        fr = self.uid("fr")
        self.defs.append(f'<linearGradient id="{fr}" x1="0" y1="0" x2="0" y2="1">'
                         f'<stop offset="0" stop-color="{season["tint"]}" stop-opacity="{.10 if self.theme == "dark" else .16}"/>'
                         f'<stop offset=".5" stop-color="{season["tint"]}" stop-opacity="0"/></linearGradient>')
        self.add(f'<rect x="1" y="1" width="{self.w - 2}" height="{min(self.h - 2, 220)}" rx="{radius}" fill="url(#{fr})"/>')
        if ornaments:
            self._rosettes()
        if particles and not on_top:
            self.add(self._particles(particles))
        if particles and on_top:
            self.top_layer.append(self._particles(particles))
        self.capped = season["cap"]

    # -- zakhrafa ------------------------------------------------------------
    def _rng(self, salt=""):
        return _random.Random(_zlib.crc32((self.label + salt).encode()))

    def rosette(self, cx, cy, r, color, op):
        """The Kurdish eight-point star (two squares turned 45 degrees) with ring and
        dots. In winter each point grows ice dendrites, so the star becomes a snowflake."""
        pts = lambda rot, rr=r: " ".join(f"{cx + rr * math.cos(math.radians(a + rot)):.1f},{cy + rr * math.sin(math.radians(a + rot)):.1f}"
                                          for a in (0, 90, 180, 270))
        dots = "".join(f'<circle cx="{cx + r * 1.22 * math.cos(math.radians(a + 22.5)):.1f}" '
                       f'cy="{cy + r * 1.22 * math.sin(math.radians(a + 22.5)):.1f}" r="{r * .055:.1f}"/>'
                       for a in range(0, 360, 45))
        ice = ""
        if SEASON == "winter":
            arms = []
            for a in range(0, 360, 45):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                x1, y1 = cx + r * ca, cy + r * sa
                x2, y2 = cx + r * 1.75 * ca, cy + r * 1.75 * sa
                arms.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
                for t, ln in ((.35, .32), (.7, .22)):
                    bx, by = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                    for side in (-1, 1):
                        ang = math.radians(a + side * 40)
                        arms.append(f"M{bx:.1f} {by:.1f}l{r * ln * math.cos(ang):.1f} {r * ln * math.sin(ang):.1f}")
            ice = f'<path d="{"".join(arms)}" stroke-linecap="round"/>'
        return (f'<g opacity="{op}" fill="none" stroke="{color}" stroke-width="1.3">'
                f'<polygon points="{pts(0)}"/><polygon points="{pts(45)}"/>'
                f'<polygon points="{pts(22.5, r * .62)}" stroke-width=".9"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r * .36:.1f}"/><circle cx="{cx}" cy="{cy}" r="{r * .14:.1f}" fill="{color}"/>'
                f'{ice}<g fill="{color}" stroke="none">{dots}</g></g>')

    def frost(self, cx, cy, size, angle, color, op, salt=""):
        """Window frost: a fern of ice that branches as it grows from a corner."""
        rnd = self._rng("fern" + salt)
        segs = []

        def grow(x, y, ang, ln, depth):
            if depth == 0 or ln < 2.5:
                return
            x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang)
            segs.append(f"M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}")
            n = 4 if depth > 2 else 3
            for k in range(1, n):
                t = k / n
                bx, by = x + (x2 - x) * t, y + (y2 - y) * t
                for side in (-1, 1):
                    grow(bx, by, ang + side * rnd.uniform(.85, 1.15), ln * rnd.uniform(.3, .42) * (1.15 - t * .5), depth - 1)
            grow(x2, y2, ang + rnd.uniform(-.25, .25), ln * .55, depth - 1)

        for k in range(3):
            grow(cx, cy, math.radians(angle + (k - 1) * 28), size * rnd.uniform(.75, 1), 3)
        return (f'<path d="{"".join(segs)}" fill="none" stroke="{color}" stroke-width=".8" '
                f'stroke-linecap="round" opacity="{op}"/>')

    def _rosettes(self):
        col = SEASONS[SEASON]["orn"][0 if self.theme == "dark" else 1]
        op = .18 if self.theme == "dark" else .22
        r = max(14, min(40, self.h * .17))
        out = self.rosette(self.w - r * .55, self.h - r * .55, r, col, op)
        if self.w > 500:
            out += self.rosette(r * .5, self.h - r * .5, r * .6, col, op * .85)
        if SEASON == "winter":
            fcol = "#CFE6FF" if self.theme == "dark" else "#8DB9E8"
            fop = .28 if self.theme == "dark" else .45
            sz = max(16, min(46, self.h * .2))
            out += self.frost(2, self.h - 2, sz, -45, fcol, fop, "bl")
        self.add(f'<g clip-path="url(#{self.clip_id})">{out}</g>')

    def kilim(self, x, y, w, color, op=.3, woven=False):
        """A kilim band: a chain of diamonds with dots, as woven on Kurdish rugs.
        woven=True uses the rug's own madder red, indigo and saffron."""
        step, h = 18, 7
        n = int((w - step) // step)
        if woven:
            cols = ["#B8322A", "#2E4E8F", "#D9A21B"]
            parts = []
            for i in range(n):
                cx = x + i * step + step / 2
                col = cols[i % 3]
                parts.append(f'<path d="M{cx - step / 2:.1f} {y}l{step / 2} {-h}l{step / 2} {h}l{-step / 2} {h}z" fill="{col}"/>'
                             f'<path d="M{cx - 3.2:.1f} {y}l3.2 -3.2l3.2 3.2l-3.2 3.2z" fill="#F7F1E3"/>'
                             f'<circle cx="{cx:.1f}" cy="{y}" r="1.1" fill="{col}"/>')
            edge = (f'<path d="M{x} {y - h - 3}H{x + n * step}M{x} {y + h + 3}H{x + n * step}" stroke="{cols[0]}" '
                    f'stroke-width="1.4" stroke-dasharray="3 3"/>')
            self.add(f'<g opacity="{op}">{edge}{"".join(parts)}</g>')
            return
        d = "".join(f"M{x + i * step:.1f} {y}l{step / 2} {-h}l{step / 2} {h}l{-step / 2} {h}z" for i in range(n))
        dots = "".join(f'<circle cx="{x + i * step + step / 2:.1f}" cy="{y}" r="1.4"/>' for i in range(n))
        self.add(f'<g opacity="{op}"><path d="{d}" fill="none" stroke="{color}" stroke-width="1.1"/>'
                 f'<g fill="{color}">{dots}</g></g>')

    # -- falling particles -----------------------------------------------------
    def _particles(self, n):
        kind = SEASONS[SEASON]["particles"]
        rnd = self._rng("p")
        dark = self.theme == "dark"
        out, css = [], []
        for i in range(n):
            x, y = rnd.uniform(8, self.w - 8), rnd.uniform(6, self.h - 6)
            size = rnd.uniform(.6, 1.4)
            dur = rnd.uniform(9, 17) * (self.h / 400) ** .35
            sway = rnd.uniform(4, 12)
            cls = f"pt{i}"
            if kind == "snow":
                depth = (0, 0, 0, 1, 1, 2)[i % 6]          # far, mid, near
                size = (.5, .9, 1.6)[depth] * rnd.uniform(.85, 1.15)
                dur = (22, 15, 9)[depth] * rnd.uniform(.85, 1.15) * (self.h / 400) ** .35
                sway = (4, 8, 14)[depth] * rnd.uniform(.7, 1.3)
                col = "#FFFFFF" if dark else "#8EBCEB"
                op = (.35, .6, .85)[depth] * (1 if dark else 1.05)
                if rnd.random() < .3:
                    a = 4.5 * size
                    arms = "".join(f'<line x1="{x}" y1="{y}" x2="{x + a * math.cos(math.radians(t)):.1f}" '
                                   f'y2="{y + a * math.sin(math.radians(t)):.1f}"/>' for t in range(0, 360, 60))
                    shape = f'<g stroke="{col}" stroke-width="1.1" stroke-linecap="round" opacity="{op:.2f}">{arms}</g>'
                else:
                    shape = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.6 * size:.1f}" fill="{col}" opacity="{op:.2f}"/>'
            elif kind == "petals":
                col = rnd.choice(["#FF8FB1", "#FFD36E", "#FFFFFF", "#8DE3A5"])
                shape = (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{3.2 * size:.1f}" ry="{1.8 * size:.1f}" fill="{col}" '
                         f'opacity=".7" transform="rotate({rnd.uniform(0, 180):.0f} {x:.1f} {y:.1f})"/>')
            elif kind == "leaves":
                col = rnd.choice(["#F2994A", "#E0563B", "#F2C94C", "#B5651D"])
                l = 5 * size
                shape = (f'<path d="M{x:.1f} {y - l:.1f}Q{x + l * .8:.1f} {y:.1f} {x:.1f} {y + l:.1f}Q{x - l * .8:.1f} {y:.1f} {x:.1f} {y - l:.1f}z" '
                         f'fill="{col}" opacity=".7" transform="rotate({rnd.uniform(-60, 60):.0f} {x:.1f} {y:.1f})"/>')
            else:   # sparkles
                col = "#FFE29A"
                l = 4 * size
                shape = (f'<path d="M{x:.1f} {y - l:.1f}L{x + l * .25:.1f} {y - l * .25:.1f}L{x + l:.1f} {y:.1f}L{x + l * .25:.1f} {y + l * .25:.1f}'
                         f'L{x:.1f} {y + l:.1f}L{x - l * .25:.1f} {y + l * .25:.1f}L{x - l:.1f} {y:.1f}L{x - l * .25:.1f} {y - l * .25:.1f}z" '
                         f'fill="{col}" opacity=".75"/>')
            delay = -rnd.uniform(0, dur)
            if kind == "sparkles":       # twinkle in place
                css.append(f".{cls}{{transform-box:fill-box;transform-origin:center;animation:tw {dur / 4:.2f}s {delay / 4:.2f}s ease-in-out infinite alternate}}")
                out.append(f'<g class="{cls}">{shape}</g>')
                continue
            fall_from, fall_to = -(y + 14), self.h - y + 14
            css.append(f".{cls}{{animation:fa{i} {dur:.2f}s {delay:.2f}s linear infinite}}"
                       f"@keyframes fa{i}{{from{{transform:translate(0,{fall_from:.0f}px)}}"
                       f"50%{{transform:translate({sway:.0f}px,{(fall_from + fall_to) / 2:.0f}px)}}"
                       f"to{{transform:translate(0,{fall_to:.0f}px)}}}}")
            out.append(f'<g class="{cls}">{shape}</g>')
        if kind == "sparkles":
            css.append("@keyframes tw{from{opacity:.15;transform:scale(.5)}to{opacity:1;transform:scale(1)}}")
        self.css += css
        return f'<g clip-path="url(#{self.clip_id})">{"".join(out)}</g>'

    # -- snow on the top edge ----------------------------------------------------
    def snowcap(self, x0, y0, w, radius, depth=None, salt=""):
        """Snow resting along a card's top edge, with soft drips, like frosting."""
        rnd = self._rng("cap" + salt + str(x0))
        dark = self.theme == "dark"
        depth = depth or max(6, min(12, w * .02 + 5))
        pts, x = [], x0 + radius * .55
        end = x0 + w - radius * .55
        while x < end:
            seg = rnd.uniform(14, 26)
            drip = rnd.random() < .22
            yb = y0 + depth + rnd.uniform(-2, 2)
            pts.append((x, yb, drip, seg))
            x += seg
        top = f"M{x0 + radius * .25:.1f} {y0 + radius * .35:.1f}Q{x0 + radius * .25:.1f} {y0 - 2:.1f} {x0 + radius:.1f} {y0 - 2:.1f}"
        top += f"L{x0 + w - radius:.1f} {y0 - 2:.1f}Q{x0 + w - radius * .25:.1f} {y0 - 2:.1f} {x0 + w - radius * .25:.1f} {y0 + radius * .35:.1f}"
        body = top
        for (x, yb, drip, seg) in reversed(pts):
            xm = x + seg / 2
            if drip:
                dl = rnd.uniform(5, 10) * (depth / 10)
                body += f"Q{x + seg:.1f} {yb:.1f} {xm + 3:.1f} {yb:.1f}L{xm + 3:.1f} {yb + dl - 3:.1f}a3 3 0 0 1 -6 0L{xm - 3:.1f} {yb:.1f}Q{x:.1f} {yb + 1:.1f} {x:.1f} {yb:.1f}"
            else:
                body += f"Q{xm:.1f} {yb + 5:.1f} {x:.1f} {yb:.1f}"
        body += "Z"
        snow = "#F4F9FF" if dark else "#FFFFFF"
        shade = "#9CC8F5"
        icicles = []
        for (x, yb, drip, seg) in pts:
            if not drip and rnd.random() < .16:
                ix_, ln, hw = x + seg * rnd.uniform(.3, .7), rnd.uniform(7, 15) * depth / 10, rnd.uniform(2.2, 3.4)
                icicles.append(f"M{ix_ - hw:.1f} {yb - 2:.1f}Q{ix_ - hw * .3:.1f} {yb + ln * .5:.1f} {ix_:.1f} {yb + ln:.1f}"
                               f"Q{ix_ + hw * .3:.1f} {yb + ln * .5:.1f} {ix_ + hw:.1f} {yb - 2:.1f}Z")
        cid, gid = self.uid("cp"), self.uid("sw")
        self.defs.append(f'<clipPath id="{cid}"><path d="{body}"/></clipPath>'
                         f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                         f'<stop offset=".5" stop-color="#fff" stop-opacity="{.9 if dark else .95}"/>'
                         f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        sweep_w = 70
        self.css.append(f".sw{cid}{{animation:sw{cid} 7s {rnd.uniform(-7, 0):.1f}s ease-in-out infinite}}"
                        f"@keyframes sw{cid}{{0%,55%{{transform:translateX({x0 - sweep_w:.0f}px)}}100%{{transform:translateX({x0 + w + sweep_w:.0f}px)}}}}")
        ig = self.uid("ig")
        self.defs.append(f'<linearGradient id="{ig}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{snow}"/>'
                         f'<stop offset="1" stop-color="#BFE0FF" stop-opacity=".55"/></linearGradient>')
        ice = f'<path d="{"".join(icicles)}" fill="url(#{ig})"/>' if icicles else ""
        sparkle = "".join(f'<circle cx="{rnd.uniform(x0 + radius, x0 + w - radius):.1f}" cy="{y0 + rnd.uniform(1, depth - 2):.1f}" '
                          f'r="{rnd.uniform(.6, 1.2):.1f}" fill="{shade}" opacity=".7"/>' for _ in range(int(w / 60)))
        edge = "" if dark else f' stroke="#CFE3F7" stroke-width="1"'
        return (f'<g><path d="{body}" fill="{shade}" opacity="{.35 if dark else .7}" transform="translate(0 2.4)"/>'
                f'{ice}<path d="{body}" fill="{snow}" opacity="{.92 if dark else 1}"{edge}/>{sparkle}'
                f'<g clip-path="url(#{cid})"><g class="sw{cid}"><rect x="0" y="{y0 - 4}" width="{sweep_w}" height="{depth + 16}" '
                f'fill="url(#{gid})" opacity=".55" transform="skewX(-20)"/></g></g></g>')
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
        top = "".join(self.top_layer)
        if self.capped:
            top += self.snowcap(.5, .5, self.w - 1, self.radius)
        label = escape(self.label, {'"': "&quot;"})
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{label}">'
                f'<title>{label}</title><style>{style}</style>{defs}{"".join(self.parts)}{top}</svg>')


def save(name, theme, svg):
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, f"{name}-{theme}.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)


def both(name, build):
    for theme in PALETTES:
        save(name, theme, build(theme).render())
