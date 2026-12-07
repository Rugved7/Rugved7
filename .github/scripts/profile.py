#!/usr/bin/env python3
"""Builds the generated parts of the GitHub profile. Standard library only.

  python3 .github/scripts/profile.py header          # assets/header-{dark,light}.svg (run when the header text changes)
  python3 .github/scripts/profile.py build           # README "Writing" section from RSS + dist/stats-{dark,light}.svg
  python3 .github/scripts/profile.py build --mock    # same, with sample numbers (local preview, no token needed)

`build` needs GITHUB_TOKEN in the environment (the Actions token is enough).
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

LOGIN = "Rugved7"
RSS = "https://rugved-batcave.vercel.app/rss.xml"
# Placeholder posts that shipped with the site template; never listed on the profile.
SAMPLE_SLUGS = {"connection-pool-lying", "zero-downtime-deploys", "rate-limiting-token-bucket"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
BAT = ("M100 31 L103 31 L108 10 L112 33 Q138 38 160 24 Q178 13 199 9 Q186 24 182 50 Q170 32 156 52 "
       "Q142 40 130 66 Q112 58 100 92 Q88 58 70 66 Q58 40 44 52 Q30 32 18 50 Q14 24 1 9 Q22 13 40 24 "
       "Q62 38 88 33 L92 10 L97 31 Z")

# GitHub's own palette, so the generated images sit naturally on the page in both modes.
THEMES = {
    "dark":  {"fg": "#e6edf3", "muted": "#9198a1", "faint": "#6e7681", "line": "#30363d", "card": "#151b23", "accent": "#e8b84a", "spark": "#e8b84a"},
    "light": {"fg": "#1f2328", "muted": "#59636e", "faint": "#818b98", "line": "#d1d9e0", "card": "#f6f8fa", "accent": "#1f2328", "spark": "#9a6700"},
}
MARKUP = {"HTML", "CSS", "SCSS", "Less", "Jupyter Notebook", "Makefile", "Dockerfile", "Procfile", "Shell"}

esc = lambda s: html.escape(str(s), quote=True)


# ─────────────────────────────── header ───────────────────────────────
def header(theme: str) -> str:
    t = THEMES[theme]
    facts = [
        ("NOW", "Project Engineer, Wipro · at Cisco"),
        ("BUILDING", "TermAI · a Go API gateway"),
        ("FOCUS", "APIs, gateways, distributed systems"),
    ]
    rows = "".join(
        f'<text x="722" y="{92 + i * 46}" font-family="{MONO}" font-size="14" letter-spacing="1.5" fill="{t["faint"]}">{k}</text>'
        f'<text x="840" y="{92 + i * 46}" font-family="{SANS}" font-size="20" fill="{t["fg"]}">{esc(v)}</text>'
        for i, (k, v) in enumerate(facts))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 220" width="1200" height="220" role="img" aria-label="Rugved Agasti, Software Engineer">
<g transform="translate(2 4) scale(.36)"><path d="{BAT}" fill="{t["accent"]}"/></g>
<text x="-2" y="112" font-family="{SANS}" font-size="64" font-weight="700" letter-spacing="-1.5" fill="{t["fg"]}">Rugved Agasti</text>
<text x="0" y="154" font-family="{SANS}" font-size="25" fill="{t["muted"]}">Software Engineer, backend and distributed systems</text>
<text x="1" y="194" font-family="{MONO}" font-size="17" fill="{t["faint"]}">Go · Python · Java   —   Bengaluru, India</text>
<rect x="694" y="64" width="1" height="130" fill="{t["line"]}"/>
{rows}
</svg>
'''


# ─────────────────────────────── data ───────────────────────────────
GRAPHQL = """query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount pushedAt
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def fetch_github() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set (use --mock for a local preview)")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": GRAPHQL, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GitHub API error: {body['errors']}")
    u = body["data"]["user"]
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]

    # languages: only repos pushed in the last 18 months, so the card reflects current work
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=548)
    langs, colors = {}, {}
    for repo in u["repositories"]["nodes"]:
        if dt.datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00")) < cutoff:
            continue
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name in MARKUP:
                continue
            langs[name] = langs.get(name, 0) + e["size"]
            colors[name] = e["node"]["color"] or "#8b949e"
    return {
        "days": days,
        "total": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "langs": langs, "colors": colors,
    }


def mock_github() -> dict:
    import random
    rnd = random.Random(7)
    start = dt.date.today() - dt.timedelta(days=364)
    days = [{"date": (start + dt.timedelta(days=i)).isoformat(),
             "contributionCount": rnd.choice([0, 0, 0, 1, 2, 3, 5, 8]) if i % 7 else 0} for i in range(365)]
    return {"days": days, "total": sum(d["contributionCount"] for d in days), "repos": 59, "stars": 9,
            "langs": {"Go": 52, "Java": 21, "TypeScript": 14, "Python": 8, "JavaScript": 5},
            "colors": {"Go": "#00ADD8", "Java": "#b07219", "TypeScript": "#3178c6", "Python": "#3572A5", "JavaScript": "#f1e05a"}}


def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    for i in range(len(days) - 1, -1, -1):
        if days[i]["contributionCount"]:
            current += 1
        elif i != len(days) - 1:  # today being empty doesn't break the streak yet
            break
    return current, longest


# ─────────────────────────────── stats card ───────────────────────────────
def stats_card(g: dict, theme: str) -> str:
    t = THEMES[theme]
    current, longest = streaks(g["days"])
    numbers = [(g["total"], "contributions, last 12 months"), (current, "day current streak"),
               (longest, "day longest streak"), (g["repos"], "public repositories")]
    nums = "".join(
        f'<text x="{32 + i * 150}" y="82" font-family="{SANS}" font-size="40" font-weight="700" letter-spacing="-0.5" fill="{t["fg"]}">{n:,}</text>'
        f'<text x="{32 + i * 150}" y="108" font-family="{SANS}" font-size="15" fill="{t["muted"]}">{esc(label.split(",")[0] if len(label) > 20 else label)}</text>'
        f'<text x="{32 + i * 150}" y="127" font-family="{SANS}" font-size="15" fill="{t["muted"]}">{esc(label.split(", ")[1]) if ", " in label else ""}</text>'
        for i, (n, label) in enumerate(numbers))

    # weekly activity sparkline (last 52 weeks)
    weeks = [sum(d["contributionCount"] for d in g["days"][i:i + 7]) for i in range(0, len(g["days"]), 7)][-52:]
    peak = max(weeks) or 1
    bw, gap, base, hmax = 9, 2.4, 222, 50
    bars = "".join(
        f'<rect x="{32 + i * (bw + gap):.1f}" y="{base - max(2, w / peak * hmax):.1f}" width="{bw}" height="{max(2, w / peak * hmax):.1f}" rx="1.5" '
        f'fill="{t["spark"]}" fill-opacity="{0.25 + 0.75 * (w / peak):.2f}"/>' for i, w in enumerate(weeks))

    # languages: stacked bar + legend
    total = sum(g["langs"].values()) or 1
    top = sorted(g["langs"].items(), key=lambda kv: -kv[1])[:5]
    x0, width, segs, x = 680, 488, "", 680
    for name, size in top:
        w = size / total * width
        segs += f'<rect x="{x:.1f}" y="64" width="{max(w - 2, 1):.1f}" height="12" rx="2" fill="{g["colors"].get(name, "#8b949e")}"/>'
        x += w
    legend = "".join(
        f'<circle cx="{x0 + 7 + (i % 2) * 250}" cy="{112 + (i // 2) * 38}" r="6" fill="{g["colors"].get(n, "#8b949e")}"/>'
        f'<text x="{x0 + 22 + (i % 2) * 250}" y="{118 + (i // 2) * 38}" font-family="{SANS}" font-size="18" fill="{t["fg"]}">{esc(n)}'
        f'<tspan fill="{t["muted"]}">  {s / total * 100:.1f}%</tspan></text>' for i, (n, s) in enumerate(top))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 248" width="1200" height="248" role="img" aria-label="GitHub activity and languages">
<rect x=".5" y=".5" width="1199" height="247" rx="12" fill="{t["card"]}" stroke="{t["line"]}"/>
<text x="32" y="38" font-family="{MONO}" font-size="14" letter-spacing="1.5" fill="{t["faint"]}">ACTIVITY</text>
{nums}
<text x="32" y="158" font-family="{SANS}" font-size="13" fill="{t["faint"]}">weekly contributions, last 52 weeks</text>
{bars}
<rect x="640" y="24" width="1" height="200" fill="{t["line"]}"/>
<text x="680" y="38" font-family="{MONO}" font-size="14" letter-spacing="1.5" fill="{t["faint"]}">LANGUAGES</text>
<text x="1168" y="38" text-anchor="end" font-family="{SANS}" font-size="14" fill="{t["faint"]}">repos active in the last 18 months</text>
{segs}
{legend}
</svg>
'''


# ─────────────────────────────── writing (RSS → README) ───────────────────────────────
def update_writing(limit=5):
    with urllib.request.urlopen(urllib.request.Request(RSS, headers={"User-Agent": "profile-builder"}), timeout=30) as r:
        root = ET.fromstring(r.read())
    items = [it for it in root.findall("./channel/item")
             if it.findtext("link", "").rstrip("/").rsplit("/", 1)[-1] not in SAMPLE_SLUGS][:limit]
    lines = []
    for it in items:
        title = it.findtext("title", "").strip()
        link = it.findtext("link", "").strip()
        when = dt.datetime.strptime(it.findtext("pubDate", "")[:16], "%a, %d %b %Y").strftime("%b %d, %Y")
        lines.append(f"- [{title}]({link}) <sub>· {when}</sub>")
    # the whole section (heading included) only appears once there are real posts
    block = ("### Writing\n\n" + "\n".join(lines) + "\n") if lines else ""
    path = os.path.join(ROOT, "README.md")
    readme = open(path, encoding="utf-8").read()
    new = re.sub(r"(<!-- WRITING:START -->\n).*?(<!-- WRITING:END -->)", lambda m: m.group(1) + block + m.group(2), readme, flags=re.S)
    if new != readme:
        open(path, "w", encoding="utf-8").write(new)
    print(f"writing: {len(lines)} post(s){' (README updated)' if new != readme else ''}")


# ─────────────────────────────── quote of the day ───────────────────────────────
# Each quote is attributed with its source. Rotates daily.
QUOTES = [
    ("A distributed system is one in which the failure of a computer you didn't even know existed can render your own computer unusable.",
     "Leslie Lamport", "email to a DEC SRC bulletin board, 1987"),
    ("Simplicity is prerequisite for reliability.",
     "Edsger W. Dijkstra", "EWD498, 1975"),
    ("Everything fails, all the time.",
     "Werner Vogels", "CTO, Amazon"),
    ("Data dominates. If you've chosen the right data structures and organized things well, the algorithms will almost always be self-evident.",
     "Rob Pike", "Notes on Programming in C, 1989"),
    ("We should forget about small efficiencies, say about 97% of the time: premature optimization is the root of all evil.",
     "Donald Knuth", "Structured Programming with go to Statements, 1974"),
    ("There are only two hard things in Computer Science: cache invalidation and naming things.",
     "Phil Karlton", ""),
    ("All problems in computer science can be solved by another level of indirection.",
     "David Wheeler", ""),
    ("Adding manpower to a late software project makes it later.",
     "Fred Brooks", "The Mythical Man-Month, 1975"),
]


def replace_block(name: str, block: str) -> bool:
    path = os.path.join(ROOT, "README.md")
    readme = open(path, encoding="utf-8").read()
    pat = rf"(<!-- {name}:START -->\n).*?(<!-- {name}:END -->)"
    new = re.sub(pat, lambda m: m.group(1) + block + m.group(2), readme, flags=re.S)
    if new != readme:
        open(path, "w", encoding="utf-8").write(new)
    return new != readme


def update_quote(today=None):
    today = today or dt.date.today()
    text, who, src = QUOTES[today.toordinal() % len(QUOTES)]
    block = f"> *{esc(text)}*\n>\n> <sub>— {who}{', ' + src if src else ''}</sub>\n"
    changed = replace_block("QUOTE", block)
    print(f"quote: {who}{' (README updated)' if changed else ''}")


# ─────────────────────────────── recently shipped ───────────────────────────────
LOW_SIGNAL = re.compile(r"^(initial commit|first commit|update readme|create readme|merge (pull request|branch)|wip\b)", re.I)


def gh(path: str):
    headers = {"User-Agent": "profile-builder", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com{path}", headers=headers), timeout=30) as r:
        return json.load(r)


def month(iso: str) -> str:
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%b %Y")


def update_recent(n_commits=4, n_releases=3):
    errors = 0
    try:
        repos = [r for r in gh(f"/users/{LOGIN}/repos?sort=pushed&per_page=30&type=owner")
                 if not r["fork"] and r["name"] != LOGIN]
    except Exception as e:
        print(f"recent: GitHub API unavailable ({e}); keeping the existing section")
        return

    releases = []
    for r in repos[:12]:
        try:
            for rel in gh(f"/repos/{LOGIN}/{r['name']}/releases?per_page=5"):
                if not rel["prerelease"] and not rel["draft"]:
                    releases.append((rel["published_at"], rel["name"] or f"{r['name']} {rel['tag_name']}", rel["html_url"]))
                    break
        except Exception:
            errors += 1
    releases.sort(reverse=True)

    commits = []
    for r in repos:
        if len(commits) >= n_commits:
            break
        try:
            c = gh(f"/repos/{LOGIN}/{r['name']}/commits?per_page=5")
        except Exception:
            errors += 1
            continue
        for item in c:
            msg = item["commit"]["message"].splitlines()[0].strip()
            if msg and not LOW_SIGNAL.match(msg):
                commits.append((r["name"], r["html_url"], msg, item["commit"]["committer"]["date"], item["html_url"]))
                break

    if errors and (not commits or not releases):
        print(f"recent: {errors} API error(s), results incomplete; keeping the existing section")
        return
    rel_md = "<br><br>".join(f'<a href="{u}">{esc(name)}</a> <sub>· {month(when)}</sub>' for when, name, u in releases[:n_releases]) or "<sub>Nothing tagged yet.</sub>"
    com_md = "<br><br>".join(
        f'<a href="{repo_url}"><b>{esc(repo)}</b></a> <sub>· {month(when)}</sub><br><a href="{c_url}"><sub>{esc(msg[:72])}</sub></a>'
        for repo, repo_url, msg, when, c_url in commits) or "<sub>Nothing yet.</sub>"
    block = (
        '<table><tr>\n'
        f'<td valign="top" width="38%">\n\n**Latest releases**\n\n{rel_md}\n\n</td>\n'
        f'<td valign="top" width="62%">\n\n**Recent commits**\n\n{com_md}\n\n</td>\n'
        '</tr></table>\n'
    )
    changed = replace_block("RECENT", block)
    print(f"recent: {len(releases)} release(s), {len(commits)} commit(s){' (README updated)' if changed else ''}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "header":
        for th in THEMES:
            open(os.path.join(ROOT, f"assets/header-{th}.svg"), "w").write(header(th))
        print("header: assets/header-{dark,light}.svg")
    elif cmd == "build":
        g = mock_github() if "--mock" in sys.argv else fetch_github()
        os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
        for th in THEMES:
            open(os.path.join(ROOT, f"dist/stats-{th}.svg"), "w").write(stats_card(g, th))
        print(f"stats: {g['total']} contributions, {g['repos']} repos, langs: {', '.join(sorted(g['langs'], key=lambda k: -g['langs'][k])[:5])}")
        update_writing()
        update_quote()
        update_recent()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
