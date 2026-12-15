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

from kit import HALF, USER, WIDE, Card, both, measure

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
def summary_card(s):
    # optional metrics show only when they are above zero; six tiles at most
    optional = [("Pull requests", s["prs"]), ("Code reviews", s["reviews"]), ("Stars earned", s["stars"])]
    picked = [(k, short(v)) for k, v in optional if v][:2]
    tiles = ([("Contributions", short(s["total"])), ("Commits", short(s["commits"]))] + picked +
             [("Repositories", short(s["repos"])), ("Longest streak", f"{s['streak']} days")])

    def build(theme):
        c = Card(WIDE, 128, theme, "Since " + s["since"] + ": " +
                 ", ".join(f"{v} {k.lower()}" for k, v in tiles))
        c.text(30, 38, f"On GitHub since {s['since']}", size=14, weight=600)
        col_w = (WIDE - 60) / len(tiles)
        for i, (label, value) in enumerate(tiles):
            x = 30 + i * col_w
            if i:
                c.add(f'<line x1="{x - 14:.1f}" y1="62" x2="{x - 14:.1f}" y2="104" stroke="{c.p["line"]}"/>')
            c.text(x, 86, value, size=26, weight=700)
            c.text(x, 106, label, size=12.5, fill="muted")
        return c
    return build


def calendar_card(s):
    days = days_of(s["last"])
    total = s["last"]["contributionCalendar"]["totalContributions"]
    weeks = s["last"]["contributionCalendar"]["weeks"]
    peak = max([d["contributionCount"] for d in days] + [1])

    def level(n):
        if n == 0:
            return 0
        return min(4, 1 + int(3 * n / peak + 0.0001)) if peak > 3 else min(4, n)

    def build(theme):
        c = Card(WIDE, 178, theme, f"{total} contributions in the last 12 months")
        c.text(30, 38, "Last 12 months", size=14, weight=600)
        c.text(WIDE - 30, 38, f"{total:,} contributions", size=13, fill="muted", anchor="end")
        cell, gap = 11, 3
        x0, y0 = 66, 64
        for lab, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
            c.text(30, y0 + row * (cell + gap) + 9, lab, size=10.5, fill="muted")
        last_month = None
        for wi, w in enumerate(weeks):
            x = x0 + wi * (cell + gap)
            first = w["contributionDays"][0]["date"]
            m = first[5:7]
            if m != last_month and wi < len(weeks) - 2:
                if last_month is not None:
                    name = dt.date.fromisoformat(first).strftime("%b")
                    c.text(x, y0 - 8, name, size=10.5, fill="muted")
                last_month = m
            for d in w["contributionDays"]:
                y = y0 + d["weekday"] * (cell + gap)
                col = c.p["heat"][level(d["contributionCount"])]
                c.add(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{col}"/>')
        return c
    return build


def languages_card(s):
    langs = s["langs"]
    total = sum(v[0] for _, v in langs) or 1
    top = langs[:6]
    rest = total - sum(v[0] for _, v in top)

    def build(theme):
        names = ", ".join(f"{n} {v[0] / total:.0%}" for n, v in top)
        c = Card(HALF, 214, theme, f"Languages across my repositories: {names}")
        c.text(26, 38, "Languages in my repos", size=14, weight=600)
        x, bw = 26, HALF - 52
        segs = top + ([("Other", (rest, c.p["line"]))] if rest > 0 else [])
        c.add('<clipPath id="bar"><rect x="26" y="56" width="%d" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">' % bw)
        for name, (size, color) in segs:
            w = bw * size / total
            c.add(f'<rect x="{x:.1f}" y="56" width="{w + .5:.1f}" height="10" fill="{color}"/>')
            x += w
        c.add("</g>")
        for i, (name, (size, color)) in enumerate(top):
            col, row = i % 2, i // 2
            lx, ly = 26 + col * 182, 98 + row * 34
            c.add(f'<circle cx="{lx + 5}" cy="{ly - 4.5}" r="5" fill="{color}"/>')
            c.text(lx + 18, ly, name, size=13.5, weight=500)
            c.text(lx + 168, ly, f"{size / total:.0%}", size=13, fill="muted", anchor="end")
        if not top:
            c.text(26, 110, "No language data yet.", size=13.5, fill="muted")
        return c
    return build


def weekday_card(s):
    wd = s["weekday"]
    order = [1, 2, 3, 4, 5, 6, 0]
    labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    peak = max(wd) or 1
    busiest = labels[order.index(wd.index(max(wd)))] if max(wd) else None

    def build(theme):
        c = Card(HALF, 214, theme, "Contributions by weekday" +
                 (f", busiest on {busiest}" if busiest else ""))
        c.text(26, 38, "When I ship", size=14, weight=600)
        if busiest:
            full = dict(Mon="Monday", Tue="Tuesday", Wed="Wednesday", Thu="Thursday",
                        Fri="Friday", Sat="Saturday", Sun="Sunday")[busiest]
            c.text(HALF - 26, 38, f"Busiest on {full}", size=12.5, fill="muted", anchor="end")
        base, top_h = 178, 104
        slot = (HALF - 52) / 7
        for i, k in enumerate(order):
            h = max(3, top_h * wd[k] / peak)
            x = 26 + i * slot + slot * 0.2
            col = c.p["sun"] if wd[k] == peak and max(wd) else c.p["green"]
            c.add(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{slot * 0.6:.1f}" height="{h:.1f}" rx="4" fill="{col}"/>')
            c.text(x + slot * 0.3, base + 20, labels[i], size=11.5, fill="muted", anchor="middle")
        return c
    return build


def placeholder(name, w, h, title):
    def build(theme):
        c = Card(w, h, theme, f"{title}: waiting for the first refresh")
        c.text(26 if w < WIDE else 30, 38, title, size=14, weight=600)
        c.text(w / 2, h / 2 + 10, "Fills in after the first workflow run.", size=13,
               fill="muted", anchor="middle")
        return c
    both(name, build)


CARDS = [("stats-summary", WIDE, 128, "On GitHub"), ("stats-calendar", WIDE, 178, "Last 12 months"),
         ("stats-languages", HALF, 214, "Languages in my repos"), ("stats-weekdays", HALF, 214, "When I ship")]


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
    both("stats-calendar", calendar_card(s))
    both("stats-languages", languages_card(s))
    both("stats-weekdays", weekday_card(s))
    print(f"{s['total']} contributions, {s['repos']} repos, streak {s['streak']}")


if __name__ == "__main__":
    main()
