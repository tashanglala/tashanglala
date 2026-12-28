#!/usr/bin/env python3
"""Builds assets/city.svg: one building per week of the last 12 months.

Usage (in GitHub Actions): GITHUB_TOKEN and GH_LOGIN are set by the workflow.
Local test without network: python3 scripts/generate_city.py --sample
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date

P, PL, C, W, M, BG = "#F48FB1", "#F9D3DF", "#5AD0FF", "#E6EDF3", "#9AA4B2", "#070B12"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "city.svg")

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "contribution-city"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GitHub API error: {data['errors']}")
    user = data["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks, firsts, active = [], [], 0
    for wk in cal["weeks"][-52:]:
        days = wk["contributionDays"]
        weeks.append(sum(d["contributionCount"] for d in days))
        firsts.append(days[0]["date"])
        active += sum(1 for d in days if d["contributionCount"] > 0)
    return {"weeks": weeks, "firsts": firsts, "total": cal["totalContributions"], "active": active, "repos": user["repositories"]["totalCount"]}


def sample():
    rnd = random.Random(21)
    weeks = [rnd.choices([0, 1, 2, 3, 5, 8], [34, 22, 16, 12, 10, 6])[0] for _ in range(52)]
    firsts = [f"2026-{1 + (i * 12) // 52:02d}-01" for i in range(52)]
    return {"weeks": weeks, "firsts": firsts, "total": sum(weeks), "active": sum(1 for w in weeks if w), "repos": 5}


def build(d):
    w, h, base = 900, 310, 258
    rnd = random.Random(7)
    b = []
    for i in range(30):
        b.append(f'<circle class="tw" cx="{rnd.randint(8, 892)}" cy="{rnd.randint(8, 110)}" r="1.2" fill="{PL}" style="animation-delay:-{rnd.random() * 3:.2f}s"/>')
    b.append(f'<text class="mono" x="26" y="38" font-size="12" letter-spacing="3" fill="{M}">CONTRIBUTION CITY</text>')
    b.append(f'<text class="mono" x="874" y="38" text-anchor="end" font-size="11" letter-spacing="2" fill="#5a6577">UPDATED {date.today().strftime("%d %b %Y").upper()}</text>')
    b.append(f'<text class="mono" x="26" y="64" font-size="15" fill="{W}"><tspan fill="{P}" font-weight="700">{d["total"]}</tspan> contributions · '
             f'<tspan fill="{C}" font-weight="700">{d["active"]}</tspan> active days · <tspan fill="{PL}" font-weight="700">{d["repos"]}</tspan> public repos</text>')
    for i, c in enumerate(d["weeks"]):
        x = 10 + i * 17.0
        lv = min(c, 9)
        hh = 12 + lv * 16
        col = P if lv >= 5 else (C if lv >= 2 else "#2d4a58")
        g = f'<rect x="{x}" y="{base - hh}" width="14" height="{hh}" rx="1.5" fill="#0f1623" stroke="{col}" stroke-opacity=".8"/>'
        g += f'<rect x="{x}" y="{base - hh}" width="14" height="2.5" fill="{col}" filter="url(#gs)"/>'
        for r in range(min(lv + 1, 9)):
            yy = base - 10 - r * 14
            if yy > base - hh + 6:
                g += (f'<rect x="{x + 3}" y="{yy - 4}" width="3.4" height="4" fill="{PL if (i + r) % 3 else C}" opacity=".85"/>'
                      f'<rect x="{x + 8}" y="{yy - 4}" width="3.4" height="4" fill="{C if (i + r) % 2 else PL}" opacity=".7"/>')
        b.append(f'<g class="rise" style="animation-delay:-{12 - i * 0.06:.2f}s">{g}</g>')
    b.append(f'<rect x="0" y="{base}" width="{w}" height="{h - base}" fill="#06090f"/>')
    b.append(f'<line x1="0" y1="{base + 14}" x2="{w}" y2="{base + 14}" stroke="{P}" stroke-width="3" stroke-dasharray="10 40" class="car1"/>'
             f'<line x1="0" y1="{base + 26}" x2="{w}" y2="{base + 26}" stroke="{C}" stroke-width="3" stroke-dasharray="8 52" class="car2"/>')
    names = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    last = None
    for i, f in enumerate(d["firsts"]):
        mon = int(f[5:7])
        if mon != last and i > 0:
            b.append(f'<text class="mono" x="{10 + i * 17:.0f}" y="{h - 8}" font-size="9" letter-spacing="2" fill="#5a6577">{names[mon - 1]}</text>')
        last = mon
    b.append(f'<g><polygon points="0,0 0,18 5,14 8,21 11,19.5 8,13 14,13" fill="#fff" stroke="#070b12" stroke-width="1.3"/>'
             f'<animateMotion dur="13s" repeatCount="indefinite" path="M-30,96 Q250,40 500,100 T930,70"/></g>')

    defs = f"""<defs>
<filter id="gs" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050810"/><stop offset=".6" stop-color="#0d1020"/><stop offset="1" stop-color="#2a0f2c"/></linearGradient>
<radialGradient id="hz"><stop offset="0" stop-color="{P}" stop-opacity=".45"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient>
</defs>"""
    css = f"""text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}
.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.15}}}}
.rise{{transform-box:fill-box;transform-origin:center bottom;animation:rs 12s ease-in-out infinite}}
@keyframes rs{{0%{{transform:scaleY(.02)}}14%,86%{{transform:scaleY(1)}}100%{{transform:scaleY(.02)}}}}
.car1{{animation:c1 2s linear infinite}}.car2{{animation:c2 3s linear infinite}}
@keyframes c1{{to{{stroke-dashoffset:-50}}}}@keyframes c2{{to{{stroke-dashoffset:60}}}}
@media (prefers-reduced-motion: reduce){{.rise,.car1,.car2,.tw{{animation:none}}}}"""
    body = f'<rect width="{w}" height="{h}" rx="14" fill="url(#sky)"/><ellipse cx="450" cy="{base}" rx="520" ry="70" fill="url(#hz)"/>' + "".join(b)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Contribution city: each week of the last 12 months is a building whose height shows how much I contributed">'
            f'<title>Contribution city</title>{defs}<style>{css}</style>{body}</svg>')


def main():
    if "--sample" in sys.argv:
        data = sample()
    else:
        token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
        if not token or not login:
            raise SystemExit("Set GITHUB_TOKEN and GH_LOGIN, or run with --sample")
        data = fetch(login, token)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(data))
    print(f"wrote {os.path.normpath(OUT)}: {data['total']} contributions, {data['active']} active days, {data['repos']} public repos")


if __name__ == "__main__":
    main()
