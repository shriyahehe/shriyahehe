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

avatar_response = requests.get(user["avatarUrl"], timeout=30)
avatar_response.raise_for_status()
portrait = Image.open(BytesIO(avatar_response.content)).convert("RGB")
width, height = portrait.size
portrait = portrait.crop((
    int(width * 0.19), int(height * 0.06),
    int(width * 0.81), int(height * 0.82),
))
portrait = ImageOps.grayscale(portrait).resize((43, 34), Image.Resampling.LANCZOS)
ramp = "@%#*+=-:. "
ascii_rows = []
for y in range(portrait.height):
    row = []
    for x in range(portrait.width):
        value = portrait.getpixel((x, y))
        row.append(ramp[min(len(ramp) - 1, value * len(ramp) // 256)])
    ascii_rows.append("".join(row).rstrip())

W, H = 900, 650
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    '<rect width="900" height="650" rx="14" fill="#0d1117"/>',
    '<rect x="1" y="1" width="898" height="648" rx="13" fill="none" stroke="#263746"/>',
    '<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.muted{fill:#8996a3}.bright{fill:#e6edf3}.cyan{fill:#55c2d1}.gold{fill:#e3b65b}.line{stroke:#263746;stroke-width:1}</style>',
    '<text x="32" y="37" class="muted" font-size="11" letter-spacing="2.5">SHRIYA SHARMA  /  GITHUB PROFILE</text>',
    '<line x1="32" y1="55" x2="868" y2="55" class="line"/>',
    '<text x="32" y="83" class="muted" font-size="10" letter-spacing="2">PORTRAIT / ASCII</text>',
]
for index, row in enumerate(ascii_rows):
    escaped = html.escape(row)
    out.append(
        f'<text x="34" y="{112 + index * 13}" fill="#c5d1dc" font-size="11" xml:space="preserve">{escaped}</text>'
    )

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
