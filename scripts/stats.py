"""Live stats panel. In GitHub Actions it queries the API; `--seed` draws the starter numbers."""
import datetime as dt, json, os, sys, urllib.request
from theme import *

def gql(q, **v):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": v}).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors"): sys.exit(f"GitHub API error: {d['errors']}")
    return d["data"]["user"]

def fetch(login):
    u = gql("""query($l:String!){user(login:$l){createdAt
      contributionsCollection{contributionYears contributionCalendar{weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{primaryLanguage{name}}}
      all:repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}}}""", l=login)
    cc = u["contributionsCollection"]
    parts = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{totalCommitContributions contributionCalendar{{totalContributions}}}}' for y in cc["contributionYears"])
    years = gql(f"query($l:String!){{user(login:$l){{login {parts}}}}}", l=login)
    years.pop("login")
    months, langs = {}, {}
    for w in cc["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
    for n in u["repositories"]["nodes"]:
        if n["primaryLanguage"]: langs[n["primaryLanguage"]["name"]] = langs.get(n["primaryLanguage"]["name"], 0) + 1
    return dict(contributions=sum(y["contributionCalendar"]["totalContributions"] for y in years.values()),
        commits=sum(y["totalCommitContributions"] for y in years.values()), repos=u["all"]["totalCount"],
        years=dt.date.today().year - int(u["createdAt"][:4]), months=sorted(months.items())[-12:], langs=langs)

# Taken from the summary cards that were in this repo on 2026-12-23; the Action overwrites them.
SEED = dict(contributions=611, commits=272, repos=16, years=10, langs={"TypeScript": 5, "Python": 3, "Java": 2, "JavaScript": 2, "CSS": 1},
    months=list(zip([f"2026-{m:02}" for m in range(1, 13)], [0, 0, 45, 68, 25, 2, 10, 13, 63, 21, 7, 12])))

def draw(s):
    b = f'<g transform="translate(0,2)">{cut(1,20,878,376,24,PANEL,"#2A3A66")}{head("STREET CRED","SYNCED DAILY")}'
    for i, (n, l, col) in enumerate([(s["contributions"], "CONTRIBUTIONS", Y), (s["commits"], "COMMITS", C), (s["repos"], "PUBLIC REPOS", M), (s["years"], "YEARS ON GITHUB", G)]):
        x = 24 + i * 211
        b += cut(x, 60, 199, 96, 14, "#060913") + txt(x + 18, 112, f"{n:,}", 48, col, "d") + txt(x + 18, 140, l, 17, DIM)
    b += txt(24, 192, "ACTIVITY, LAST 12 MONTHS", 17, C) + f'<path d="M24,354H530" stroke="#33477A"/>'
    ms, top = s["months"], max([v for _, v in s["months"]] + [1])
    for i, (m, v) in enumerate(ms):
        x, h = 30 + i * 42, round(118 * v / top)
        hot = v == top
        if v: b += f'<path d="M{x},354V{354-h}h{30-min(6,h)}l{min(6,h)},{min(6,h)}V354z" fill="{Y if hot else "#3E5FA8"}" class="bar" style="animation-delay:{i*.06:.2f}s"/>' + txt(x + 15, 346 - h, v, 16, Y if hot else TXT, "t", 'text-anchor="middle"')
        b += txt(x + 15, 374, "JFMAMJJASOND"[int(m[5:]) - 1], 16, DIM, "t", 'text-anchor="middle"')
    b += txt(570, 192, "REPOS BY LANGUAGE", 17, C)
    ls = sorted(s["langs"].items(), key=lambda t: -t[1])[:5]
    for i, (l, n) in enumerate(ls):
        y = 210 + i * 34; cells = 10; on = max(1, round(cells * n / ls[0][1]))
        b += txt(570, y + 17, l[:12], 18, TXT, "d")
        b += "".join(f'<path d="M{690+k*14},{y+2}h9l-3,18h-9z" fill="{[Y,C,M,G,"#B388FF"][i] if k < on else "#18223F"}"/>' for k in range(cells)) + txt(852, y + 17, n, 18, TXT, "t", 'text-anchor="end"')
    save("stats.svg", 880, 400, b + "</g>", title=f"{s['contributions']} contributions, {s['commits']} commits, {s['repos']} public repos, {s['years']} years on GitHub",
         css="@keyframes up{from{transform:scaleY(0)}to{transform:none}}.bar{transform-box:fill-box;transform-origin:bottom;animation:up .7s cubic-bezier(.22,1,.36,1) backwards}")

if __name__ == "__main__":
    draw(SEED if "--seed" in sys.argv else fetch(os.environ["GITHUB_USER"]))
