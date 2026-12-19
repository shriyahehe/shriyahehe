#!/usr/bin/env python3
import html
import os
from io import BytesIO

import requests
from PIL import Image, ImageOps

USER = "shriyahehe"
YEAR = 2026
TOKEN = os.environ["GITHUB_TOKEN"]
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    name login avatarUrl
    contributionsCollection(from:$from,to:$to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false) {
      nodes { languages(first:10, orderBy:{field:SIZE,direction:DESC}) {
        edges { size node { name color } }
      } }
    }
  }
}
"""
response = requests.post(
    "https://api.github.com/graphql",
    headers=HEADERS,
    json={"query": QUERY, "variables": {
        "login": USER,
        "from": f"{YEAR}-01-01T00:00:00Z",
        "to": f"{YEAR}-12-31T23:59:59Z",
    }},
    timeout=30,
)
response.raise_for_status()
payload = response.json()
if payload.get("errors"):
    raise RuntimeError(payload["errors"])

user = payload["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
days = [
    day
    for week in calendar["weeks"]
    for day in week["contributionDays"]
    if day["date"].startswith(str(YEAR))
]
counts = [day["contributionCount"] for day in days]
active_days = sum(count > 0 for count in counts)
longest_streak = streak = 0
for count in counts:
    streak = streak + 1 if count else 0
    longest_streak = max(longest_streak, streak)
total = calendar["totalContributions"]

language_sizes = {}
language_colors = {}
for repository in user["repositories"]["nodes"]:
    for edge in repository["languages"]["edges"]:
        name = edge["node"]["name"]
        language_sizes[name] = language_sizes.get(name, 0) + edge["size"]
        language_colors[name] = edge["node"].get("color") or "#42c5e8"
languages = sorted(language_sizes.items(), key=lambda item: item[1], reverse=True)[:5]
language_total = sum(size for _, size in languages) or 1

W, H = 900, 650
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    '<rect width="900" height="650" rx="14" fill="#0d1117"/>',
    '<rect x="1" y="1" width="898" height="648" rx="13" fill="none" stroke="#263746"/>',
    '<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.muted{fill:#8996a3}.bright{fill:#e6edf3}.cyan{fill:#55c2d1}.gold{fill:#e3b65b}.line{stroke:#263746;stroke-width:1}</style>',
    '<text x="32" y="37" class="muted" font-size="11" letter-spacing="2.5">SHRIYA SHARMA  /  GITHUB PROFILE</text>',
    '<line x1="32" y1="55" x2="868" y2="55" class="line"/>',
    '<text x="32" y="83" class="muted" font-size="10" letter-spacing="2">SYSTEMS / COMPUTE</text>',
    '<rect x="48" y="112" width="310" height="350" rx="8" fill="#0a1018" stroke="#263746"/>',
    '<path d="M70 145 H130 V185 H180 V145 H235 V205 H320 M70 225 H115 V265 H175 V225 H230 V285 H320 M70 325 H130 V365 H205 V325 H260 V405 H320" fill="none" stroke="#2e7f91" stroke-width="1.5" opacity=".9"/>',
    '<path d="M90 145 V185 M145 185 V225 M205 145 V185 M280 205 V245 M90 265 V325 M160 265 V305 M230 285 V325 M290 365 V405" fill="none" stroke="#55c2d1" stroke-width="1.2" opacity=".65"/>',
    '<g fill="#0d1117" stroke="#55c2d1" stroke-width="2">',
    '<circle cx="70" cy="145" r="5"/><circle cx="130" cy="185" r="5"/><circle cx="180" cy="145" r="5"/><circle cx="235" cy="205" r="5"/><circle cx="320" cy="205" r="5"/>',
    '<circle cx="70" cy="225" r="5"/><circle cx="115" cy="265" r="5"/><circle cx="175" cy="225" r="5"/><circle cx="230" cy="285" r="5"/><circle cx="320" cy="285" r="5"/>',
    '<circle cx="70" cy="325" r="5"/><circle cx="130" cy="365" r="5"/><circle cx="205" cy="325" r="5"/><circle cx="260" cy="405" r="5"/><circle cx="320" cy="405" r="5"/>',
    '</g>',
    '<g fill="#e3b65b"><rect x="87" y="174" width="5" height="5"/><rect x="202" y="244" width="5" height="5"/><rect x="282" y="324" width="5" height="5"/></g>',
    '<rect x="72" y="430" width="262" height="18" rx="3" fill="#111c27"/>',
    '<circle cx="84" cy="439" r="3" fill="#55c2d1"/><circle cx="96" cy="439" r="3" fill="#e3b65b"/><circle cx="108" cy="439" r="3" fill="#8996a3"/>',
    '<path d="M124 439 H184 M194 439 H234 M244 439 H314" stroke="#456071" stroke-width="2" stroke-linecap="round"/>',
    '<g fill="none" stroke="#314454" stroke-width="1">',
    '<path d="M38 112 H58 M38 112 V132 M348 112 H368 V132 M38 462 H58 M348 462 H368 V442"/>',
    '<path d="M48 195 H62 M344 195 H358 M48 295 H62 M344 295 H358"/>',
    '</g>',
    '<text x="52" y="490" class="muted" font-size="9" letter-spacing="1.5">NETWORK / LOGIC / EXECUTION</text>',

out += [
    '<line x1="405" y1="78" x2="405" y2="535" class="line"/>',
    '<text x="440" y="105" class="bright" font-size="27" font-weight="700">shriyahehe</text>',
    '<text x="440" y="132" class="cyan" font-size="13">SOFTWARE ENGINEERING  /  AI·ML</text>',
    '<text x="440" y="153" class="cyan" font-size="13">BIOINFORMATICS</text>',
    '<text x="440" y="193" class="muted" font-size="11" letter-spacing="1.5">PROFILE</text>',
    '<text x="440" y="220" class="bright" font-size="13">B.Tech Bioinformatics · JUIT Solan, India</text>',
    '<text x="440" y="246" class="bright" font-size="13">Building research-driven software and AI tools.</text>',
    '<text x="440" y="272" class="bright" font-size="13">Interested in scientific computing and backend systems.</text>',
    '<text x="440" y="316" class="muted" font-size="11" letter-spacing="1.5">CURRENT WORK</text>',
    '<text x="440" y="343" class="gold" font-size="13">BioQuery</text>',
    '<text x="515" y="343" class="muted" font-size="12">AI-assisted bioinformatics research</text>',
    '<text x="440" y="369" class="gold" font-size="13">NeuroSense</text>',
    '<text x="535" y="369" class="muted" font-size="12">EEG analysis and explainability</text>',
    '<text x="440" y="395" class="gold" font-size="13">Dear, Future.</text>',
    '<text x="545" y="395" class="muted" font-size="12">Digital time-capsule platform</text>',
    '<text x="440" y="439" class="muted" font-size="11" letter-spacing="1.5">ENGINEERING STACK</text>',
    '<text x="440" y="466" class="bright" font-size="12">Python · FastAPI · Django · PostgreSQL</text>',
    '<text x="440" y="490" class="bright" font-size="12">React · Next.js · TypeScript · Git</text>',
    '<line x1="32" y1="535" x2="868" y2="535" class="line"/>',
    '<text x="32" y="565" class="muted" font-size="10" letter-spacing="1.8">2026 GITHUB ACTIVITY</text>',
    f'<text x="32" y="613" class="bright" font-size="36" font-weight="700">{total:,}</text>',
    '<text x="32" y="632" class="muted" font-size="10">CONTRIBUTIONS</text>',
    f'<text x="205" y="613" class="bright" font-size="30" font-weight="700">{active_days}</text>',
    '<text x="205" y="632" class="muted" font-size="10">ACTIVE DAYS</text>',
    f'<text x="365" y="613" class="bright" font-size="30" font-weight="700">{longest_streak}</text>',
    '<text x="365" y="632" class="muted" font-size="10">LONGEST STREAK</text>',
    '<text x="530" y="565" class="muted" font-size="10" letter-spacing="1.8">LANGUAGES</text>',
]
bar_x, bar_y, bar_width = 530, 585, 338
cursor = bar_x
for name, size in languages:
    segment = bar_width * size / language_total
    color = language_colors[name]
    out.append(
        f'<rect x="{cursor:.1f}" y="{bar_y}" width="{segment:.1f}" height="9" fill="{color}"/>'
    )
    cursor += segment
for index, (name, size) in enumerate(languages[:4]):
    y = 613 + index * 10
    pct = size / language_total * 100
    out.append(
        f'<text x="530" y="{y}" class="muted" font-size="9">{html.escape(name)}  {pct:.1f}%</text>'
    )
out.append("</svg>")

os.makedirs("assets", exist_ok=True)
with open("assets/profile-dashboard.svg", "w", encoding="utf-8") as file:
    file.write("\n".join(out))
print(
    f"Generated profile dashboard: {total} contributions, "
    f"{active_days} active days, {longest_streak}-day longest streak."
)
