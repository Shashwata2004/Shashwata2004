"""Refresh both activity images from the contribution calendar visible when signed out."""

import argparse
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen

LOGIN = "Shashwata2004"
WEEKS = 26
COLORS = ("#293A46", "#2D6063", "#338F88", "#65CABB", "#F1BC76")
ASSETS = Path(__file__).resolve().parents[1] / "assets"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip = None
        self.tooltip_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and {"id", "data-date", "data-level"} <= attrs.keys():
            self.cells[attrs["id"]] = (date.fromisoformat(attrs["data-date"]), int(attrs["data-level"]))
        if tag == "tool-tip" and attrs.get("for") in self.cells:
            self.tooltip = attrs["for"]
            self.tooltip_text.clear()

    def handle_data(self, data):
        if self.tooltip is not None:
            self.tooltip_text.append(data)

    def handle_endtag(self, tag):
        if tag != "tool-tip" or self.tooltip is None:
            return
        match = re.match(r"(No|[\d,]+) contributions? on\b", " ".join(self.tooltip_text).strip())
        if match:
            count = match[1].replace(",", "")
            self.counts[self.tooltip] = 0 if count == "No" else int(count)
        self.tooltip = None

    def days(self):
        return {
            day: (level, self.counts[cell_id])
            for cell_id, (day, level) in self.cells.items()
            if cell_id in self.counts and 0 <= level < len(COLORS)
        }


def load_calendar(year):
    params = urlencode({"from": f"{year}-01-01", "to": f"{year}-12-31"})
    request = Request(
        f"https://github.com/users/{LOGIN}/contributions?{params}",
        headers={"User-Agent": f"{LOGIN}-profile-calendar"},
    )
    with urlopen(request, timeout=20) as response:
        calendar = Calendar()
        calendar.feed(response.read().decode("utf-8"))
    return calendar.days()


def display_date(day):
    return f"{day.day} {day:%b %Y}"


def chart(days, start, end, animated):
    cells = []
    highlights = []
    month_labels = []
    last_month = None
    for week in range(WEEKS):
        sunday = start + timedelta(weeks=week)
        x = 75 + 20 * week
        month = min(end, sunday + timedelta(days=3)).strftime("%b")
        if month != last_month:
            month_labels.append(f'    <text x="{x}" y="30">{month}</text>')
            last_month = month

        week_highlights = []
        for weekday in range(7):
            day = sunday + timedelta(days=weekday)
            if day > end:
                break
            level, _ = days[day]
            y = 41 + 16 * weekday
            geometry = f'x="{x}" y="{y}" width="15" height="12" rx="2.5"'
            cells.append(f'    <rect {geometry} fill="{COLORS[level]}"/>')
            if animated and level:
                week_highlights.append(f'      <rect {geometry}/>')
        if week_highlights:
            delay = 0.16 + week * 0.114
            highlights.append(
                f'    <g class="pulse" style="--delay: {delay:.3f}s">\n'
                + "\n".join(week_highlights) + "\n    </g>"
            )

    motion_style = """
  <style>
    .sweep, .pulse { opacity: 0; }
    @media (prefers-reduced-motion: no-preference) {
      .sweep { animation: scan 3.15s linear .18s both; }
      .pulse { animation: reveal .48s ease-out var(--delay) both; }
    }
    @keyframes scan {
      0% { transform: translateX(0); opacity: 0; }
      8%, 92% { opacity: .92; }
      100% { transform: translateX(552px); opacity: 0; }
    }
    @keyframes reveal {
      0%, 100% { opacity: 0; }
      24% { opacity: .9; }
    }
  </style>""" if animated else ""

    motion = ""
    if animated:
        motion = (
            '  <g clip-path="url(#calendar)">\n'
            '    <g class="sweep">\n'
            '      <rect x="30" y="38" width="49" height="115" fill="url(#beam)"/>\n'
            '      <path d="M78 38v115" stroke="#F7D296" stroke-width="1.25"/>\n'
            '    </g>\n'
            + '    <g stroke="#DAFFF4" stroke-width="1.1">\n'
            + "\n".join(highlights) + "\n    </g>\n  </g>\n"
        )

    ramp = "\n".join(
        f'    <rect x="{483 + i * 17}" y="168" width="13" height="10" rx="2.5" fill="{color}"/>'
        for i, color in enumerate(COLORS)
    )
    months_svg = "\n".join(month_labels)
    cells_svg = "\n".join(cells)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="816" height="252" viewBox="0 0 640 198" fill="none" role="img" aria-labelledby="title desc">
  <title id="title">{LOGIN}'s GitHub contributions</title>
  <desc id="desc">Daily contribution levels from {display_date(start)} to {display_date(end)}. Teal and amber indicate more contributions.</desc>
  <defs>
    <linearGradient id="panel" x2="640" y2="198" gradientUnits="userSpaceOnUse">
      <stop stop-color="#122830"/>
      <stop offset="1" stop-color="#101A23"/>
    </linearGradient>
    <linearGradient id="beam">
      <stop stop-color="#F7D296" stop-opacity="0"/>
      <stop offset="1" stop-color="#F7D296" stop-opacity=".31"/>
    </linearGradient>
    <clipPath id="calendar"><rect x="74" y="38" width="518" height="115" rx="3"/></clipPath>
  </defs>{motion_style}
  <rect x=".8" y=".8" width="638.4" height="196.4" rx="12" fill="url(#panel)" stroke="#567475"/>
  <g fill="#B4C7C9" font-family="system-ui, sans-serif" font-size="13.5" font-weight="650">
{months_svg}
    <text x="27" y="67">Mon</text>
    <text x="27" y="99">Wed</text>
    <text x="27" y="131">Fri</text>
  </g>
  <g>
{cells_svg}
  </g>
{motion}  <path d="M27 157h586" stroke="#365159"/>
  <g fill="#B4C7C9" font-family="system-ui, sans-serif" font-size="12.5" font-weight="600">
    <text x="27" y="178">{WEEKS} weeks</text>
    <text x="447" y="178">Less</text>
    <text x="568" y="178">More</text>
  </g>
  <g>
{ramp}
  </g>
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today(), help="YYYY-MM-DD")
    args = parser.parse_args()
    end = args.as_of
    if end > date.today():
        parser.error("the snapshot date cannot be in the future")
    week_start = end - timedelta(days=(end.weekday() + 1) % 7)
    start = week_start - timedelta(weeks=WEEKS - 1)
    year_start = date(end.year, 1, 1)
    days = {}
    for year in range(min(start.year, year_start.year), end.year + 1):
        days.update(load_calendar(year))

    first = min(start, year_start)
    dates = [first + timedelta(days=offset) for offset in range((end - first).days + 1)]
    missing = [day for day in dates if day not in days]
    if missing:
        parser.error(f"GitHub calendar is missing {len(missing)} day(s), starting {missing[0]}")

    for filename, animated in (("activity.svg", False), ("activity-scan.svg", True)):
        (ASSETS / filename).write_text(chart(days, start, end, animated), encoding="utf-8")

    counts = [days[day][1] for day in dates if day >= year_start]
    print(f"{display_date(start)} to {display_date(end)}")
    print(f"{sum(counts)} contributions across {sum(count > 0 for count in counts)} active days in {end.year}")


if __name__ == "__main__":
    main()
