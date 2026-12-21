#!/usr/bin/env python3
"""Builds the images and auto-updating blocks of the profile README.

  python3 .github/scripts/profile.py assets          # static art -> assets/ (name in 3D bricks, product cards); commit these
  python3 .github/scripts/profile.py build           # daily: contribution charts + blog cards -> dist/, quote + writing blocks in README
  python3 .github/scripts/profile.py build --mock    # same, with fake contribution data (no token needed)

Everything is plain SVG drawn here (no third-party image services), in a dark and a light
version, picked by the README through <picture> + prefers-color-scheme.
"""
import datetime as dt
import json
import math
import os
import random
import re
import sys
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from html import escape as esc

LOGIN = "Rugved7"
RSS = "https://rugved.pages.dev/rss.xml"
# placeholder posts on the site that should never show up on the profile
SAMPLE_SLUGS = {"connection-pool-lying", "zero-downtime-deploys", "rate-limiting-token-bucket"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "fg": "#e6edf3", "muted": "#9198a1", "faint": "#6e7681", "line": "#30363d", "card": "#151b23",
        "bg": "#0d1117",
        # name bricks: quiet slate, not a colour show
        "brick": ("#d1d9e0", "#9ea7b3", "#656d76"),   # top, front, side
        # contribution levels 0..4 (muted teal)
        "levels": ["#1f262e", "#12403b", "#13685d", "#1f9a83", "#5fd1b3"],
        "accent": "#5fd1b3",
    },
    "light": {
        "fg": "#1f2328", "muted": "#59636e", "faint": "#818b98", "line": "#d1d9e0", "card": "#f6f8fa",
        "bg": "#ffffff",
        "brick": ("#8c959f", "#59636e", "#353c44"),
        "levels": ["#eaeef2", "#b5e3d6", "#6cc4ab", "#2a9a7f", "#126150"],
        "accent": "#1a7f64",
    },
}


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
            f'role="img" aria-label="{esc(label)}">\n{body}\n</svg>\n')


def shade(hex_color, f):
    """Darken (f<1) or lighten (f>1) a #rrggbb colour."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    if f <= 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def poly(points, fill, stroke=None, sw=0.6):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{pts}" fill="{fill}"{s}/>'


# ─────────────────────────────── name in 3D bricks ───────────────────────────────
FONT = {
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
}


def name_bricks(theme, word="RUGVED"):
    t = THEMES[theme]
    top, front, side = t["brick"]
    s, dx, dy = 18, 9, -9            # brick size and extrusion (up and to the right)
    gap = 1                          # one empty column between letters
    cells = []
    for li, ch in enumerate(word):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    cells.append((li * (5 + gap) + c, r))
    cols = len(word) * (5 + gap) - gap
    pad = 6
    w, h = cols * s + dx + pad * 2, 7 * s - dy + pad * 2
    ox, oy = pad, pad - dy
    out = []
    # paint back to front: bottom rows first (upper bricks sit on top), then left to right
    for c, r in sorted(cells, key=lambda p: (-p[1], p[0])):
        x, y = ox + c * s, oy + r * s
        out.append(poly([(x, y), (x + dx, y + dy), (x + s + dx, y + dy), (x + s, y)], top, t["bg"]))            # top
        out.append(poly([(x + s, y), (x + s + dx, y + dy), (x + s + dx, y + s + dy), (x + s, y + s)], side, t["bg"]))  # side
        out.append(poly([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], front, t["bg"]))                      # face
    return svg(w, h, "\n".join(out), word)


# ─────────────────────────────── product cards ───────────────────────────────
PRODUCTS = {
    "termai": {
        "name": "TermAI", "url": "termai-rouge.vercel.app", "tag": "CLI  ·  v1.0",
        "text": "AI in your terminal. Chat with local Ollama models or Gemini with your own key, "
                "pipe command output, attach files and review git diffs. One Go binary, six platforms.",
        "stack": ["Go", "Ollama", "Gemini"],
    },
    "tabdepot": {
        "name": "TabDepot", "url": "tabdepot.pages.dev", "tag": "BROWSER EXTENSION",
        "text": "Too many tabs? Every open tab becomes a big card in one clean grid. "
                "Alt+Q, type two letters, Enter. Chrome, Brave and Edge. No account, no tracking.",
        "stack": ["TypeScript", "Chrome APIs"],
    },
}


def wrap_lines(text, font_px, width_px, max_lines):
    per_line = max(10, int(width_px / (font_px * 0.53)))
    lines = textwrap.wrap(text, per_line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,") + "…"
    return lines


def chips(x, y, items, t):
    out = []
    for it in items:
        w = len(it) * 7.4 + 20
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="none" stroke="{t["line"]}"/>'
                   f'<text x="{x + w / 2:.0f}" y="{y + 16}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{esc(it)}</text>')
        x += w + 8
    return "".join(out)


def product_card(key, theme):
    p, t = PRODUCTS[key], THEMES[theme]
    w, h = 560, 230
    body = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>',
            f'<text x="28" y="42" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["accent"]}">{esc(p["tag"])}</text>',
            f'<text x="28" y="82" font-family="{SANS}" font-size="30" font-weight="700" fill="{t["fg"]}">{esc(p["name"])}</text>',
            f'<text x="{w - 28}" y="82" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t["muted"]}">{esc(p["url"])} ↗</text>']
    for i, line in enumerate(wrap_lines(p["text"], 16, w - 56, 3)):
        body.append(f'<text x="28" y="{116 + i * 24}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{esc(line)}</text>')
    body.append(chips(28, h - 44, p["stack"], t))
    return svg(w, h, "\n".join(body), f'{p["name"]}: {p["text"]}')


# ─────────────────────────────── blog cards ───────────────────────────────
def fetch_posts(limit=4):
    with urllib.request.urlopen(urllib.request.Request(RSS, headers={"User-Agent": "profile-builder"}), timeout=30) as r:
        root = ET.fromstring(r.read())
    posts = []
    for it in root.findall("./channel/item"):
        link = it.findtext("link", "").strip()
        if link.rstrip("/").rsplit("/", 1)[-1] in SAMPLE_SLUGS:
            continue
        posts.append({
            "title": it.findtext("title", "").strip(),
            "link": link,
            "text": it.findtext("description", "").strip(),
            "tag": it.findtext("category", "").strip(),
            "date": dt.datetime.strptime(it.findtext("pubDate", "")[:16], "%a, %d %b %Y").strftime("%b %d, %Y"),
        })
    return posts[:limit]


def post_card(p, theme):
    t = THEMES[theme]
    w, h = 1000, 210
    tag = (p["tag"] or "post").upper()
    body = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>',
            f'<rect x="0" y="22" width="4" height="{h - 44}" rx="2" fill="{t["accent"]}"/>',
            f'<text x="36" y="44" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["accent"]}">{esc(tag)}</text>',
            f'<text x="{w - 36}" y="44" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t["faint"]}">{esc(p["date"])}</text>']
    title = wrap_lines(p["title"], 28, w - 72, 2)
    y = 86
    for line in title:
        body.append(f'<text x="36" y="{y}" font-family="{SANS}" font-size="28" font-weight="700" fill="{t["fg"]}">{esc(line)}</text>')
        y += 36
    for line in wrap_lines(p["text"], 17, w - 120, 2):
        body.append(f'<text x="36" y="{y + 8}" font-family="{SANS}" font-size="17" fill="{t["muted"]}">{esc(line)}</text>')
        y += 25
    body.append(f'<text x="{w - 36}" y="{h - 26}" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["fg"]}">Read →</text>')
    return svg(w, h, "\n".join(body), f'{p["title"]}. {p["text"]}')


# ─────────────────────────────── contributions ───────────────────────────────
def fetch_contributions():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set (use --mock for a local preview)")

    def q(query, variables=None):
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query, "variables": variables or {}}).encode(),
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-builder"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.load(r)
        if body.get("errors"):
            sys.exit(f"GitHub API error: {body['errors']}")
        return body["data"]["user"]

    years = sorted(q('query($l:String!){user(login:$l){contributionsCollection{contributionYears}}}', {"l": LOGIN})
                   ["contributionsCollection"]["contributionYears"])
    parts = [f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
             '{ contributionCalendar { weeks { contributionDays { date contributionCount } } } }' for y in years]
    u = q('query($l:String!){user(login:$l){' + " ".join(parts) + '}}', {"l": LOGIN})
    today = dt.date.today().isoformat()
    days = {}
    for y in years:
        for w in u[f"y{y}"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                if d["date"][:4] == str(y) and d["date"] <= today:
                    days[d["date"]] = d["contributionCount"]
    return days


def mock_contributions():
    rnd = random.Random(7)
    start, today = dt.date(2021, 10, 16), dt.date.today()
    days, d = {}, start
    while d <= today:
        busy = 0.15 + 0.55 * (d.year - 2021) / 5
        days[d.isoformat()] = rnd.choice([1, 2, 3, 5, 8, 13]) if rnd.random() < busy else 0
        d += dt.timedelta(days=1)
    return days


def levels_for(values):
    """GitHub-style 0..4 levels from quartiles of the non-zero values."""
    nz = sorted(v for v in values if v > 0)
    if not nz:
        return lambda v: 0
    qs = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)]
    return lambda v: 0 if v <= 0 else 1 + sum(v > q for q in qs)


def streaks(series):
    """series: counts in date order up to today."""
    longest = run = 0
    for c in series:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    for i in range(len(series) - 1, -1, -1):
        if series[i]:
            current += 1
        elif i != len(series) - 1:   # an empty today doesn't break the streak yet
            break
    return current, longest


def iso_chart(grid, theme, u, v, max_h, row_labels=None, col_labels=None, stats=(), title=""):
    """grid: {(col,row): value}. Draws each cell as a 3D brick in an isometric-ish projection.
    u = screen step for +1 column, v = screen step for +1 row."""
    t = THEMES[theme]
    vals = list(grid.values())
    level = levels_for(vals)
    vmax = max(vals) if vals and max(vals) > 0 else 1
    k = 0.8                                   # footprint of a brick inside its cell
    fu, fv = (u[0] * k, u[1] * k), (v[0] * k, v[1] * k)

    def height(val):
        return 2.0 if val <= 0 else 4 + (max_h - 4) * math.sqrt(val / vmax)

    # bounds, to place the drawing inside the canvas
    pts = []
    for (c, r) in grid:
        bx, by = c * u[0] + r * v[0], c * u[1] + r * v[1]
        hh = height(grid[(c, r)])
        pts += [(bx, by - hh), (bx + fu[0], by + fu[1] - hh), (bx + fu[0] + fv[0], by + fu[1] + fv[1]), (bx + fv[0], by + fv[1])]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    left_pad = 70 if row_labels else 16
    top_pad = 70 if stats else 16
    ox, oy = left_pad - minx, top_pad - miny
    W, H = maxx - minx + left_pad + 24, maxy - miny + top_pad + (34 if col_labels else 16)

    out = []
    if title:
        out.append(f'<text x="16" y="24" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["faint"]}">{esc(title)}</text>')
    sx = 16
    for big, small in stats:
        out.append(f'<text x="{sx}" y="54" font-family="{SANS}" font-size="22" font-weight="700" fill="{t["fg"]}">{esc(str(big))}'
                   f'<tspan font-size="13" font-weight="400" fill="{t["muted"]}" dx="6">{esc(small)}</tspan></text>')
        sx += len(str(big)) * 13 + len(small) * 7 + 44

    for (c, r) in sorted(grid, key=lambda p: (p[0] * u[1] + p[1] * v[1], p[0] * u[0] + p[1] * v[0])):
        val = grid[(c, r)]
        col = t["levels"][level(val)]
        hgt = height(val)
        bx, by = ox + c * u[0] + r * v[0], oy + c * u[1] + r * v[1]
        P0, P1 = (bx, by), (bx + fu[0], by + fu[1])
        P2, P3 = (bx + fu[0] + fv[0], by + fu[1] + fv[1]), (bx + fv[0], by + fv[1])
        up = lambda p: (p[0], p[1] - hgt)
        out.append(poly([P1, P2, up(P2), up(P1)], shade(col, 0.62)))     # right face
        out.append(poly([P3, P2, up(P2), up(P3)], shade(col, 0.8)))      # front face
        out.append(poly([up(P0), up(P1), up(P2), up(P3)], col))          # top
    if row_labels:
        for r, lab in row_labels.items():
            x, y = left_pad - 14, oy + r * v[1] + fv[1] / 2 + 4      # one label column, clear of the bricks
            out.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["faint"]}">{esc(lab)}</text>')
    if col_labels:
        rmax = max(r for _, r in grid)
        for c, lab in col_labels.items():
            x, y = ox + c * u[0] + (rmax + 1) * v[0], oy + c * u[1] + (rmax + 1) * v[1] + 16
            out.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{MONO}" font-size="11" fill="{t["faint"]}">{esc(lab)}</text>')
    # legend
    lx = W - 24 - 5 * 14 - 70
    out.append(f'<text x="{lx}" y="24" font-family="{MONO}" font-size="11" fill="{t["faint"]}">less</text>')
    for i, c in enumerate(t["levels"]):
        out.append(f'<rect x="{lx + 34 + i * 14}" y="14" width="11" height="11" rx="2" fill="{c}"/>')
    out.append(f'<text x="{lx + 34 + 5 * 14 + 4}" y="24" font-family="{MONO}" font-size="11" fill="{t["faint"]}">more</text>')
    return svg(W, H, "\n".join(out), title or "contributions")


def week_index(d: dt.date):
    jan1 = dt.date(d.year, 1, 1)
    start = jan1 - dt.timedelta(days=(jan1.weekday() + 1) % 7)   # Sunday on or before Jan 1
    return (d - start).days // 7


def charts(days, theme):
    dates = sorted(days)
    first, last = dt.date.fromisoformat(dates[0]), dt.date.fromisoformat(dates[-1])
    series = [days[d] for d in dates]
    total = sum(series)
    _, longest = streaks(series)

    # all years: one row per year, one brick per week (weekly total)
    years = list(range(first.year, last.year + 1))
    grid = {}
    for y in years:
        d = dt.date(y, 1, 1)
        while d.year == y and d <= last:
            key = (week_index(d), years.index(y))
            grid[key] = grid.get(key, 0) + days.get(d.isoformat(), 0)
            d += dt.timedelta(days=1)
    per_year = {y: sum(v for k, v in days.items() if k.startswith(str(y))) for y in years}
    best_year = max(per_year, key=per_year.get)
    all_svg = iso_chart(
        grid, theme, u=(15, 2.2), v=(-7, 26), max_h=64,
        row_labels={i: str(y) for i, y in enumerate(years)},
        stats=[(f"{total:,}", "contributions"), (len(years), "years"), (best_year, f"best year · {per_year[best_year]:,}"),
               (longest, "day longest streak")],
        title=f"ALL YEARS  ·  {years[0]}–{years[-1]}  ·  ONE BRICK PER WEEK")

    # this year: classic calendar, one brick per day
    y = last.year
    ydays = [d for d in dates if d.startswith(str(y))]
    yseries = [days[d] for d in ydays]
    cur, ylong = streaks(yseries)
    grid_y = {}
    for d in ydays:
        dd = dt.date.fromisoformat(d)
        grid_y[(week_index(dd), (dd.weekday() + 1) % 7)] = days[d]
    months = {}
    for m in range(1, 13):
        md = dt.date(y, m, 1)
        if md <= last:
            months[week_index(md)] = md.strftime("%b")
    best_day = max(ydays, key=lambda d: days[d]) if ydays else None
    year_svg = iso_chart(
        grid_y, theme, u=(15, 3.4), v=(-6.5, 8.2), max_h=46,
        col_labels=months,
        stats=[(f"{sum(yseries):,}", f"contributions in {y}"), (cur, "day current streak"), (ylong, "day longest streak"),
               (days[best_day] if best_day else 0, "on the best day")],
        title=f"{y}  ·  ONE BRICK PER DAY")
    return all_svg, year_svg, total


# ─────────────────────────────── README blocks ───────────────────────────────
QUOTES = [
    ("Talk is cheap. Show me the code.", "Linus Torvalds", "Linux kernel mailing list, 2000"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.",
     "Harold Abelson", "Structure and Interpretation of Computer Programs, 1985"),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra", "EWD498, 1975"),
    ("Any fool can write code that a computer can understand. Good programmers write code that humans can understand.",
     "Martin Fowler", "Refactoring, 1999"),
    ("Clear is better than clever.", "Rob Pike", "Go Proverbs, 2015"),
    ("Don't communicate by sharing memory, share memory by communicating.", "Rob Pike", "Go Proverbs, 2015"),
    ("Data dominates. If you've chosen the right data structures and organized things well, the algorithms will almost always be self-evident.",
     "Rob Pike", "Notes on Programming in C, 1989"),
    ("Bad programmers worry about the code. Good programmers worry about data structures and their relationships.",
     "Linus Torvalds", "2006"),
    ("Debugging is twice as hard as writing the code in the first place. Therefore, if you write the code as cleverly as possible, you are, by definition, not smart enough to debug it.",
     "Brian Kernighan", ""),
    ("Controlling complexity is the essence of computer programming.", "Brian Kernighan", "Software Tools, 1976"),
    ("We should forget about small efficiencies, say about 97% of the time: premature optimization is the root of all evil.",
     "Donald Knuth", "Structured Programming with go to Statements, 1974"),
    ("Make it work, make it right, make it fast.", "Kent Beck", ""),
    ("A language that doesn't affect the way you think about programming is not worth knowing.",
     "Alan Perlis", "Epigrams on Programming, 1982"),
    ("There are only two hard things in Computer Science: cache invalidation and naming things.", "Phil Karlton", ""),
    ("A distributed system is one in which the failure of a computer you didn't even know existed can render your own computer unusable.",
     "Leslie Lamport", "1987"),
    ("Everything fails, all the time.", "Werner Vogels", "CTO, Amazon"),
    ("Adding manpower to a late software project makes it later.", "Fred Brooks", "The Mythical Man-Month, 1975"),
    ("The most dangerous phrase in the language is: we've always done it this way.", "Grace Hopper", ""),
]


def replace_block(name: str, block: str) -> bool:
    path = os.path.join(ROOT, "README.md")
    readme = open(path, encoding="utf-8").read()
    new = re.sub(rf"(<!-- {name}:START -->\n).*?(<!-- {name}:END -->)", lambda m: m.group(1) + block + m.group(2), readme, flags=re.S)
    if new != readme:
        open(path, "w", encoding="utf-8").write(new)
    return new != readme


def update_quote(today=None):
    today = today or dt.date.today()
    text, who, src = random.Random(today.toordinal()).choice(QUOTES)   # a different one each day
    block = (f'<p align="center"><i>“{esc(text)}”</i><br>'
             f'<sub>— {esc(who)}{", " + esc(src) if src else ""}</sub></p>\n')
    changed = replace_block("QUOTE", block)
    print(f"quote: {who}{' (README updated)' if changed else ''}")


def picture(name, alt, width="100%", href=None):
    base = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/output/{name}"
    pic = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg">'
           f'<img src="{base}-light.svg" alt="{esc(alt)}" width="{width}"></picture>')
    return f'<a href="{href}">{pic}</a>' if href else pic


def update_writing(posts):
    if posts:
        cards = "\n\n".join(picture(f"post-{i + 1}", p["title"], href=p["link"]) for i, p in enumerate(posts))
        block = f"## Writing\n\n{cards}\n\n<sub><a href=\"https://rugved.pages.dev/blog\">All posts →</a></sub>\n"
    else:
        block = ""
    changed = replace_block("WRITING", block)
    print(f"writing: {len(posts)} post(s){' (README updated)' if changed else ''}")


# ─────────────────────────────── main ───────────────────────────────
def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "assets":
        os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
        for th in THEMES:
            open(os.path.join(ROOT, f"assets/name-{th}.svg"), "w").write(name_bricks(th))
            for key in PRODUCTS:
                open(os.path.join(ROOT, f"assets/{key}-{th}.svg"), "w").write(product_card(key, th))
        print("assets: name + product cards written to assets/")
    elif cmd == "build":
        days = mock_contributions() if "--mock" in sys.argv else fetch_contributions()
        posts = fetch_posts()
        dist = os.path.join(ROOT, "dist")
        os.makedirs(dist, exist_ok=True)
        for th in THEMES:
            all_svg, year_svg, total = charts(days, th)
            open(os.path.join(dist, f"contrib-all-{th}.svg"), "w").write(all_svg)
            open(os.path.join(dist, f"contrib-year-{th}.svg"), "w").write(year_svg)
            for i, p in enumerate(posts):
                open(os.path.join(dist, f"post-{i + 1}-{th}.svg"), "w").write(post_card(p, th))
        print(f"contributions: {total} over {len(days)} days")
        update_writing(posts)
        update_quote()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
