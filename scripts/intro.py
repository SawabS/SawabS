#!/usr/bin/env python3
"""Render the static cards: hero, projects, links and tech stack.

Edit the data below and run `python3 scripts/intro.py`. No token needed.
"""
import math
import random

from kit import ACCENTS, HALF, THIRD, WIDE, Card, both, measure, wrap

NAME = "Sawab Sarkavri"
TAGLINE = "I teach machines to read Kurdish."
ABOUT = ("AI research engineer at Newroz Telecom and MSc AI student in Erbil. "
         "I build agentic systems, enterprise AI, and tokenizers for a language "
         "most models skipped.")
PLACE = "Erbil, Kurdistan Region of Iraq"

# The hero animation: byte-pair encoding merging a Kurmanji sentence.
SENTENCE = "Ez kurdî dixwînim"
GLOSS = "Kurmanji for “I read Kurdish”"
STAGES = [
    [["E", "z"], ["k", "u", "r", "d", "î"], ["d", "i", "x", "w", "î", "n", "i", "m"]],
    [["Ez"], ["ku", "r", "dî"], ["di", "x", "wî", "nim"]],
    [["Ez"], ["kurdî"], ["dix", "wînim"]],
]

FEATURED = dict(
    slug="atlas", title="AI Engineering Atlas",
    desc=("An interactive knowledge base of 264 AI engineering concepts in nine "
          "chapters, from Python and LLMs to retrieval, agents, evals, security "
          "and deployment, drawn as a graph you can walk."),
    stack="TypeScript, React 19, GitHub Pages", where="sawabs.github.io/ai-engineering-atlas")

PROJECTS = [
    dict(slug="blueprint", title="AI Engineering Blueprint",
         desc=("A course that grows one API call into a production AI system: "
               "19 lessons and 35 interactives, including a Sorani tokenizer."),
         stack="HTML, KaTeX, Playwright"),
    dict(slug="kdx", title="Kurdish Data Explorer",
         desc=("A research workspace for Sorani text: BERTopic over 100,000 "
               "documents, embedding comparison and grounded Q&A."),
         stack="FastAPI, React, BERTopic"),
    dict(slug="mcp-index", title="MCP Index",
         desc=("A source-first knowledge base for the Model Context Protocol, "
               "with 19,638 registry servers and a chat that cites exact commits."),
         stack="Next.js, RAG, Obsidian"),
    dict(slug="noor", title="Noor UI",
         desc=("A monochrome React design system for AI products in English, "
               "Kurdish and Arabic, with full right-to-left support."),
         stack="React, TypeScript, WCAG 2.2 AA"),
    dict(slug="halo", title="Halo",
         desc=("A design skill for AI agents: calm, glossy, bilingual interfaces "
               "in English and Kurdish, with quiet motion and vector PDF."),
         stack="Agent skill, MIT licence"),
    dict(slug="tablet", title="Gotop tablet driver",
         desc=("Full-area, pressure-sensitive Linux support for VINSA, 10moons "
               "and other Gotop 08f2:6811 tablets, with no kernel module."),
         stack="C, libusb, uinput"),
    dict(slug="aro", title="ARO Publication Guide",
         desc=("A source-linked companion for publishing in Koya University's "
               "journal, from manuscript to DOI, with a 139-node knowledge graph."),
         stack="Static site, knowledge graph"),
    dict(slug="hitex", title="HITEX 26 Explorer",
         desc=("An independent planner for a conference in Erbil: a to-scale "
               "schedule, a live Now marker and speaker search."),
         stack="Next.js 16, Tailwind CSS 4, Recharts"),
]

LINKS = [
    dict(slug="portfolio", title="Portfolio", sub="sawabs.github.io/portfolio"),
    dict(slug="linkedin", title="LinkedIn", sub="in/sawabsarkavri22"),
    dict(slug="email", title="Email", sub="sawabsarkavri@proton.me"),
]

# (group, [(label, simple-icons slug or None)])
STACK = [
    ("Languages", [("Python", "python"), ("TypeScript", "typescript"),
                   ("JavaScript", "javascript"), ("C / C++", "cplusplus")]),
    ("AI and NLP", [("Hugging Face", "huggingface"), ("Claude", "claude"),
                    ("OpenAI", None), ("NVIDIA NIM", "nvidia"),
                    ("MCP", "modelcontextprotocol"), ("BERTopic", None)]),
    ("Web", [("React", "react"), ("Next.js", "nextdotjs"), ("Tailwind CSS", "tailwindcss"),
             ("FastAPI", "fastapi"), ("Node.js", "nodedotjs"), ("NestJS", "nestjs")]),
    ("Data and ops", [("Neo4j", "neo4j"), ("Linux", "linux"), ("GitHub Actions", "githubactions"),
                      ("Playwright", None), ("Vercel", "vercel"), ("Fly.io", "flydotio")]),
]

# icons that read badly in one theme get the ink colour instead
MONO = {"nextdotjs", "vercel", "linux", "claude", "modelcontextprotocol", "flydotio"}


# ---------------------------------------------------------------- hero
def tile_row(c, stage, x0, y, size, cls, start_opacity, pad=8):
    p = c.p
    gap, word_gap = (3, 10) if pad < 8 else (4, 12)
    x, i = x0, 0
    out = [f'<g class="{cls}" opacity="{start_opacity}">']
    c.parts, saved = [], c.parts
    for w, word in enumerate(stage):
        if w:
            x += word_gap - gap
        for tok in word:
            tw = measure(tok, size, 600) + pad * 2
            col = p[ACCENTS[i % 3]]
            c.add(f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="36" rx="6" '
                  f'fill="{col}" fill-opacity=".16" stroke="{col}" stroke-opacity=".6"/>')
            c.text(x + tw / 2, y + 24, tok, size=size, weight=600, anchor="middle")
            x += tw + gap
            i += 1
    inner = "".join(c.parts)
    c.parts = saved
    c.add("".join(out) + inner + "</g>")
    return x - gap - x0


def hero(theme):
    c = Card(WIDE, 290, theme,
             f"{NAME}. {TAGLINE} {ABOUT} An animation shows byte-pair encoding "
             f"merging the Kurmanji sentence {SENTENCE} from 15 tokens to 4.")
    c.text(36, 84, NAME, size=42, weight=700)
    c.text(36, 122, TAGLINE, size=21, weight=500)
    for k, line in enumerate(wrap(ABOUT, 370, 14.5)):
        c.text(36, 160 + k * 23, line, size=14.5, fill="muted")
    c.text(36, 256, PLACE, size=13, weight=500, fill="muted")

    # tokenizer panel
    px, py, pw, ph = 428, 28, 384, 234
    c.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{c.p["faint"]}"/>')
    x0 = px + 22
    c.text(x0, py + 34, SENTENCE, size=16, weight=600)
    c.text(x0, py + 54, GLOSS, size=12.5, fill="muted")
    widths = [tile_row(c, s, x0, py + 76, 16, f"s{k}", 1 if k == 2 else 0, pad=5 if k == 0 else 9)
              for k, s in enumerate(STAGES)]
    assert max(widths) <= pw - 44, widths
    counts = [sum(len(w) for w in s) for s in STAGES]
    for k, n in enumerate(counts):
        c.add(f'<g class="s{k}" opacity="{1 if k == 2 else 0}">')
        c.text(x0, py + 160, f"{n} tokens", size=30, weight=700)
        c.add("</g>")
    c.text(x0, py + 188, "Byte-pair encoding merges the most frequent pairs.", size=12.5, fill="muted")
    c.text(x0, py + 207, "Fewer tokens make Kurdish cheaper and faster to run.", size=12.5, fill="muted")
    c.css.append(
        ".s0{animation:a0 12s infinite}.s1{animation:a1 12s infinite}.s2{animation:a2 12s infinite}"
        "@keyframes a0{0%,24%{opacity:1}30%,96%{opacity:0}100%{opacity:1}}"
        "@keyframes a1{0%,26%{opacity:0}32%,56%{opacity:1}62%,100%{opacity:0}}"
        "@keyframes a2{0%,58%{opacity:0}64%,94%{opacity:1}100%{opacity:0}}")
    return c


# ---------------------------------------------------------------- projects
def graph_motif(c, x0, y0, w, h):
    """The atlas as a graph: nine chapters around a hub, each with its concepts."""
    rnd = random.Random(264)
    cx, cy = x0 + w / 2, y0 + h / 2
    chapters, leaves = [], []
    for k in range(9):
        a = k / 9 * math.tau - math.pi / 2
        px, py = cx + math.cos(a) * w * 0.27, cy + math.sin(a) * h * 0.30
        chapters.append((px, py, k))
        for j in range(rnd.randint(2, 4)):
            b = a + (j - 1.5) * 0.32 + rnd.uniform(-.08, .08)
            r = rnd.uniform(0.40, 0.47)
            leaves.append((px, py, cx + math.cos(b) * w * r, cy + math.sin(b) * h * r * 1.05, k))
    line = c.p["line"]
    for i, (px, py, _) in enumerate(chapters):
        nx, ny, _ = chapters[(i + 1) % 9]
        c.add(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="{line}" stroke-width="1.4"/>')
        c.add(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{line}" stroke-width="1" stroke-dasharray="2 3"/>')
    for px, py, lx, ly, _ in leaves:
        c.add(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="{line}" stroke-width="1"/>')
    for _, _, lx, ly, k in leaves:
        col = c.p[ACCENTS[k % 3]]
        c.add(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="{col}" fill-opacity=".75"/>')
    for px, py, k in chapters:
        col = c.p[ACCENTS[k % 3]]
        c.add(f'<rect x="{px - 6:.1f}" y="{py - 6:.1f}" width="12" height="12" rx="3" fill="{col}"/>')
    c.add(f'<rect x="{cx - 9:.1f}" y="{cy - 9:.1f}" width="18" height="18" rx="4" '
          f'fill="{c.p["bg"]}" stroke="{c.p["ink"]}" stroke-width="1.6"/>')


def featured(theme):
    f = FEATURED
    c = Card(WIDE, 196, theme, f"Building: {f['title']}. {f['desc']} Built with {f['stack']}.")
    c.text(30, 46, "Building now", size=13, weight=500, fill="green")
    c.text(30, 78, f["title"], size=24, weight=700)
    for k, line in enumerate(wrap(f["desc"], 480, 14.5)):
        c.text(30, 108 + k * 22, line, size=14.5, fill="muted")
    c.text(30, 176, f"{f['stack']}.  {f['where']}", size=12.5, weight=500, fill="muted")
    graph_motif(c, 556, 14, 268, 168)
    return c


def project(proj, k):
    def build(theme):
        c = Card(HALF, 168, theme, f"{proj['title']}: {proj['desc']} Built with {proj['stack']}.")
        c.text(26, 46, proj["title"], size=19, weight=700)
        lines = wrap(proj["desc"], HALF - 52, 14)
        assert len(lines) <= 3, (proj["title"], lines)
        for i, line in enumerate(lines):
            c.text(26, 76 + i * 21, line, size=14, fill="muted")
        col = c.p[ACCENTS[k % 3]]
        c.add(f'<rect x="26" y="136" width="9" height="9" rx="2" fill="{col}"/>')
        c.text(42, 145, proj["stack"], size=12.5, weight=500, fill="muted")
        return c
    return build


# ---------------------------------------------------------------- links
def link(item):
    def build(theme):
        c = Card(THIRD, 84, theme, f"{item['title']}: {item['sub']}")
        x, y = 22, 24
        if item["slug"] == "linkedin":
            c.add(f'<rect x="{x}" y="{y}" width="36" height="36" rx="8" fill="#0A66C2"/>')
            c.text(x + 18, y + 26, "in", size=20, weight=700, fill="#FFFFFF", anchor="middle")
        elif item["slug"] == "email":
            c.add(f'<rect x="{x}" y="{y}" width="36" height="36" rx="8" fill="#6D4AFF"/>')
            c.icon("protonmail", x + 8, y + 8, 20, "#FFFFFF")
        else:
            c.add(f'<rect x="{x}" y="{y}" width="36" height="36" rx="8" fill="{c.p["green"]}" '
                  f'fill-opacity=".16" stroke="{c.p["green"]}" stroke-opacity=".6"/>')
            c.text(x + 18, y + 26, "S", size=19, weight=700, anchor="middle")
        c.text(72, 39, item["title"], size=16, weight=600)
        c.text(72, 60, item["sub"], size=12.5, fill="muted")
        return c
    return build


# ---------------------------------------------------------------- stack
def stack(theme):
    rows, chip_h, gap = [], 30, 8
    x_left, x_max = 170, WIDE - 28
    layout = []
    y = 30
    for group, items in STACK:
        x = x_left
        row = []
        for label, slug in items:
            w = measure(label, 13, 500) + 24 + (22 if slug else 0)
            if x + w > x_max:
                layout.append((group, row, y))
                group, row, x, y = "", [], x_left, y + chip_h + gap
            row.append((label, slug, x, w))
            x += w + gap
        layout.append((group, row, y))
        y += chip_h + 18
    h = y + 10
    names = ", ".join(lbl for _, items in STACK for lbl, _ in items)
    c = Card(WIDE, int(h), theme, f"Tech stack: {names}")
    for group, row, ry in layout:
        if group:
            c.text(30, ry + 20, group, size=14, weight=600)
        for label, slug, x, w in row:
            c.add(f'<rect x="{x:.1f}" y="{ry}" width="{w:.1f}" height="{chip_h}" rx="7" '
                  f'fill="{c.p["faint"]}" stroke="{c.p["edge"]}"/>')
            tx = x + 12
            if slug:
                color = c.p["ink"] if slug in MONO else None
                c.icon(slug, tx, ry + 7, 16, color)
                tx += 22
            c.text(tx, ry + 20, label, size=13, weight=500)
    return c


def main():
    both("hero", hero)
    both("project-atlas", featured)
    for k, proj in enumerate(PROJECTS):
        both(f"project-{proj['slug']}", project(proj, k))
    for item in LINKS:
        both(f"link-{item['slug']}", link(item))
    both("stack", stack)


if __name__ == "__main__":
    main()
