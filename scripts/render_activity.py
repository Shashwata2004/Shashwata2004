"""Render the public GitHub contribution calendar as responsive static and animated SVGs."""

from dataclasses import dataclass
from datetime import date, timedelta
from html.parser import HTMLParser
from math import hypot
from pathlib import Path
import re
from urllib.request import Request, urlopen

LOGIN = "Shashwata2004"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
LEVELS = ("#161b22", "#0e4429", "#006d32", "#26a641", "#39d353")
STEP = 13
SIZE = 10
LEFT = 49
RADIUS = 8


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = {}
        self.days = {}
        self.cell_id = None
        self.tooltip = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and {"id", "data-date", "data-level"} <= attrs.keys():
            self.cells[attrs["id"]] = (date.fromisoformat(attrs["data-date"]), int(attrs["data-level"]))
        elif tag == "tool-tip" and attrs.get("for") in self.cells:
            self.cell_id = attrs["for"]
            self.tooltip.clear()

    def handle_data(self, text):
        if self.cell_id is not None:
            self.tooltip.append(text)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.cell_id is not None:
            match = re.match(r"(No|[\d,]+) contributions? on\b", " ".join(self.tooltip).strip())
            if match:
                day, level = self.cells[self.cell_id]
                count = 0 if match[1] == "No" else int(match[1].replace(",", ""))
                self.days[day] = (level, count)
            self.cell_id = None


@dataclass(frozen=True)
class Cell:
    week: int
    weekday: int
    date: date
    level: int
    count: int

    def distance(self, other):
        return hypot(self.week - other.week, self.weekday - other.weekday)


def public_calendar():
    request = Request(f"https://github.com/users/{LOGIN}/contributions",
                      headers={"User-Agent": f"{LOGIN}-profile-calendar"})
    with urlopen(request, timeout=20) as response:
        calendar = Calendar()
        calendar.feed(response.read().decode("utf-8"))
    if not calendar.days:
        raise ValueError("The public GitHub response contained no contribution cells.")
    end = min(date.today(), max(calendar.days))
    start = min(calendar.days)
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    cells = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        if day not in calendar.days:
            raise ValueError(f"The public contribution calendar is missing {day}.")
        level, count = calendar.days[day]
        if not 0 <= level < len(LEVELS) or (level == 0) != (count == 0):
            raise ValueError(f"The public contribution calendar has an unexpected level for {day}.")
        week, weekday = divmod((day - sunday).days, 7)
        cells.append(Cell(week, weekday, day, level, count))
    return cells


def clusters(cells):
    active = [cell for cell in cells if cell.count > 0]
    scores = {
        cell: sum(other.level for other in active if cell.distance(other) <= 3)
        for cell in active
    }
    ranked = sorted(active, key=lambda cell: (scores[cell], cell.count, cell.date), reverse=True)
    selected = []
    for cell in ranked:
        if all(cell.distance(other) >= RADIUS for other in selected):
            selected.append(cell)
            if len(selected) == 3:
                break
    return [(cell, index * 2.85) for index, cell in enumerate(sorted(selected, key=lambda c: c.week))]


def position(cell, start_week, top):
    return LEFT + (cell.week - start_week) * STEP, top + cell.weekday * STEP


def square(x, y):
    return f'x="{x}" y="{y}" width="{SIZE}" height="{SIZE}" rx="2"'


def panel(cells, origins, start_week, stop_week, top, animate):
    band = [cell for cell in cells if start_week <= cell.week < stop_week]
    width = (stop_week - start_week) * STEP
    group = []
    month = None
    labels = []
    for cell in band:
        if cell.date.month != month:
            x, _ = position(cell, start_week, top)
            label_width = 25
            if cell.week == stop_week - 1:
                x = min(x, LEFT + width - label_width)
            if labels and x - labels[-1][0] < 26:
                labels.pop()
            labels.append((x, cell.date.strftime("%b")))
            month = cell.date.month
    group.extend(f'<text x="{x}" y="{top - 10}">{label}</text>' for x, label in labels)
    for weekday, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        group.append(f'<text x="13" y="{top + weekday * STEP + 9}">{label}</text>')
    clip = f"grid-{start_week}"
    group.append(f'<clipPath id="{clip}"><rect x="{LEFT}" y="{top}" width="{width - 3}" height="{7 * STEP - 3}"/></clipPath>')
    group.append(f'<g clip-path="url(#{clip})">')
    if animate:
        for origin, delay in origins:
            x, y = position(origin, start_week, top)
            if x + RADIUS * STEP < LEFT or x - RADIUS * STEP > LEFT + width:
                continue
            group.append(f'<g transform="translate({x + SIZE / 2} {y + SIZE / 2})">'
                         f'<circle class="ripple" r="{RADIUS * STEP}" style="--delay:{delay:.2f}s"/></g>')
    for cell in band:
        x, y = position(cell, start_week, top)
        group.append(f'<rect {square(x, y)} fill="{LEVELS[cell.level]}"/>')
    if animate:
        for cell in band:
            if cell.level == 0:
                continue
            nearest = min(origins, key=lambda origin: cell.distance(origin[0]), default=None)
            if nearest is None:
                continue
            origin, delay = nearest
            distance = cell.distance(origin)
            if distance <= RADIUS:
                x, y = position(cell, start_week, top)
                delay += (distance / RADIUS) * 2.05
                group.append(f'<rect class="glow" {square(x,y)} style="--delay:{delay:.2f}s"/>')
    group.append("</g>")
    return "\n  ".join(group)


MOTION = """
  <style>
    .ripple, .glow { opacity: 0; }
    .ripple { fill: none; stroke: #62ef8a; stroke-width: 1.1; }
    .glow { fill: #a1ffc0; }
    @media (prefers-reduced-motion: no-preference) {
      .ripple { animation: ripple 8.55s linear var(--delay) infinite both; }
      .glow { animation: glow 8.55s ease-in-out var(--delay) infinite both; }
    }
    @keyframes ripple {
      0% { transform: scale(.08); opacity: 0; }
      5% { opacity: .29; }
      26%, 100% { transform: scale(1); opacity: 0; }
    }
    @keyframes glow {
      0%, 23%, 100% { opacity: 0; }
      7% { opacity: .50; }
    }
  </style>"""


def render(cells, origins, compact, animate):
    count = cells[-1].week + 1
    midpoint = (count + 1) // 2
    if compact:
        panels = [(0, midpoint, 38), (midpoint, count, 160)]
        width, height = LEFT + midpoint * STEP + 15, 286
    else:
        panels = [(0, count, 38)]
        width, height = LEFT + count * STEP + 15, 163
    content = "\n  ".join(panel(cells, origins, *segment, animate) for segment in panels)
    legend_x = width - 135
    legend = "\n  ".join(
        f'<rect {square(legend_x + 29 + index * STEP, height - 24)} fill="{level}"/>'
        for index, level in enumerate(LEVELS)
    )
    dates = f"{cells[0].date:%d %b %Y} to {cells[-1].date:%d %b %Y}"
    styles = MOTION if animate else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">GitHub contribution heatmap</title>
  <desc id="desc">Public contribution activity from {dates}. Brighter green indicates more contributions.</desc>{styles}
  <rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="7" fill="#0d1117" stroke="#30363d"/>
  <g fill="#b9c1cc" font-family="system-ui, sans-serif" font-size="11">
  {content}
  <text x="{legend_x}" y="{height - 15}">Less</text>
  {legend}
  <text x="{legend_x + 96}" y="{height - 15}">More</text>
  </g>
</svg>
"""


def main():
    cells = public_calendar()
    origins = clusters(cells)
    for compact in (False, True):
        for animate in (False, True):
            name = "contributions" + ("-compact" if compact else "") + ("" if animate else "-static")
            (ASSETS / f"{name}.svg").write_text(render(cells, origins, compact, animate), encoding="utf-8")
    total = sum(cell.count for cell in cells)
    active = sum(cell.count > 0 for cell in cells)
    print(f"{total} contributions across {active} active days")
    print(" to ".join(f"{cell.date.day} {cell.date:%b %Y}" for cell in (cells[0], cells[-1])))
    print("Ripple origins:", ", ".join(str(origin.date) for origin, _ in origins))


if __name__ == "__main__":
    main()
