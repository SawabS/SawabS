#!/usr/bin/env python3
"""Render the static cards: hero, featured project, projects, more, path, links, stack.

Edit the data below and run `python3 scripts/intro.py`. No token needed.
Icons: Lucide (ISC) for pictograms, Simple Icons (CC0) for brands.
"""
from kit import (HALF, SEASON, SEASONS, SMOOTH, SNAPPY, THIRD, WIDE, Card, both, measure, mix, spring, wrap)
import math
import random

EYEBROW = "Sawab Sarkavri · AI engineer · Erbil"
HEAD = ("I teach machines", "to read Kurdish.")
ABOUT = ("AI research engineer at Newroz Telecom and MSc AI student. I build agentic "
         "systems and enterprise AI, and I help language models work for Kurdish.")
FACTS = [("MSc AI, GPA 4.00", "green", "graduation-cap"),
         ("9 live sites on GitHub Pages", "outline", "globe")]

# The live tokenizer from the portfolio: BPE trained on a small Bahdini corpus,
# played merge by merge, like tokenizer.js in SawabS/portfolio.
TRY_URL = "https://sawabs.github.io/portfolio/"
CORPUS = ["ئەز ب کوردی دئاخڤم", "تو ب کوردی دئاخڤی", "ئەم ب کوردی دخوینین",
          "ئەز کوردی دخوینم", "ئەو ب کوردی دنڤیسیت", "زمانێ مە کوردی یە"]
SHOW, TARGET, GLOSS = "ئەز ب کوردی دئاخڤم", "کوردی", "“I speak Kurdish”, in Bahdini"
MAX_MERGES = 15          # every merge up to the point the sentence is four whole words

# Every public project, one size of card, two film strips moving in opposite
# directions. `live` marks a running site; `logo` uses the project's own favicon.
G, P = "https://github.com/SawabS/", "https://sawabs.github.io/"
FILM = [
    [   # top strip, scrolls left
        dict(tag="Building now", accent="green", icon="waypoints", live=True, title="AI Engineering Atlas",
             desc="264 AI engineering concepts in nine chapters, from Python and LLMs to agents, evals and deployment.",
             chips=["TypeScript", "React 19"], href=P + "ai-engineering-atlas/"),
        dict(tag="Course", accent="azure", icon="layers", logo="p-blueprint", live=True, title="AI Engineering Blueprint",
             desc="Grows one API call into a production AI system: 19 lessons and 35 interactives.",
             chips=["HTML", "Playwright"], href=P + "ai-engineering-blueprint/"),
        dict(tag="Language AI", accent="green", icon="scan-text", live=False, title="Kurdish Data Explorer",
             desc="Topic models over 100,000 Sorani documents, embedding comparison and grounded Q&A.",
             chips=["FastAPI", "BERTopic"], href=G + "NLP_KurdishDataExplorer"),
        dict(tag="Systems", accent="orange", icon="plug", live=False, title="MCP Index",
             desc="A source-first knowledge base for the Model Context Protocol, with a chat that cites commits.",
             chips=["Next.js", "RAG"], href=G + "mcp-index"),
        dict(tag="Kurdish literature", accent="amber", icon="feather", live=True, title="Vejin",
             desc="Feqiyê Teyran's Bêyta Dilî in Kurdish Arabic script, Kurmanji Latin, Arabic and English.",
             chips=["Four scripts", "Poetry"], href=P + "vejin/"),
        dict(tag="Agent skill", accent="amber", icon="sparkles", live=False, title="Halo",
             desc="A design skill for AI agents that builds calm, bilingual interfaces with quiet motion.",
             chips=["Design", "MIT"], href=G + "halo-design-skill"),
        dict(tag="Linux", accent="orange", icon="pen-tool", live=False, title="Gotop tablet driver",
             desc="Full-area, pressure-sensitive Linux support for VINSA, 10moons and other Gotop tablets.",
             chips=["C", "libusb"], href=G + "gotop-t501-tablet-linux"),
    ],
    [   # bottom strip, scrolls right
        dict(tag="Research tools", accent="green", icon="book-open-check", logo="p-aro", live=True, title="ARO Publication Guide",
             desc="A source-linked companion for publishing in Koya University's journal, from manuscript to DOI.",
             chips=["Knowledge graph"], href=P + "ARO-Publishing-Guide/"),
        dict(tag="Data UI", accent="azure", icon="calendar-clock", live=True, title="HITEX 26 Explorer",
             desc="An independent planner for a conference in Erbil, with a live Now marker and speaker search.",
             chips=["Next.js 16", "Recharts"], href=P + "HITEX-26-Conference-Explorer/"),
        dict(tag="Data mining", accent="orange", icon="car", live=False, title="US Accidents explorer",
             desc="Mining and visualising 7.7 million US traffic accident records.",
             chips=["React", "NestJS", "Python"], href=G + "Data-Mining-Project"),
        dict(tag="Assessment", accent="azure", icon="graduation-cap", live=False, title="ML and DL assessment",
             desc="A 60-question exam drawn from 304 authored machine learning questions.",
             chips=["JavaScript", "304 questions"], href=G + "ML_exam"),
        dict(tag="Local-first", accent="green", icon="users", logo="p-kinship", live=True, title="Kinship Studio",
             desc="A family tree whiteboard that keeps every record in your browser.",
             chips=["JavaScript", "Offline"], href=P + "family-tree-studio/"),
        dict(tag="Tools", accent="green", icon="calculator", logo="p-cost", live=True, title="Model cost calculator",
             desc="Works out what an LLM workload costs before you run it.",
             chips=["JavaScript", "LLM pricing"], href=P + "model-usage-calculator/"),
        dict(tag="Fan project", accent="orange", icon="search", logo="p-conan", live=True, title="Conan Casebook",
             desc="255 Detective Conan episodes in nine arcs, each with its rating.",
             chips=["Static site", "Watchlist"], href=P + "DetectiveConanMainPlot/"),
    ],
]

PATH = [
    dict(icon="zap", title="Electrical engineering", sub="BSc, Salahaddin University", when="2021 to 2025"),
    dict(icon="radio-tower", title="LTE support engineer", sub="Newroz Telecom, network operations", when="2025 to 2026"),
    dict(icon="graduation-cap", title="MSc in AI", sub="American University of Kurdistan, GPA 4.00", when="2025 to 2027"),
    dict(icon="cpu", title="AI research engineer", sub="Newroz Telecom, founding member of the AI team", when="2026 to now"),
    dict(icon="languages", title="Tokenizing Kurdish", sub="MSc research: making language models cheaper and better at Kurdish",
         when="Now", current=True),
]
CERTS = [("c-coursera", "IBM: Develop Generative AI Applications"), ("c-edx", "edX: Linux Commands and Shell Scripting")]

LINKS = [
    dict(slug="portfolio", title="Portfolio", sub="sawabs.github.io/portfolio"),
    dict(slug="linkedin", title="LinkedIn", sub="in/sawabsarkavri22"),
    dict(slug="email", title="Email", sub="sawabsarkavri@proton.me"),
    dict(slug="huggingface", title="Hugging Face", sub="huggingface.co/SawabS"),
]

# Grouped like the repos use them; logos come from scripts/logos.json
STACK = [
    ("Languages", [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
                   ("cpp", "C++"), ("bash", "Bash")]),
    ("Frontend", [("react", "React"), ("nextjs", "Next.js"), ("vite", "Vite"), ("tailwind", "Tailwind"), ("d3", "D3")]),
    ("Backend", [("fastapi", "FastAPI"), ("nodejs", "Node.js"), ("nestjs", "NestJS")]),
    ("AI and ML", [("pytorch", "PyTorch"), ("huggingface", "Hugging Face"), ("openai", "OpenAI"), ("nvidia", "NVIDIA")]),
    ("AI agents", [("claude", "Claude Code"), ("mcp", "MCP"), ("langchain", "LangChain"), ("langgraph", "LangGraph"), ("langfuse", "Langfuse")]),
    ("Data", [("neo4j", "Neo4j"), ("postgres", "PostgreSQL"), ("sqlite", "SQLite")]),
    ("DevOps and cloud", [("docker", "Docker"), ("githubactions", "GH Actions"), ("linux", "Linux"),
                          ("vercel", "Vercel"), ("fly", "Fly.io"), ("supabase", "Supabase")]),
    ("Testing", [("playwright", "Playwright"), ("pytest", "pytest"), ("vitest", "Vitest")]),
    ("Docs and design", [("obsidian", "Obsidian"), ("figma", "Figma"), ("latex", "LaTeX")]),
    ("Python tooling", [("conda", "conda"), ("jupyter", "Jupyter"), ("pandas", "pandas")]),
]
INK_ICONS = {"nextdotjs", "vercel", "linux", "modelcontextprotocol", "githubactions", "flydotio", "fastapi"}


# ---------------------------------------------------------------- BPE
def _apply(syms, a, b):
    out, i = [], 0
    while i < len(syms):
        if i < len(syms) - 1 and syms[i] == a and syms[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(syms[i])
            i += 1
    return out


def bpe_steps():
    """[(merges, segmentation)] for each merge count that changes the sentence."""
    freq = {}
    for line in CORPUS:
        for w in line.split():
            freq[w] = freq.get(w, 0) + 1
    words = [[list(w), f] for w, f in freq.items()]
    merges = []
    while len(merges) < MAX_MERGES:
        counts = {}
        for syms, f in words:
            for i in range(len(syms) - 1):
                counts[(syms[i], syms[i + 1])] = counts.get((syms[i], syms[i + 1]), 0) + f
        if not counts:
            break
        best = max(counts.items(), key=lambda kv: kv[1])[0]   # first seen wins ties, as in tokenizer.js
        merges.append(best)
        for w in words:
            w[0] = _apply(w[0], *best)
    steps, prev = [], None
    for k in range(len(merges) + 1):
        seg = []
        for w in SHOW.split():
            syms = list(w)
            for m in merges[:k]:
                syms = _apply(syms, *m)
            seg.append(syms)
        flat = [t for w in seg for t in w]
        if flat != prev:
            steps.append((k, seg))
        prev = flat
    return steps


HUES = ["blue", "purple", "teal", "orange", "pink", "papaya", "green"]       # tokenizer.js order
HUE_HEX = {"blue": "#1D74FF", "purple": "#9D7BFF", "teal": "#2CB0A1", "orange": "#F75D21",
           "pink": "#FF5C8A", "papaya": "#FF9F45", "green": "#11E7AA"}


def hue_of(sym):
    """tokenizer.js hueOf(): a stable colour per token string (UTF-16 code units, like JS)."""
    h = 0
    units = sym.encode("utf-16-le")
    for i in range(0, len(units), 2):
        h = (h * 31 + int.from_bytes(units[i:i + 2], "little")) & 0xFFFFFFFF
    return HUES[h % len(HUES)]


def fit_row(words, width):
    """Largest tile size whose row fits inside width: (font size, tile widths, gap, word gap)."""
    for size in (17, 16, 15, 14, 13):
        pad = 9 if size >= 16 else 7
        ws = [max(size * 1.75, measure(t, size, 600, "arabic") + pad * 2) for w in words for t in w]
        gap, wgap = (5, 12) if size >= 16 else (4, 9)
        total = sum(ws) + gap * (len(ws) - 1) + (wgap - gap) * (len(words) - 1)
        if total <= width:
            return size, ws, gap, wgap, total
    raise SystemExit("tokenizer row does not fit")


# ---------------------------------------------------------------- hero
STEP_S, FIRST_HOLD, LAST_HOLD = 0.9, 1.4, 3.2     # seconds per merge step, and the pauses at each end
LOOP = 14.0


def pct(s):
    return f"{s / LOOP * 100:.3f}%"


HERO_H = 468


def scene(c, top):
    """The hero's one seasonal moment: a quiet skyline of the Erbil Citadel on its
    mound against a single ridge, with a light fall of the season's particles."""
    p, dark = c.p, c.theme == "dark"
    W, H = c.w, c.h
    rnd = random.Random(1966)
    tint = SEASONS[SEASON]["tint"]
    hill = mix(p["card"], "#FFFFFF" if dark else "#9FB3CC", .06 if dark else .2)
    cit = mix(p["card"], "#FFFFFF" if dark else "#6F86A6", .16 if dark else .42)
    out = []
    # a faint wash of the season's colour behind the skyline
    g = c.uid("sk")
    c.defs.append(f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tint}" stop-opacity="0"/>'
                  f'<stop offset="1" stop-color="{tint}" stop-opacity="{.10 if dark else .14}"/></linearGradient>')
    out.append(f'<rect x="0" y="{top - 40}" width="{W}" height="{H - top + 40}" fill="url(#{g})"/>')
    # one soft ridge
    r = random.Random(7)
    d = f"M0 {H}L0 {top + 34}"
    for x in range(0, W + 120, 120):
        d += f"Q{x + 60} {top + r.uniform(6, 26):.0f} {x + 120} {top + r.uniform(28, 40):.0f}"
    out.append(f'<path d="{d}L{W} {H}Z" fill="{hill}"/>')
    # The south face, as seen from the bazaar at its foot: a wide, flat-topped
    # mound; a continuous wall of house fronts with rounded buttresses; the arched
    # gate between two round towers; the straight ramp; and the tall flag. One tone, no labels.
    cx, gy = 300, H - 4
    mh, wh = 30, 15                          # mound height, wall height
    half_top, half_base = 176, 222           # half widths of the plateau and the base
    ty = gy - mh                             # top of the mound
    wy = ty - wh                             # top of the wall of houses
    shape = [f"M{cx - half_base} {gy}C{cx - half_base + 34} {gy - 3} {cx - half_top - 12} {ty + 2} {cx - half_top} {ty}"
             f"H{cx + half_top}C{cx + half_top + 12} {ty + 2} {cx + half_base - 34} {gy - 3} {cx + half_base} {gy}Z"]
    # wall of house fronts, almost level, stepping a little from house to house
    x, xs = cx - half_top + 2, []
    while x < cx + half_top - 2:
        w_ = rnd.uniform(26, 40)
        xs.append((x, min(w_, cx + half_top - 2 - x), wy + rnd.choice((0, 0, 1, -1, 2))))
        x += w_
    for (x0, w_, top_) in xs:
        shape.append(f"M{x0:.1f} {ty + .5}V{top_:.1f}h{w_ + .4:.1f}V{ty + .5}z")    # runs behind the gate, so no gaps
    # the gate: a tall arched block between two round towers
    gw, tw_ = 28, 12
    gate_top, tower_top = wy - 15, wy - 6        # the gate stands well above the house fronts
    shape.append(f"M{cx - gw / 2} {ty + .5}V{gate_top}h{gw}V{ty + .5}z")
    for side in (-1, 1):
        tx0 = cx + side * (gw / 2 + tw_ / 2 - 1) - tw_ / 2
        shape.append(f"M{tx0:.1f} {ty + .5}V{tower_top + tw_ / 2:.1f}a{tw_ / 2} {tw_ / 2} 0 0 1 {tw_} 0V{ty + .5}z")
    out.append(f'<path d="{"".join(shape)}" fill="{cit}"/>')
    # the ramp up the south slope to the gate, a shade lighter than the mound
    out.append(f'<path d="M{cx - 9} {ty + .5}L{cx - 30} {gy}H{cx + 30}L{cx + 9} {ty + .5}z" fill="{mix(cit, "#FFFFFF", .1 if dark else .25)}"/>')
    # buttresses: three soft ribs on each house front
    rib = mix(cit, p["card"], .45)
    ribs = []
    for (x0, w_, top_) in xs:
        if abs(x0 + w_ / 2 - cx) < 30:
            continue
        for k in (1, 2, 3):
            bx = x0 + w_ * k / 4
            ribs.append(f"M{bx:.1f} {ty}V{top_ + 6:.1f}")
    out.append(f'<path d="{"".join(ribs)}" stroke="{rib}" stroke-width="1.3" stroke-linecap="round" opacity=".8"/>')
    # gate arch, ramp edge and the small windows high in the house fronts
    out.append(f'<path d="M{cx - 7} {ty + .5}v-14a7 7 0 0 1 14 0v14z" fill="{p["card"]}" opacity=".75"/>')
    out.append(f'<path d="M{cx - 9} {ty}L{cx - 30} {gy}M{cx + 9} {ty}L{cx + 30} {gy}" stroke="{rib}" stroke-width="1"/>')
    wins = []
    for (x0, w_, top_) in xs:
        if abs(x0 + w_ / 2 - cx) < 30:
            continue
        for k in range(1, 4):
            if rnd.random() < (.5 if dark else .7):
                wins.append(f'<rect x="{x0 + w_ * (k - .5) / 3.2 + 2:.1f}" y="{top_ + 3.5:.1f}" width="2.2" height="3.2" rx=".5"/>')
    out.append(f'<g fill="{"#FFD98A" if dark else rib}" opacity="{.6 if dark else .9}">{"".join(wins)}</g>')
    # the tall flag beside the gate: red, white and green with a golden sun
    fx, ftop = cx + 46, wy - 34
    out.append(f'<path d="M{fx} {ty}V{ftop}" stroke="{cit}" stroke-width="1.6"/>')
    out.append(f'<g class="flag"><rect x="{fx}" y="{ftop}" width="18" height="4" fill="#ED2024"/>'
               f'<rect x="{fx}" y="{ftop + 4}" width="18" height="4" fill="#FFFFFF"/>'
               f'<rect x="{fx}" y="{ftop + 8}" width="18" height="4" fill="#278E43"/>'
               f'<circle cx="{fx + 9}" cy="{ftop + 6}" r="1.7" fill="#FEBD11"/></g>')
    c.css.append(".flag{transform-box:fill-box;transform-origin:0 50%;animation:fw 4s ease-in-out infinite alternate}"
                 "@keyframes fw{from{transform:skewY(-3deg)}to{transform:skewY(3deg)}}")
    c.add(f'<g clip-path="url(#{c.clip_id})">{"".join(out)}</g>')




def hero(theme):
    steps = bpe_steps()
    counts = [sum(len(w) for w in s) for _, s in steps]
    c = Card(WIDE, HERO_H, theme,
             f"{EYEBROW}. {HEAD[0]} {HEAD[1]} {ABOUT} Byte-pair encoding merges the Bahdini sentence "
             f"for “I speak Kurdish” from {counts[0]} tokens to {counts[-1]}, above the Erbil Citadel in {SEASON}.")
    p = c.p
    c.frame()
    scene(c, 404)
    c.add(c._particles(18))
    x = 40
    c.add('<g class="rise">')
    c.eyebrow(x, 60, EYEBROW)
    c.text(x, 124, HEAD[0], size=50, weight=600)
    c.text(x, 180, HEAD[1], size=50, weight=600, fill="ink3")
    for k, line in enumerate(wrap(ABOUT, 372, 15.5)):
        c.text(x, 224 + k * 24, line, size=15.5, fill="ink2")
    c.add("</g>")
    c.rule(x, 314, 372, cls="rule")
    fx = x
    for label, kind, icon in FACTS:
        fx += c.chip(fx, 338, label, kind=kind, glyph=icon) + 8

    # tokenizer panel
    px, py, pw, ph = 452, 32, 356, 340
    c.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="20" fill="{p["card2"]}" stroke="{p["rim"]}"/>')
    ix, iw = px + 22, pw - 44
    c.glyph("languages", ix, py + 24, 15, "greenT")
    c.eyebrow(ix + 22, py + 36, "Byte-pair encoding", fill="greenT")
    c.text(px + pw - 22, py + 36, "Bahdini", size=12, fill="ink3", anchor="end")
    wy, wh = py + 54, 156
    c.add(f'<rect x="{ix}" y="{wy}" width="{iw}" height="{wh}" rx="14" fill="{p["well"] if theme == "light" else "#14151B"}"/>')

    steps = bpe_steps()
    n = len(steps)
    global LOOP
    LOOP = FIRST_HOLD + (n - 1) * STEP_S + LAST_HOLD
    T = [0.0] + [FIRST_HOLD + (j - 1) * STEP_S for j in range(1, n)]
    snappy, tn = spring(duration=.42, bounce=.18)        # merges snap together
    smooth, ts = spring(**SMOOTH)
    assert tn < STEP_S - .1

    # one font size per row for every step, so tiles never resize as they merge
    inner = iw - 24
    first = steps[0][1]
    row_words = [range(0, 3), range(3, len(first))]
    sizes = [fit_row([first[i] for i in rw], inner)[0] for rw in row_words]

    def layout(seg):
        """Tiles for one step: (row, word, start, end, text, x, width, font size)."""
        tiles = []
        for r, rw in enumerate(row_words):
            words = [seg[i] for i in rw]
            size = sizes[r]
            pad = 9 if size >= 16 else 7
            gap, wgap = (5, 12) if size >= 16 else (4, 9)
            ws = [[max(size * 1.75, measure(t, size, 600, "arabic") + pad * 2) for t in w] for w in words]
            total = sum(sum(w) for w in ws) + gap * (sum(len(w) for w in ws) - 1) + (wgap - gap) * (len(words) - 1)
            xr = ix + iw / 2 + total / 2                     # Kurdish reads right to left
            for wi, (w, wl) in zip(rw, zip(words, ws)):
                at = 0
                for tok, tw in zip(w, wl):
                    tiles.append((r, wi, at, at + len(tok), tok, xr - tw, tw, size))
                    xr -= tw + gap
                    at += len(tok)
                xr -= wgap - gap
        return tiles

    lays = [layout(seg) for _, seg in steps]
    for lay in lays:
        assert min(t[5] for t in lay) >= ix + 12 - .5 and max(t[5] + t[6] for t in lay) <= ix + iw - 12 + .5
    tile_h = 42
    css = []
    uid = 0
    for j, lay in enumerate(lays):
        start = T[j]
        end = T[j + 1] if j + 1 < n else LOOP - .45
        prev = lays[j - 1] if j else None
        for (r, wi, s0, e0, tok, tx, tw, size) in lay:
            ty = wy + 30 + r * 58
            merged = len(tok) > 1
            hit = tok == TARGET
            if merged:
                hx = HUE_HEX["orange" if hit else hue_of(tok)]
                fill = mix(hx, p["card"], .86 if theme == "dark" else .88)
                stroke, ink = hx, (hx if theme == "dark" else mix(hx, "#000000", .3))
            else:
                fill, stroke, ink = p["card"], p["rim"], p["ink"]
            uid += 1
            cls = f"k{uid}"
            vis = "" if j == n - 1 else ' opacity="0"'
            c.add(f'<g class="{cls}"{vis}><rect x="{tx:.1f}" y="{ty + 3}" width="{tw:.1f}" height="{tile_h}" rx="11" fill="{stroke}" opacity=".55"/>'
                  f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="{tile_h}" rx="11" fill="{fill}" stroke="{stroke}"/>')
            c.text(tx + tw / 2, ty + 28, tok, size=size, weight=600, family="arabic", fill=ink, anchor="middle")
            c.add("</g>")
            # where this tile was a moment ago: the union of the tiles it grew from
            if prev is None:
                enter = "opacity:0;transform:translateY(10px)"
                ease, settle = smooth, ts
            else:
                src = [q for q in prev if q[1] == wi and q[2] < e0 and q[3] > s0]
                left = min(q[5] for q in src)
                right = max(q[5] + q[6] for q in src)
                dx, sx = left - tx, (right - left) / tw
                enter = f"opacity:1;transform:translateX({dx:.1f}px) scaleX({sx:.3f})"
                ease, settle = snappy, tn
            frames = []
            if start > 0:
                frames.append(f"0%,{pct(start - .001)}{{opacity:0;transform:none}}")
            frames.append(f"{pct(start)}{{{enter};animation-timing-function:{ease}}}")
            if j == n - 1:
                frames.append(f"{pct(min(start + settle, end))},{pct(end)}{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}")
            else:
                frames.append(f"{pct(min(start + settle, end - .002))},{pct(end - .001)}{{opacity:1;transform:none}}{pct(end)},100%{{opacity:0;transform:none}}")
            css.append(f".{cls}{{transform-box:fill-box;transform-origin:0 50%;animation:{cls} {LOOP:.2f}s infinite}}"
                       f"@keyframes {cls}{{{''.join(frames)}}}")

    # merges slider, counts and gloss
    sy = wy + wh + 30
    c.add(f'<rect x="{ix}" y="{sy - 2}" width="{iw}" height="4" rx="2" fill="{p["rim"]}"/>'
          f'<rect class="fill" x="{ix}" y="{sy - 2}" width="{iw}" height="4" rx="2" fill="{p["azure"]}"/>'
          f'<g class="knob"><circle cx="{ix + iw}" cy="{sy}" r="10" fill="{p["card"] if theme == "light" else "#F5F6F8"}" '
          f'stroke="{p["azure"]}" stroke-width="3"/></g>')
    total_k = steps[-1][0]
    for j, (k, seg) in enumerate(steps):
        ntok = sum(len(w) for w in seg)
        vis = "" if j == n - 1 else ' opacity="0"'
        c.add(f'<g class="c{j}"{vis}>')
        c.text(ix, sy + 44, f"{ntok} tokens", size=14, weight=500, family="mono")
        c.text(ix + iw, sy - 16, f"{k} merge{"" if k == 1 else "s"}", size=11.5, family="mono", fill="ink3", anchor="end")
        c.add("</g>")
        start = T[j]
        end = T[j + 1] if j + 1 < n else LOOP
        if j == 0:
            cf = f"0%,{pct(end - .001)}{{opacity:1}}{pct(end)},100%{{opacity:0}}"
        else:
            cf = f"0%,{pct(start - .001)}{{opacity:0}}{pct(start)},{pct(end - .001)}{{opacity:1}}" + \
                 (f"{pct(end)},100%{{opacity:0}}" if j < n - 1 else "100%{opacity:1}")
        css.append(f".c{j}{{animation:c{j} {LOOP:.2f}s infinite}}@keyframes c{j}{{{cf}}}")
    c.text(px + pw - 22, sy + 44, GLOSS, size=12, fill="ink3", anchor="end")

    kn, fl = [], []
    for j, (k, _) in enumerate(steps):
        frac = k / total_k
        at = pct(T[j] + (tn if j else 0))
        nxt = pct(T[j + 1]) if j + 1 < n else pct(LOOP - .45)
        kn.append(f"{at},{nxt}{{transform:translateX({-(1 - frac) * iw:.1f}px);animation-timing-function:{snappy}}}")
        fl.append(f"{at},{nxt}{{transform:scaleX({max(frac, .001):.3f});animation-timing-function:{snappy}}}")
    css.append(f".knob{{animation:kn {LOOP:.2f}s infinite}}@keyframes kn{{{''.join(kn)}"
               f"100%{{transform:translateX({-iw:.1f}px)}}}}"
               f".fill{{transform-box:fill-box;transform-origin:0 50%;animation:fl {LOOP:.2f}s infinite}}"
               f"@keyframes fl{{{''.join(fl)}100%{{transform:scaleX(.001)}}}}")
    css += [f".rise{{animation:rise {ts * 1.6:.2f}s backwards;animation-timing-function:{spring(duration=.8)[0]}}}"
            "@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
            f".rule{{transform-box:fill-box;transform-origin:0 50%;animation:rl {spring(duration=1)[1]:.2f}s .15s backwards;"
            f"animation-timing-function:{spring(duration=1)[0]}}}"
            "@keyframes rl{from{transform:scaleX(0)}to{transform:scaleX(1)}}"]
    c.css += css
    return c


# ---------------------------------------------------------------- shared bits
def step_tile(c, x, y, w, icon, title, sub, accent="azure", current=False, right=None):
    """The engine wizard's step tile, led by a pictogram instead of a number."""
    p = c.p
    rim = p["azure"] if current else p["rim"]
    c.add(f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="16" fill="{p["card"]}" stroke="{rim}"/>')
    if current:
        c.add(f'<g class="sp breathe"><rect x="{x + 12}" y="{y + 12}" width="34" height="34" rx="10" fill="{p["azure"]}" opacity=".35"/></g>')
        c.add(f'<rect x="{x + 12}" y="{y + 12}" width="34" height="34" rx="10" fill="{p["azure"]}"/>')
        c.glyph(icon, x + 20, y + 20, 18, "#FFFFFF")
    else:
        c.tile(x + 12, y + 12, 34, accent, icon)
    c.text(x + 58, y + 25, title, size=14.5, weight=600)
    c.text(x + 58, y + 44, sub, size=12.5, fill="ink3")
    if right:
        right(x + w - 18, y + (33.5 if current else 25))


def source_mark(c, x, y, live):
    """Top-right hint of where the card leads: a live site or the source."""
    label = "Live site" if live else "Source"
    w = measure(label, 12, 500) + 20
    if live:
        c.glyph("globe", x - w - 2, y - 11, 14, "greenT")
        c.text(x, y, label, size=12, weight=500, fill="greenT", anchor="end")
    else:
        c.icon("github", x - w - 2, y - 11, 14, "ink3")
        c.text(x, y, label, size=12, weight=500, fill="ink3", anchor="end")


# ---------------------------------------------------------------- film strips
CW, CH, GAP = 292, 208, 16
SPEED = 34     # px per second; a slow, steady crawl like film through a gate


def film_card(c, item):
    """One project card, drawn at the origin (the caller translates it)."""
    p = c.p
    c.add(f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="20" fill="{p["card"]}" stroke="{p["rim"]}"/>')
    if item.get("logo"):
        c.logo(item["logo"], 18, 18, 38)
    else:
        c.tile(18, 18, 38, item["accent"], item["icon"])
    c.eyebrow(66, 41, item["tag"])
    source_mark(c, CW - 18, 41, item["live"])
    assert measure(item["title"], 17.5, 600, track=-.02) < CW - 36, item["title"]
    c.text(18, 88, item["title"], size=17.5, weight=600)
    lines = wrap(item["desc"], CW - 36, 13.5)
    assert len(lines) <= 3, (item["title"], lines)
    for i, line in enumerate(lines):
        c.text(18, 112 + i * 19.5, line, size=13.5, fill="ink2")
    x = 18
    for ch in item["chips"]:
        w = measure(ch, 11.5, 500) + 22
        assert x + w <= CW - 18, item["title"]
        c.chip(x, 168, ch, size=11.5, h=24)
        x += w + 6



def strip(theme):
    rows = FILM
    pitch = CW + GAP
    span = pitch * max(len(r) for r in rows)
    band_h = CH + 44
    top = 60
    H = top + 2 * band_h + 18 + 22
    names = "; ".join(f"{i['title']}: {i['desc']}" for r in rows for i in r)
    c = Card(WIDE, H, theme, f"{sum(len(r) for r in rows)} public projects in two moving film strips. {names}")
    p = c.p
    c.frame()
    c.glyph("layers", 32, 31, 15, "ink3")
    c.eyebrow(54, 42, "Projects and repos")
    c.text(WIDE - 32, 42, f"{sum(len(r) for r in rows)} public projects", size=12.5, fill="ink3", anchor="end")
    # fade the film out at both edges of the window
    fade, mask = c.uid("fd"), c.uid("mk")
    c.defs.append(f'<linearGradient id="{fade}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  f'<stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/>'
                  f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  f'<mask id="{mask}" maskUnits="userSpaceOnUse" x="0" y="0" width="{WIDE}" height="{H}">'
                  f'<rect x="1" y="0" width="{WIDE - 2}" height="{H}" fill="url(#{fade})"/></mask>')
    base = "#0F1015" if theme == "dark" else "#ECE8E0"
    hole = "#2B2D38" if theme == "dark" else p["card"]
    for r, row in enumerate(rows):
        y0 = top + r * (band_h + 18)
        rid = c.uid("row")
        # one copy of the row lives in defs; two <use> copies make the loop seamless
        saved, c.parts = c.parts, []
        c.add(f'<rect x="0" y="0" width="{span}" height="{band_h}" fill="{base}"/>')
        for hx in range(10, span, 24):
            c.add(f'<rect x="{hx}" y="7" width="11" height="8" rx="2" fill="{hole}"/>'
                  f'<rect x="{hx}" y="{band_h - 15}" width="11" height="8" rx="2" fill="{hole}"/>')
        for i, item in enumerate(row):
            c.add(f'<g transform="translate({GAP / 2 + i * pitch:.1f} 22)">')
            film_card(c, item)
            c.add("</g>")
        body = "".join(c.parts)
        c.parts = saved
        c.defs.append(f'<g id="{rid}">{body}</g>')
        c.add(f'<g mask="url(#{mask})"><g transform="translate(0 {y0})"><g class="reel{r}">'
              f'<use href="#{rid}"/><use href="#{rid}" x="{span}"/></g></g></g>')
    dur = span / SPEED
    c.css.append(f".reel0{{animation:rl0 {dur:.0f}s linear infinite}}"
                 f"@keyframes rl0{{from{{transform:translateX(0)}}to{{transform:translateX(-{span}px)}}}}"
                 f".reel1{{animation:rl1 {dur:.0f}s linear infinite}}"
                 f"@keyframes rl1{{from{{transform:translateX(-{span}px)}}to{{transform:translateX(0)}}}}")
    return c


# ---------------------------------------------------------------- path
def path(theme):
    c = Card(WIDE, 404, theme, "The path so far: " + "; ".join(
        f"{s['title']}, {s['sub']}, {s['when']}" for s in PATH) + ". Also verified: " +
        "; ".join(t for _, t in CERTS))
    c.frame()
    c.eyebrow(36, 50, "The path so far")
    c.two_tone(36, 92, "Cell towers. ", "Then language models.", size=30)
    gw = (WIDE - 72 - 12) / 2
    p = c.p
    accents = ["amber", "orange", "green", "azure"]

    def done(rx, ry):
        c.add(f'<path d="M{rx - 12} {ry - 4} l4 4 l8 -9" fill="none" stroke="{p["green"]}" stroke-width="2" '
              f'stroke-linecap="round" stroke-linejoin="round"/>')

    for i, s in enumerate(PATH):
        if s.get("current"):
            def now(rx, ry):
                c.chip(rx - 50, ry - 19, "Now", kind="azure", size=12)
            step_tile(c, 36, 126 + 2 * 70, WIDE - 72, s["icon"], s["title"], s["sub"], current=True, right=now)
        else:
            x = 36 + (i % 2) * (gw + 12)
            y = 126 + (i // 2) * 70
            step_tile(c, x, y, gw, s["icon"], s["title"], s["sub"], accent=accents[i], right=done)
            c.text(x + gw - 40, y + 25, s["when"], size=11.5, family="mono", fill="ink3", anchor="end")
    # certificates
    c.add(f'<line x1="36" y1="352" x2="{WIDE - 36}" y2="352" stroke="{p["rim"]}"/>')
    c.glyph("badge-check", 36, 364, 15, "ink3")
    c.eyebrow(58, 376, "Also verified")
    x = 200
    for logo, label in CERTS:
        w = measure(label, 12.5, 500) + 46
        c.add(f'<rect x="{x}" y="358" width="{w:.1f}" height="30" rx="15" fill="{p["card"]}" stroke="{p["rim"]}"/>')
        c.logo(logo, x + 6, 361, 24)
        c.text(x + 36, 377.5, label, size=12.5, weight=500, fill="ink2")
        x += w + 8
    br, _ = spring(duration=1.4)
    c.css.append(f".breathe{{animation:bt 2.8s infinite;animation-timing-function:{br}}}"
                 "@keyframes bt{0%{transform:scale(1);opacity:.6}60%,100%{transform:scale(1.5);opacity:0}}")
    return c


# ---------------------------------------------------------------- links
def link(item):
    def build(theme):
        c = Card(HALF, 84, theme, f"{item['title']}: {item['sub']}")
        c.frame(radius=20)
        p = c.p
        x, y = 18, 20
        c.logo({"portfolio": "s-portfolio", "linkedin": "s-linkedin", "email": "s-proton",
                "huggingface": "s-huggingface"}[item["slug"]], x, y, 44)
        c.text(76, 40, item["title"], size=16, weight=600)
        c.text(76, 60, item["sub"], size=12.5, fill="ink3")
        c.glyph("arrow-up-right", HALF - 40, 33, 18, "ink3")
        return c
    return build


# ---------------------------------------------------------------- stack
def stack(theme):
    tile, pitch, row_h = 52, 74, 122
    cols = [32, WIDE // 2 + 8]
    pairs = [STACK[i:i + 2] for i in range(0, len(STACK), 2)]
    h = 96 + len(pairs) * row_h + 4
    c = Card(WIDE, h, theme, "Tech stack: " + "; ".join(f"{g}: {', '.join(n for _, n in items)}" for g, items in STACK))
    c.frame()
    c.glyph("code-xml", 32, 35, 15, "ink3")
    c.eyebrow(54, 46, "Tech stack")
    c.text(WIDE - 32, 46, "From the repos I ship", size=12.5, fill="ink3", anchor="end")
    for r, pair in enumerate(pairs):
        y = 88 + r * row_h
        for col, (group, items) in enumerate(pair):
            x0 = cols[col]
            c.eyebrow(x0, y, group)
            step = min(pitch, (WIDE // 2 - 34) / len(items))      # six in a group still fit
            for i, (key, name) in enumerate(items):
                assert measure(name, 11.5, 500) <= step + 4, name
                tx = x0 + i * step + (step - tile) / 2 - 8
                c.add(f'<g class="sp rv" style="--i:{r * 5 + i}">')
                c.logo(key, tx, y + 14, tile)
                c.add("</g>")
                c.text(tx + tile / 2, y + 14 + tile + 18, name, size=11.5, weight=500, fill="ink2", anchor="middle")
    ease, t = spring(duration=.6, bounce=.2)
    c.css.append(f".rv{{animation:rv {t:.2f}s backwards;animation-timing-function:{ease};"
                 "animation-delay:calc(var(--i,0) * 22ms + 60ms)}"
                 "@keyframes rv{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}")
    return c


def main():
    both("hero", hero)
    both("projects", strip)
    both("path", path)
    for item in LINKS:
        both(f"link-{item['slug']}", link(item))
    both("stack", stack)


if __name__ == "__main__":
    main()
