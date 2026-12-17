"""Render GitHub's public contribution calendar as a self-contained brick map."""
from datetime import date
from pathlib import Path
import json
import math
import sys

calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [day for week in weeks for day in week["contributionDays"]]
total = sum(day["contributionCount"] for day in days)
if not 360 <= len(days) <= 373 or len(weeks) > 54 or total != calendar["totalContributions"]:
    raise ValueError("Incomplete contribution calendar")
dates = [date.fromisoformat(d["date"]) for d in days]
if (dates[-1] - dates[0]).days + 1 != len(set(dates)) or len(set(dates)) != len(days):
    raise ValueError("Invalid date sequence")

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="207" viewBox="0 0 1080 207">',
       f'<title>{total:,} contributions from {dates[0]} to {dates[-1]}</title>',
       '<rect width="1080" height="207" fill="#0c1526"/>',
       '<text x="44" y="42" font-family="Segoe UI,Arial,sans-serif" font-size="23" font-weight="bold" fill="#f4f6ff">Contribution Map</text>',
       f'<text x="1034" y="40" text-anchor="end" font-family="monospace" font-weight="bold" font-size="15" fill="#89a7cc">{total:,} CONTRIBUTIONS   /   {dates[-1]}</text>',
       '<defs>']
for index, (face, top, side) in enumerate([
    ("#29405b", "#345171", "#182537"), ("#39d6a3", "#52ffc9", "#217f67"),
    ("#39cfee", "#77edff", "#1286af"), ("#ffb735", "#ffdc50", "#aa671e"), ("#ff714f", "#ffad77", "#b74234")]):
    svg.append(f'<g id="cap{index}"><path d="M0 0l6 -4h15l-6 4Z" fill="{top}"/>'
               f'<ellipse cx="10.5" cy="-2" rx="4" ry="1.7" fill="{side}"/>'
               f'<ellipse cx="10.5" cy="-3.4" rx="4" ry="1.7" fill="{face}"/></g>')
    for n in sorted({day["contributionCount"] for day in days}):
        if index != sum(n >= threshold for threshold in (1, 5, 20, 50)):
            continue
        h = 5 + min(39, round(5.5 * math.log2(1 + n)))
        svg.append(f'<g id="b{n}" transform="translate(0 {-h})">'
                   f'<path fill="{side}" d="M15 0l6 -4v{h}l-6 4Z"/>'
                   f'<rect width="15" height="{h}" rx="1" fill="{face}"/>'
                   f'<use href="#cap{index}"/></g>')
svg.append('</defs>')
for row in range(7):
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            if day["weekday"] == row:
                x = 48 + round(col * 936 / (len(weeks) - 1)) + row * 4
                svg.append(f'<use href="#b{day["contributionCount"]}" x="{x}" y="{100 + row*14}"/>')
svg.append('</svg>')
Path("assets/contributions.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


# The city consumes aggregate counts only, without repository identifiers.
summary = {
    "date": dates[-1].isoformat(),
    "total": total,
    "weeks": [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks],
}
Path("assets/city.json").write_text(json.dumps(summary) + "\n", encoding="ascii")
