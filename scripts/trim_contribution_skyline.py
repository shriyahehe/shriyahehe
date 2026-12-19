#!/usr/bin/env python3
"""Trim zero-contribution tiles before the first active day in the 2026 skyline."""
from datetime import date, timedelta
from pathlib import Path
import re

SVG = Path("profile-3d-contrib/profile-night-green.svg")
YEAR = 2026
source = SVG.read_text(encoding="utf-8")

# SVG attributes close the translate(...) expression before the quote.
# Match each individual day tile, including an optional animateTransform.
pattern = re.compile(
    r'<g transform="translate\([^)]*\)">.*?</g>',
    re.DOTALL,
)
groups = list(pattern.finditer(source))
first_active = next(
    (
        index
        for index, match in enumerate(groups)
        if re.search(r'class="cont-top-[1-4]"', match.group(0))
    ),
    None,
)
if first_active is None:
    raise SystemExit(
        f"No active contribution tile found in {len(groups)} SVG groups; "
        "the generator output format may have changed."
    )

first_date = date(YEAR, 1, 1) + timedelta(days=first_active)
parts = []
cursor = 0
for index, match in enumerate(groups):
    parts.append(source[cursor:match.start()])
    if index >= first_active:
        parts.append(match.group(0))
    cursor = match.end()
parts.append(source[cursor:])

updated = "".join(parts)
updated = re.sub(
    rf"{YEAR}-01-01\s*/\s*{YEAR}-12-31",
    f"{first_date.isoformat()} / {YEAR}-12-31",
    updated,
)
SVG.write_text(updated, encoding="utf-8")
print(
    f"Trimmed {first_active} zero-contribution tiles; "
    f"calendar starts {first_date}."
)
