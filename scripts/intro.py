#!/usr/bin/env python3
"""Render the static cards: hero, featured project, projects, more, path, links, stack.

Edit the data below and run `python3 scripts/intro.py`. No token needed.
Icons: Lucide (ISC) for pictograms, Simple Icons (CC0) for brands.
"""
from kit import (HALF, SMOOTH, SNAPPY, THIRD, WIDE, Card, both, measure, spring, wrap)

EYEBROW = "Sawab Sarkavri · AI engineer · Erbil"
HEAD = ("I teach machines", "to read Kurdish.")
ABOUT = ("AI research engineer at Newroz Telecom and MSc AI student. I build agentic "
         "systems and enterprise AI, and I help language models work for Kurdish.")
FACTS = [("MSc AI, GPA 4.00", "green", "graduation-cap"),
         ("9 live sites on GitHub Pages", "outline", "globe")]

# The live tokenizer from the portfolio: BPE trained on a small Bahdini corpus,
# shown after 0, 4, 7 and 15 merges (see tokenizer.js in SawabS/portfolio).
CORPUS = ["ئەز ب کوردی دئاخڤم", "تو ب کوردی دئاخڤی", "ئەم ب کوردی دخوینین",
          "ئەز کوردی دخوینم", "ئەو ب کوردی دنڤیسیت", "زمانێ مە کوردی یە"]
SHOW, TARGET, GLOSS = "ئەز ب کوردی دئاخڤم", "کوردی", "“I speak Kurdish”, in Bahdini"
STEPS = [0, 4, 7, 15]

FEATURED = dict(
    title=("AI Engineering Atlas. ", "264 concepts."),
    desc=("An interactive knowledge base of AI engineering in nine chapters, from "
          "Python and LLMs to agents, evals and deployment."),
    chips=["TypeScript", "React 19", "GitHub Pages"],
    ways=[("share-2", "Graph", "Cypher-style queries"), ("table-2", "Table", "Sort and filter"),
          ("book-open", "Read", "One chapter a page")])

# live=True: the card links to a running site; otherwise to the source
PROJECTS = [
    dict(slug="blueprint", tag="Course", accent="azure", icon="layers", logo="p-blueprint", live=True, title="AI Engineering Blueprint",
         desc="Grows one API call into a production AI system: 19 lessons and 35 interactives, including a Sorani tokenizer.",
         chips=["HTML", "KaTeX", "Playwright"]),
    dict(slug="kdx", tag="Language AI", accent="green", icon="scan-text", live=False, title="Kurdish Data Explorer",
         desc="A research workspace for Sorani text: topic models over 100,000 documents, embedding comparison and grounded Q&A.",
         chips=["FastAPI", "React", "BERTopic"]),
    dict(slug="mcp-index", tag="Systems", accent="orange", icon="plug", live=False, title="MCP Index",
         desc="A source-first knowledge base for the Model Context Protocol, with 19,638 registry servers and a chat that cites commits.",
         chips=["Next.js", "RAG", "Obsidian"]),
    dict(slug="vejin", tag="Kurdish literature", accent="amber", icon="feather", live=True, title="Vejin",
         desc="A reading room for Feqiyê Teyran's Bêyta Dilî in Kurdish Arabic script, Kurmanji Latin, Arabic and English.",
         chips=["Classical poetry", "Four scripts"]),
    dict(slug="halo", tag="Interfaces", accent="amber", icon="sparkles", live=False, title="Halo",
         desc="A design skill for AI agents that builds calm, bilingual interfaces with quiet motion and vector PDF.",
         chips=["Agent skill", "MIT licence"]),
    dict(slug="tablet", tag="Systems", accent="orange", icon="pen-tool", live=False, title="Gotop tablet driver",
         desc="Full-area, pressure-sensitive Linux support for VINSA, 10moons and other Gotop 08f2:6811 tablets.",
         chips=["C", "libusb", "uinput"]),
    dict(slug="aro", tag="Research tools", accent="green", icon="book-open-check", logo="p-aro", live=True, title="ARO Publication Guide",
         desc="A source-linked companion for publishing in Koya University's journal, from manuscript to DOI.",
         chips=["Knowledge graph", "Static site"]),
    dict(slug="hitex", tag="Data UI", accent="azure", icon="calendar-clock", live=True, title="HITEX 26 Explorer",
         desc="An independent planner for a conference in Erbil: a to-scale schedule, a live Now marker and speaker search.",
         chips=["Next.js 16", "Tailwind CSS 4", "Recharts"]),
]

MORE = [
    dict(slug="ml-exam", icon="graduation-cap", accent="azure", live=False, title="ML and DL assessment",
         desc="A 60-question exam drawn from 304 authored machine learning questions."),
    dict(slug="kinship", icon="users", accent="green", logo="p-kinship", live=True, title="Kinship Studio",
         desc="A local-first family tree whiteboard that keeps records in your browser."),
    dict(slug="krg-graph", icon="database", accent="azure", live=False, title="KRG open data graph",
         desc="Kurdistan Region open data modelled and queried as a Neo4j graph."),
    dict(slug="fuzzy", icon="heart-pulse", accent="orange", live=False, title="Fuzzy CPB controller",
         desc="A nine-rule Mamdani controller for a heart-lung bypass pump."),
    dict(slug="cost", icon="calculator", accent="green", logo="p-cost", live=True, title="Model cost calculator",
         desc="Works out what an LLM workload costs before you run it."),
    dict(slug="conan", icon="search", accent="orange", logo="p-conan", live=True, title="Conan Casebook",
         desc="255 Detective Conan episodes in nine arcs, each with its rating."),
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
    ("AI agents", [("claude", "Claude Code"), ("mcp", "MCP")]),
    ("Data", [("neo4j", "Neo4j"), ("postgres", "PostgreSQL"), ("sqlite", "SQLite")]),
    ("DevOps and cloud", [("docker", "Docker"), ("githubactions", "GH Actions"), ("linux", "Linux"),
                          ("vercel", "Vercel"), ("fly", "Fly.io")]),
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


def bpe_stages():
    freq = {}
    for line in CORPUS:
        for w in line.split():
            freq[w] = freq.get(w, 0) + 1
    words = [[list(w), f] for w, f in freq.items()]
    merges = []
    while len(merges) < max(STEPS):
        counts = {}
        for syms, f in words:
            for i in range(len(syms) - 1):
                counts[(syms[i], syms[i + 1])] = counts.get((syms[i], syms[i + 1]), 0) + f
        if not counts:
            break
        best = max(counts.items(), key=lambda kv: kv[1])[0]   # first seen wins ties
        merges.append(best)
        for w in words:
            w[0] = _apply(w[0], *best)
    stages = []
    for k in STEPS:
        seg = []
        for w in SHOW.split():
            syms = list(w)
            for m in merges[:k]:
                syms = _apply(syms, *m)
            seg.append(syms)
        stages.append(seg)
    return stages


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
LOOP = 12.0
T = [0.0, 2.8, 5.6, 8.4]


def pct(s):
    return f"{s / LOOP * 100:.2f}%"


def hero(theme):
    stages = bpe_stages()
    counts = [sum(len(w) for w in s) for s in stages]
    c = Card(WIDE, 404, theme,
             f"{EYEBROW}. {HEAD[0]} {HEAD[1]} {ABOUT} A live tokenizer merges the Bahdini sentence "
             f"for “I speak Kurdish” from {counts[0]} tokens to {counts[-1]}.")
    p = c.p
    c.frame()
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
    c.eyebrow(ix + 22, py + 36, "Live tokenizer", fill="greenT")
    c.text(px + pw - 22, py + 36, "Bahdini", size=12, fill="ink3", anchor="end")
    wy, wh = py + 54, 156
    c.add(f'<rect x="{ix}" y="{wy}" width="{iw}" height="{wh}" rx="14" fill="{p["well"] if theme == "light" else "#14151B"}"/>')

    snappy, tn = spring(**SNAPPY)
    smooth, ts = spring(**SMOOTH)
    inner = iw - 24                                   # keep 12px of well on each side
    for k, stage in enumerate(stages):
        rows = [stage[:3], stage[3:]]                 # two lines, as on the portfolio
        for r, words in enumerate(rows):
            size, ws, gap, wgap, total = fit_row(words, inner)
            toks = [(t, wi) for wi, w in enumerate(words) for t in w]
            xr = ix + iw / 2 + total / 2              # right edge: Kurdish reads right to left
            assert xr - total >= ix + 12 - .01 and xr <= ix + iw - 12 + .01
            ty = wy + 30 + r * 58
            prev = None
            for i, ((tok, wi), tw) in enumerate(zip(toks, ws)):
                if prev is not None and wi != prev:
                    xr -= wgap - gap
                prev = wi
                tx = xr - tw
                hit = tok == TARGET
                fill = "#FFE4D8" if hit and theme == "light" else ("#3A2016" if hit else p["card"])
                stroke = p["orange"] if hit else p["rim"]
                op = "" if k == len(stages) - 1 else ' opacity="0"'
                c.add(f'<g class="sp s{k}" style="animation-delay:{(r * 6 + i) * .025:.3f}s"{op}>'
                      f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="42" rx="11" fill="{fill}" stroke="{stroke}"/>')
                c.text(tx + tw / 2, ty + 28, tok, size=size, weight=600, family="arabic",
                       fill=p["orangeT"] if hit else p["ink"], anchor="middle")
                c.add("</g>")
                xr = tx - gap

    # merges slider
    sy = wy + wh + 30
    c.add(f'<rect x="{ix}" y="{sy - 2}" width="{iw}" height="4" rx="2" fill="{p["rim"]}"/>'
          f'<rect class="fill" x="{ix}" y="{sy - 2}" width="{iw}" height="4" rx="2" fill="{p["azure"]}"/>'
          f'<g class="knob"><circle cx="{ix + iw}" cy="{sy}" r="10" fill="{p["card"] if theme == "light" else "#F5F6F8"}" '
          f'stroke="{p["azure"]}" stroke-width="3"/></g>')
    for k, n in enumerate(counts):
        op = "" if k == len(counts) - 1 else ' opacity="0"'
        c.add(f'<g class="c{k}"{op}>')
        c.text(ix, sy + 44, f"{n} tokens", size=14, weight=500, family="mono")
        c.text(ix + iw, sy - 16, f"{STEPS[k]} merges", size=11.5, family="mono", fill="ink3", anchor="end")
        c.add("</g>")
    c.text(px + pw - 22, sy + 44, GLOSS, size=12, fill="ink3", anchor="end")

    # motion: one loop, every move on an Apple spring
    css = [f".rise{{animation:rise {ts * 1.6:.2f}s backwards;animation-timing-function:{spring(duration=.8)[0]}}}"
           "@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
           f".rule{{transform-box:fill-box;transform-origin:0 50%;animation:rl {spring(duration=1)[1]:.2f}s .15s backwards;"
           f"animation-timing-function:{spring(duration=1)[0]}}}"
           "@keyframes rl{from{transform:scaleX(0)}to{transform:scaleX(1)}}"]
    for k in range(len(stages)):
        start = T[k]
        end = T[k + 1] if k + 1 < len(T) else LOOP - .5
        ease = smooth if k == 0 else snappy
        settle = ts if k == 0 else tn
        enter = "opacity:0;transform:translateY(10px)" if k == 0 else "opacity:0;transform:scale(.72)"
        frames = [f"0%,{pct(start)}{{{enter};animation-timing-function:{ease}}}" if start > 0
                  else f"0%{{{enter};animation-timing-function:{ease}}}",
                  f"{pct(start + settle)},{pct(end - .3)}{{opacity:1;transform:none;animation-timing-function:ease-in}}",
                  f"{pct(end)},100%{{opacity:0;transform:scale(.94)}}"]
        css.append(f".s{k}{{animation:s{k} {LOOP:.0f}s infinite backwards}}@keyframes s{k}{{{''.join(frames)}}}")
        if k == 0:
            cf = f"0%,{pct(end - .2)}{{opacity:1}}{pct(end)},{pct(LOOP - .2)}{{opacity:0}}100%{{opacity:1}}"
        else:
            cf = f"0%,{pct(start)}{{opacity:0}}{pct(start + .2)},{pct(end - .2)}{{opacity:1}}{pct(end)},100%{{opacity:0}}"
        css.append(f".c{k}{{animation:c{k} {LOOP:.0f}s infinite}}@keyframes c{k}{{{cf}}}")
    kn, fl = [], []
    for k in range(len(STEPS)):
        frac = STEPS[k] / STEPS[-1]
        at = pct(T[k] + (tn if k else 0))
        nxt = pct(T[k + 1]) if k + 1 < len(T) else pct(LOOP - .5)
        kn.append(f"{at},{nxt}{{transform:translateX({-(1 - frac) * iw:.1f}px);animation-timing-function:{snappy}}}")
        fl.append(f"{at},{nxt}{{transform:scaleX({max(frac, .001):.3f});animation-timing-function:{snappy}}}")
    css.append(f".knob{{animation:kn {LOOP:.0f}s infinite}}@keyframes kn{{{''.join(kn)}"
               f"100%{{transform:translateX({-iw:.1f}px)}}}}"
               f".fill{{transform-box:fill-box;transform-origin:0 50%;animation:fl {LOOP:.0f}s infinite}}"
               f"@keyframes fl{{{''.join(fl)}100%{{transform:scaleX(.001)}}}}")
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


# ---------------------------------------------------------------- featured
def featured(theme):
    f = FEATURED
    c = Card(WIDE, 232, theme, f"Building now: {''.join(f['title'])} {f['desc']}")
    c.frame(radius=32, featured=True)
    x = 36
    c.tile(x, 30, 40, "green", "waypoints")
    c.add(f'<circle cx="{x + 58}" cy="50" r="4" fill="{c.p["green"]}"/>')
    c.add(f'<g class="sp ping"><circle cx="{x + 58}" cy="50" r="4" fill="none" stroke="{c.p["green"]}" stroke-width="1.5"/></g>')
    c.eyebrow(x + 72, 54, "Building now · live", fill="greenT")
    assert measure("".join(f["title"]), 30, 600, track=-0.04) < 480
    c.two_tone(x, 110, *f["title"], size=30)
    for k, line in enumerate(wrap(f["desc"], 440, 15)):
        c.text(x, 140 + k * 23, line, size=15, fill="ink2")
    cx = x
    for ch in f["chips"]:
        cx += c.chip(cx, 186, ch) + 8
    for i, (icon, title, sub) in enumerate(f["ways"]):
        step_tile(c, 536, 26 + i * 64, 270, icon, title, sub, accent=["azure", "orange", "green"][i])
    ping, _ = spring(duration=1.2)
    c.css.append(f".ping{{animation:pg 2.4s infinite;animation-timing-function:{ping}}}"
                 "@keyframes pg{0%{transform:scale(1);opacity:.8}70%,100%{transform:scale(2.2);opacity:0}}")
    return c


# ---------------------------------------------------------------- projects
def project(proj):
    def build(theme):
        c = Card(HALF, 232, theme, f"{proj['title']}: {proj['desc']} Built with {', '.join(proj['chips'])}.")
        c.frame()
        if proj.get("logo"):
            c.logo(proj["logo"], 24, 24, 42)
        else:
            c.tile(24, 24, 42, proj["accent"], proj["icon"])
        c.eyebrow(80, 50, proj["tag"])
        source_mark(c, HALF - 24, 50, proj["live"])
        c.text(24, 100, proj["title"], size=21, weight=600)
        lines = wrap(proj["desc"], HALF - 48, 14.5)
        assert len(lines) <= 3, (proj["title"], lines)
        for i, line in enumerate(lines):
            c.text(24, 128 + i * 21.5, line, size=14.5, fill="ink2")
        x = 24
        for ch in proj["chips"]:
            x += c.chip(x, 186, ch) + 8
        return c
    return build


def more(item):
    def build(theme):
        c = Card(THIRD, 160, theme, f"{item['title']}: {item['desc']}")
        c.frame(radius=20)
        if item.get("logo"):
            c.logo(item["logo"], 20, 20, 36)
        else:
            c.tile(20, 20, 36, item["accent"], item["icon"])
        source_mark(c, THIRD - 20, 42, item["live"])
        c.text(20, 84, item["title"], size=16, weight=600)
        lines = wrap(item["desc"], THIRD - 40, 13)
        assert len(lines) <= 3, (item["title"], lines)
        for i, line in enumerate(lines):
            c.text(20, 108 + i * 19, line, size=13, fill="ink2")
        return c
    return build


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
            assert len(items) * pitch <= WIDE // 2 - 30, group
            for i, (key, name) in enumerate(items):
                tx = x0 + i * pitch + (pitch - tile) / 2 - 8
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
    both("project-atlas", featured)
    for proj in PROJECTS:
        both(f"project-{proj['slug']}", project(proj))
    for item in MORE:
        both(f"more-{item['slug']}", more(item))
    both("path", path)
    for item in LINKS:
        both(f"link-{item['slug']}", link(item))
    both("stack", stack)


if __name__ == "__main__":
    main()
