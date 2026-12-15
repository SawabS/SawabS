#!/usr/bin/env python3
"""Fetch GitHub activity and render the live stats cards.

Run by .github/workflows/refresh.yml. Needs GH_TOKEN. With the default
GITHUB_TOKEN the cards count public activity only; add a personal access
token as the STATS_TOKEN secret to include private repositories too.

  python3 scripts/stats.py                 # fetch and render
  python3 scripts/stats.py --placeholder   # cards that say "first refresh pending"
  python3 scripts/stats.py --sample FILE   # render from a saved JSON dump
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from kit import HALF, SMOOTH, USER, WIDE, Card, both, measure, spring

# Notebooks store outputs as code bytes and swamp the language chart.
EXCLUDE_LANGS = {"Jupyter Notebook"}

REPOS_Q = """query($login:String!,$cursor:String){user(login:$login){createdAt
 repositories(first:100,after:$cursor,ownerAffiliations:OWNER,isFork:false){totalCount
  pageInfo{hasNextPage endCursor}
  nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""

YEAR_Q = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
 contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions
  totalIssueContributions totalPullRequestReviewContributions restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""


def graphql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}",
                 "Content-Type": "application/json", "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]


def fetch():
    repos, cursor, created = [], None, None
    while True:
        u = graphql(REPOS_Q, login=USER, cursor=cursor)["user"]
        created = u["createdAt"]
        page = u["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    now = dt.datetime.now(dt.timezone.utc)
    years = []
    for year in range(int(created[:4]), now.year + 1):
        start = max(dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc),
                    dt.datetime.fromisoformat(created.replace("Z", "+00:00")))
        end = min(dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc), now)
        c = graphql(YEAR_Q, login=USER, **{"from": start.isoformat(), "to": end.isoformat()})
        years.append(c["user"]["contributionsCollection"])
    # the rolling last-year calendar, for the heatmap
    last = graphql(YEAR_Q, login=USER, **{"from": (now - dt.timedelta(days=364)).isoformat(),
                                          "to": now.isoformat()})["user"]["contributionsCollection"]
    return dict(created=created, repos=repos, years=years, last=last)


# ---------------------------------------------------------------- numbers
def days_of(coll):
    return [d for w in coll["contributionCalendar"]["weeks"] for d in w["contributionDays"]]


def longest_streak(days):
    best = cur = 0
    for d in sorted(days, key=lambda d: d["date"]):
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    return best


def short(n):
    if n >= 10000:
        return f"{n / 1000:.0f}k"
    if n >= 1000:
        return f"{n / 1000:.1f}k".replace(".0k", "k")
    return f"{n:,}"


def summarise(data):
    ys = data["years"]
    all_days = [d for y in ys for d in days_of(y)]
    langs = {}
    for r in data["repos"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE_LANGS:
                continue
            size, color = langs.get(n, (0, e["node"]["color"]))
            langs[n] = (size + e["size"], color or "#8b949e")
    weekday = [0] * 7
    for d in all_days:
        weekday[d["weekday"]] += d["contributionCount"]
    return dict(
        since=data["created"][:4],
        total=sum(y["contributionCalendar"]["totalContributions"] for y in ys),
        commits=sum(y["totalCommitContributions"] for y in ys),
        prs=sum(y["totalPullRequestContributions"] for y in ys),
        reviews=sum(y["totalPullRequestReviewContributions"] for y in ys),
        repos=len(data["repos"]),
        stars=sum(r["stargazerCount"] for r in data["repos"]),
        streak=longest_streak(all_days),
        langs=sorted(langs.items(), key=lambda kv: -kv[1][0]),
        weekday=weekday,
        last=data["last"],
    )


# ---------------------------------------------------------------- cards
# Same look as the intro cards: engine-style frames, mono eyebrows, and a
# reveal on load that runs on Apple springs.
EASE, SETTLE = spring(duration=0.7, bounce=0)
DRAW, DRAW_T = spring(duration=1.4, bounce=0)


GLYPHS = {"Contributions": "activity", "Commits": "git-commit-horizontal", "Pull requests": "git-pull-request",
          "Code reviews": "eye", "Stars earned": "star", "Repositories": "folder-git-2", "Longest streak": "flame"}


def reveal(c, cls="rv"):
    c.css.append(f".{cls}{{animation:{cls} {SETTLE:.2f}s backwards;animation-timing-function:{EASE};"
                 f"animation-delay:calc(var(--i,0) * 45ms + 80ms)}}"
                 f"@keyframes {cls}{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}")


def summary_card(s):
    optional = [("Pull requests", s["prs"]), ("Code reviews", s["reviews"]), ("Stars earned", s["stars"])]
    picked = [(k, short(v)) for k, v in optional if v][:2]
    tiles = ([("Contributions", short(s["total"])), ("Commits", short(s["commits"]))] + picked +
             [("Repositories", short(s["repos"])), ("Longest streak", f"{s['streak']}d")])

    def build(theme):
        c = Card(WIDE, 192, theme, f"On GitHub since {s['since']}: " +
                 ", ".join(f"{v} {k.lower()}" for k, v in tiles))
        c.frame()
        c.icon("github", 32, 35, 15, "ink3")
        c.eyebrow(54, 46, f"On GitHub since {s['since']}")
        n = len(tiles)
        gap = 10
        tw = (WIDE - 64 - gap * (n - 1)) / n
        for i, (label, value) in enumerate(tiles):
            x = 32 + i * (tw + gap)
            last = i == n - 1
            c.add(f'<g class="sp rv" style="--i:{i}">')
            c.add(f'<rect x="{x:.1f}" y="66" width="{tw:.1f}" height="96" rx="16" fill="{c.p["card2"]}" '
                  f'stroke="{c.p["green"] if last else c.p["rim"]}"/>')
            accent = ["azure", "green", "orange", "amber", "azure", "green"][i]
            c.glyph(GLYPHS.get(label, "activity"), x + 16, 80, 17, "greenT" if last else c.p[accent])
            c.text(x + 16, 128, value, size=28, weight=600, fill="greenT" if last else "ink")
            c.text(x + 16, 148, label, size=12, fill="ink3")
            c.add("</g>")
        reveal(c)
        return c
    return build


def activity_card(s):
    weeks = s["last"]["contributionCalendar"]["weeks"]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    total = s["last"]["contributionCalendar"]["totalContributions"]
    peak = max(totals) if totals else 0
    pi = totals.index(peak) if totals else 0
    peak_week = weeks[pi]["contributionDays"][0]["date"] if weeks else ""

    def build(theme):
        when = dt.date.fromisoformat(peak_week).strftime("%-d %b") if peak_week else ""
        c = Card(WIDE, 236, theme, f"{total} contributions in the last 12 months; busiest week {peak} (week of {when})")
        p = c.p
        c.frame()
        c.glyph("activity", 32, 35, 15, "ink3")
        c.eyebrow(54, 46, "Last 12 months")
        c.two_tone(32, 84, f"{total:,} contributions. ", f"Busiest week: {peak}.", size=26)
        wx, wy, ww, wh = 32, 104, WIDE - 64, 104
        c.add(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14" fill="{p["well"] if theme == "light" else "#14151B"}"/>')
        if len(totals) > 1:
            pad = 14
            top = max(peak, 1)
            xs = [wx + pad + i * (ww - 2 * pad) / (len(totals) - 1) for i in range(len(totals))]
            ys = [wy + wh - pad - t / top * (wh - 2 * pad) for t in totals]
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
            g = c.uid("ar")
            c.defs.append(f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["azure"]}" stop-opacity=".28"/>'
                          f'<stop offset="1" stop-color="{p["azure"]}" stop-opacity="0"/></linearGradient>')
            c.add(f'<polygon class="area" points="{xs[0]:.1f},{wy + wh - pad} {pts} {xs[-1]:.1f},{wy + wh - pad}" fill="url(#{g})"/>')
            c.add(f'<rect x="{xs[pi] - 7:.1f}" y="{wy}" width="14" height="{wh}" fill="{p["azure"]}" opacity=".12"/>')
            c.add(f'<polyline class="line" pathLength="1" points="{pts}" fill="none" stroke="{p["azure"]}" stroke-width="2" '
                  f'stroke-linejoin="round" stroke-linecap="round"/>')
            c.add(f'<g class="sp dot"><circle cx="{xs[pi]:.1f}" cy="{ys[pi]:.1f}" r="5" fill="{p["azure"]}" stroke="{p["card"]}" stroke-width="2"/></g>')
            # month ticks
            last = None
            for i, w in enumerate(weeks):
                m = w["contributionDays"][0]["date"][5:7]
                if last is not None and m != last and i < len(weeks) - 1:
                    name = dt.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
                    c.text(xs[i], wy + wh + 18, name, size=10.5, family="mono", fill="ink3", anchor="middle")
                last = m
            c.css.append(f".line{{stroke-dasharray:1;animation:dr {DRAW_T:.2f}s .1s backwards;animation-timing-function:{DRAW}}}"
                         "@keyframes dr{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
                         f".area{{animation:fa {DRAW_T:.2f}s .3s backwards}}@keyframes fa{{from{{opacity:0}}to{{opacity:1}}}}"
                         f".dot{{animation:dp {spring(duration=.5, bounce=.3)[1]:.2f}s {DRAW_T * .8:.2f}s backwards;"
                         f"animation-timing-function:{spring(duration=.5, bounce=.3)[0]}}}"
                         "@keyframes dp{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:none}}")
        return c
    return build


def languages_card(s):
    langs = s["langs"]
    total = sum(v[0] for _, v in langs) or 1
    top = langs[:6]
    rest = total - sum(v[0] for _, v in top)

    def build(theme):
        c = Card(HALF, 300, theme, "Languages I write: " +
                 ", ".join(f"{n} {v[0] / total:.1%}" for n, v in top))
        p = c.p
        cols = [p["azure"], p["green"], p["orange"], p["amber"], "#9D7BFF", "#2CB0A1", p["ink3"]]
        c.frame()
        c.glyph("code-xml", 26, 35, 15, "ink3")
        c.eyebrow(48, 46, "Languages I write")
        segs = [(n, v[0]) for n, v in top] + ([("Other", rest)] if rest > 0 else [])
        x, bw, gap = 26.0, HALF - 52, 3
        usable = bw - gap * (len(segs) - 1)
        for i, (name, size) in enumerate(segs):
            w = max(3, usable * size / total)
            c.add(f'<g class="sp rv" style="--i:{i}"><rect x="{x:.1f}" y="68" width="{w:.1f}" height="12" rx="6" fill="{cols[i]}"/></g>')
            x += w + gap
        for i, (name, size) in enumerate(segs):
            ly = 120 + i * 26
            c.add(f'<circle cx="31" cy="{ly - 4.5}" r="5" fill="{cols[i]}"/>')
            c.text(46, ly, name, size=14, weight=500)
            c.text(HALF - 26, ly, f"{size / total:.1%}", size=13, family="mono", fill="ink3", anchor="end")
        if not top:
            c.text(26, 130, "No language data yet.", size=13.5, fill="ink3")
        reveal(c)
        return c
    return build


def weekday_card(s):
    wd = s["weekday"]
    order = [1, 2, 3, 4, 5, 6, 0]
    labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    full = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    peak = max(wd) or 1
    bi = order.index(wd.index(max(wd))) if max(wd) else None

    def build(theme):
        c = Card(HALF, 300, theme, "Weekly rhythm: " + ", ".join(f"{labels[i]} {wd[k]}" for i, k in enumerate(order)) +
                 (f"; busiest on {full[bi]}" if bi is not None else ""))
        p = c.p
        c.frame()
        c.glyph("clock-3", 26, 35, 15, "ink3")
        c.eyebrow(48, 46, "Weekly rhythm")
        c.text(HALF - 26, 46, "All time", size=12, fill="ink3", anchor="end")
        base, top_h = 254, 150
        slot = (HALF - 52) / 7
        for i, k in enumerate(order):
            h = max(4, top_h * wd[k] / peak)
            x = 26 + i * slot + slot * .14
            bw = slot * .72
            busy = i == bi
            col = p["orange"] if busy else (p["azure"] if theme == "dark" else "#4D8DFF")
            op = 1 if busy else .78
            c.add(f'<g class="bar" style="--i:{i}"><rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" '
                  f'rx="7" fill="{col}" opacity="{op}"/></g>')
            c.text(x + bw / 2, base - h - 8, short(wd[k]), size=12, weight=600, fill="ink" if busy else "ink2", anchor="middle")
            c.text(x + bw / 2, base + 22, labels[i], size=11.5, family="mono",
                   fill="ink" if busy else "ink3", anchor="middle")
        e, t = spring(duration=.7, bounce=.15)
        c.css.append(".bar{transform-box:fill-box;transform-origin:50% 100%;"
                     f"animation:gr {t:.2f}s backwards;animation-timing-function:{e};animation-delay:calc(var(--i) * 50ms + 100ms)}}"
                     "@keyframes gr{from{transform:scaleY(0)}to{transform:scaleY(1)}}")
        return c
    return build


def placeholder(name, w, h, title):
    def build(theme):
        c = Card(w, h, theme, f"{title}: waiting for the first refresh")
        c.frame()
        c.eyebrow(26 if w < WIDE else 32, 46, title)
        c.text(w / 2, h / 2 + 14, "Fills in after the first workflow run.", size=13, fill="ink3", anchor="middle")
        return c
    both(name, build)


CARDS = [("stats-summary", WIDE, 192, "On GitHub"), ("stats-activity", WIDE, 236, "Last 12 months"),
         ("stats-languages", HALF, 300, "Languages I write"), ("stats-weekdays", HALF, 300, "Weekly rhythm")]


def main():
    if "--placeholder" in sys.argv:
        for args in CARDS:
            placeholder(*args)
        return
    if "--sample" in sys.argv:
        data = json.load(open(sys.argv[sys.argv.index("--sample") + 1]))
    else:
        data = fetch()
    s = summarise(data)
    both("stats-summary", summary_card(s))
    both("stats-activity", activity_card(s))
    both("stats-languages", languages_card(s))
    both("stats-weekdays", weekday_card(s))
    print(f"{s['total']} contributions, {s['repos']} repos, streak {s['streak']}")


if __name__ == "__main__":
    main()
