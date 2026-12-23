"""Render the latest 30 days of GitHub contributions as a standalone SVG."""
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

query = """
query {
  user(login: "developer-joon") {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""
response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
calendar = json.loads(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [day for week in calendar["weeks"] for day in week["contributionDays"]][-30:]
dates = [date.fromisoformat(day["date"]) for day in days]
values = [day["contributionCount"] for day in days]
if len(days) != 30 or any(b - a != timedelta(days=1) for a, b in zip(dates, dates[1:])):
    raise ValueError("Incomplete contribution calendar")

step = max(1, (max(values) + 19) // 20) * 5
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 278" width="960" height="278">
<title>developer-joon · Daily GitHub contributions</title>
<defs><linearGradient id="fill" x2="0" y2="1">
<stop stop-color="#4fc3f7" stop-opacity=".35"/>
<stop offset="1" stop-color="#4fc3f7" stop-opacity=".02"/>
</linearGradient></defs>
<rect width="960" height="278" rx="12" fill="#0d1117"/>
<g font-family="Arial, sans-serif" font-size="13" fill="#a5b4c5">''',
       f'<text x="28" y="35" font-size="19" font-weight="bold" fill="#4fc3f7">{sum(values):,} contributions in the last 30 days</text>',
       f'<text x="930" y="35" text-anchor="end">{dates[0]} – {dates[-1]}</text>']
for i in range(5):
    y = 228 - i * 41
    svg.append(f'<path d="M60 {y}H930" stroke="#27323e"/>')
    svg.append(f'<text x="48" y="{y+5}" text-anchor="end">{step*i}</text>')

points = [(60 + i * 30, round(228 - v * 41 / step, 2)) for i, v in enumerate(values)]
line = "M" + " L".join(f"{x} {y}" for x, y in points)
svg.append(f'<path d="{line} V228 H60 Z" fill="url(#fill)"/>')
svg.append(f'<path d="{line}" fill="none" stroke="#4fc3f7" stroke-width="3" stroke-linejoin="round"/>')
for i, (x, y) in enumerate(points):
    svg.append(f'<circle cx="{x}" cy="{y}" r="3.4" fill="white"><title>{dates[i]} · {values[i]}</title></circle>')
    if i % 5 == 0 or i == 29:
        svg.append(f'<text x="{x}" y="257" text-anchor="middle">{dates[i]:%m/%d}</text>')
svg.append("</g></svg>")
Path("assets/activity.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
