#!/usr/bin/env python3
import os, requests
from io import BytesIO
from PIL import Image

USER = "shriyahehe"
TOKEN = os.environ["GITHUB_TOKEN"]
YEAR = 2026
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
      nodes { name languages(first:10, orderBy:{field:SIZE,direction:DESC}) {
        edges { size node { name color } }
      } }
    }
  }
}
"""
response = requests.post(
    "https://api.github.com/graphql", headers=HEADERS,
    json={"query": QUERY, "variables": {
        "login": USER, "from": f"{YEAR}-01-01T00:00:00Z",
        "to": f"{YEAR}-12-31T23:59:59Z"
    }}, timeout=30
)
response.raise_for_status()
payload = response.json()
if payload.get("errors"):
    raise RuntimeError(payload["errors"])
user = payload["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
days = [d for w in calendar["weeks"] for d in w["contributionDays"] if d["date"].startswith(str(YEAR))]
counts = [d["contributionCount"] for d in days]
active = [d for d in days if d["contributionCount"] > 0]
longest = current = 0
for day in days:
    if day["contributionCount"]:
        current += 1
        longest = max(longest, current)
    else:
        current = 0
active_days = len(active)
total = calendar["totalContributions"]

language_sizes = {}
language_colors = {}
for repo in user["repositories"]["nodes"]:
    for edge in repo["languages"]["edges"]:
        name = edge["node"]["name"]
        language_sizes[name] = language_sizes.get(name, 0) + edge["size"]
        language_colors[name] = edge["node"].get("color") or "#6b8ca3"
languages = sorted(language_sizes.items(), key=lambda x: x[1], reverse=True)[:5]
lang_total = sum(v for _, v in languages) or 1

avatar = requests.get(user["avatarUrl"], timeout=30)
avatar.raise_for_status()
image = Image.open(BytesIO(avatar.content)).convert("RGB")
# Focus on the head and hair, excluding most of the avatar's decorative border.
w, h = image.size
image = image.crop((int(w*0.12), int(h*0.04), int(w*0.88), int(h*0.76)))
image = image.resize((32, 21), Image.Resampling.LANCZOS)
ramp = "@%#*+=-:. "
ascii_rows = []
for y in range(image.height):
    row = []
    for x in range(image.width):
        r, g, b = image.getpixel((x, y))
        # Keep the warm skin and dark-brown hair from the portrait while
        # suppressing the teal halo, charcoal background, and navy clothing.
        is_portrait = r > b * 1.06 and r > g * 0.88 and r > 38
        if not is_portrait:
            row.append(" ")
            continue
        luminance = 0.2126*r + 0.7152*g + 0.0722*b
        index = min(len(ramp)-1, int(luminance / 256 * len(ramp)))
        row.append(ramp[index])
    ascii_rows.append("".join(row).rstrip())

W,H = 1120,900
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
'<rect width="1120" height="900" rx="18" fill="#0d1117"/>',
'<rect x="1" y="1" width="1118" height="898" rx="17" fill="none" stroke="#263746"/>',
'<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.muted{fill:#8b9aa8}.bright{fill:#e6edf3}.accent{fill:#42c5e8}.line{stroke:#263746;stroke-width:1}</style>',
'<text x="42" y="48" class="muted" font-size="13" letter-spacing="3">GITHUB PROFILE / SHRIYA SHARMA</text>',
'<text x="42" y="105" class="bright" font-size="38" font-weight="700">SHRIYA SHARMA</text>',
'<text x="42" y="140" class="accent" font-size="17">SOFTWARE ENGINEERING  /  AI·ML  /  BIOINFORMATICS</text>',
'<text x="42" y="176" class="muted" font-size="14">B.Tech Bioinformatics · JUIT Solan · India</text>',
'<line x1="42" y1="205" x2="1078" y2="205" class="line"/>',
'<text x="42" y="246" class="muted" font-size="12" letter-spacing="2">AVATAR / ASCII STUDY</text>']
for i,row in enumerate(ascii_rows):
    out.append(f'<text x="42" y="{285+i*12}" fill="#c5d1dc" font-size="10" xml:space="preserve">{row.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")}</text>')
out += [
'<text x="570" y="270" class="muted" font-size="12" letter-spacing="2">2026 CONTRIBUTIONS</text>',
f'<text x="570" y="345" class="bright" font-size="66" font-weight="700">{total:,}</text>',
'<text x="572" y="376" class="muted" font-size="14">contributions this year</text>',
f'<text x="850" y="320" class="bright" font-size="34" font-weight="700">{active_days}</text>',
'<text x="852" y="345" class="muted" font-size="12">ACTIVE DAYS</text>',
f'<text x="850" y="405" class="bright" font-size="34" font-weight="700">{longest}</text>',
'<text x="852" y="430" class="muted" font-size="12">LONGEST STREAK</text>',
'<line x1="570" y1="465" x2="1078" y2="465" class="line"/>',
'<text x="570" y="500" class="muted" font-size="12" letter-spacing="2">CONTRIBUTION ACTIVITY / 2026</text>'
]
# Compact activity sparkline, normalized to the maximum daily count.
plot_x, plot_y, plot_w, plot_h = 570, 525, 508, 100
maximum = max(counts) if counts else 1
points = []
for i,value in enumerate(counts):
    x = plot_x + (i/max(max(1,len(counts)-1),1))*plot_w
    y = plot_y + plot_h - (value/maximum)*(plot_h-8)
    points.append(f"{x:.1f},{y:.1f}")
out.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="#42c5e8" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
out += [
'<line x1="42" y1="660" x2="1078" y2="660" class="line"/>',
'<text x="42" y="700" class="muted" font-size="12" letter-spacing="2">LANGUAGES / PUBLIC REPOSITORIES</text>'
]
for index,(name,size) in enumerate(languages):
    pct=size/lang_total
    y=735+index*30
    out.append(f'<text x="42" y="{y+10}" class="bright" font-size="14">{name}</text>')
    out.append(f'<rect x="220" y="{y}" width="500" height="12" rx="4" fill="#1b2834"/>')
    out.append(f'<rect x="220" y="{y}" width="{500*pct:.1f}" height="12" rx="4" fill="{language_colors[name]}"/>')
    out.append(f'<text x="745" y="{y+10}" class="muted" font-size="13">{pct*100:.1f}%</text>')
out.append('</svg>')
os.makedirs("assets", exist_ok=True)
with open("assets/profile-dashboard.svg","w",encoding="utf-8") as f:
    f.write("\n".join(out))
print(f"Generated dashboard: {total} contributions, {active_days} active days, {longest}-day longest streak.")
