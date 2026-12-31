#!/usr/bin/env python3
"""Render the KYZ3N contribution foundry from GitHub's PUBLIC contribution calendar.

Standard library only. No tokens. No private repository information.
The animation is a visual metaphor; column heights and totals are real public data.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from html import escape
from html.parser import HTMLParser
import math
from pathlib import Path
import re
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Day:
    day: date
    count: int
    level: int


class ContributionParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells: dict[str, tuple[date, int]] = {}
        self.tips: dict[str, str] = {}
        self._tip_id: str | None = None
        self._tip_text: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and attrs.get("data-date") and attrs.get("id", "").startswith("contribution-day-component-"):
            day = date.fromisoformat(attrs["data-date"])
            level = int(attrs.get("data-level", "0"))
            if not 0 <= level <= 4:
                raise ValueError("Unexpected contribution level")
            self.cells[attrs["id"]] = day, level
        if tag == "tool-tip" and attrs.get("for", "").startswith("contribution-day-component-"):
            self._tip_id = attrs["for"]
            self._tip_text = []

    def handle_data(self, data):
        if self._tip_id is not None:
            self._tip_text.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self._tip_id is not None:
            self.tips[self._tip_id] = "".join(self._tip_text).strip()
            self._tip_id = None

    def results(self) -> list[Day]:
        if len(self.cells) < 300:
            raise ValueError("GitHub calendar missing or unexpectedly incomplete")
        days = []
        for key, (day, level) in self.cells.items():
            tip = self.tips.get(key, "")
            m = re.match(r"^(No|[\d,]+)\s+contributions?\b", tip, flags=re.I)
            if not m:
                raise ValueError(f"Exact contribution count missing for {day}")
            count = 0 if m[1].lower() == "no" else int(m[1].replace(",", ""))
            days.append(Day(day, count, level))
        days.sort(key=lambda d: d.day)
        latest = days[-1].day
        days = [d for d in days if d.day >= latest - timedelta(days=364)]
        if len({d.day for d in days}) != len(days):
            raise ValueError("Duplicate contribution dates")
        if len(days) < 350:
            raise ValueError("Insufficient public calendar data")
        return days


def parse_calendar(html: str) -> list[Day]:
    parser = ContributionParser()
    parser.feed(html)
    parser.close()
    return parser.results()


def fetch_calendar(username: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", username):
        raise ValueError("Invalid GitHub username")
    req = Request(f"https://github.com/users/{username}/contributions",
                  headers={"User-Agent": "KYZ3N-public-contribution-foundry/1.0", "Accept": "text/html"})
    with urlopen(req, timeout=30) as response:
        return response.read(2_000_000).decode("utf-8")


def polygon(points, fill, extra=""):
    coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" {extra}/>'


def render(days: list[Day], username: str) -> str:
    # Cabinet projection: horizontal weeks, seven rows receding diagonally.
    first, last = days[0].day, days[-1].day
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    peak = max(d.count for d in days)
    total = sum(d.count for d in days)
    active = sum(d.count > 0 for d in days)
    W, H = 920, 342
    colors = [
        ("#383841", "#25252e", "#1a1a22"),
        ("#8c2939", "#641b2c", "#471323"),
        ("#c53c4e", "#882235", "#61182a"),
        ("#f56558", "#c23847", "#8c2132"),
        ("#ffc47b", "#e36a44", "#a83d37"),
    ]
    cells, months = [], []
    seen_months = set()
    for d in days:
        offset = (d.day - sunday).days
        column, row = divmod(offset, 7)
        if (d.day.year, d.day.month) not in seen_months:
            seen_months.add((d.day.year, d.day.month))
            label = d.day.strftime("%b")
            months.append(f'<text x="{33+column*15.25:.1f}" y="91" fill="#bfb0a1" font-size="11">{label}</text>')
        x = 30 + column*15.25 + row*6.1
        y = 143 + row*11.6
        h = 1 if d.count == 0 else 6 + round(39 * math.sqrt(d.count / max(1, peak)))
        top, front, side = colors[d.level]
        if d.count == 0:
            top, front, side = colors[0]
        # A solid block with three visible faces, exact count in title.
        t = y-h
        cells.append((row, column, f'<g><title>{d.day.isoformat()}: {d.count} public contributions</title>'
            + polygon([(x,t),(x+10.8,t),(x+16.3,t+6.2),(x+5.5,t+6.2)], top)
            + polygon([(x+5.5,t+6.2),(x+16.3,t+6.2),(x+16.3,y+6.2),(x+5.5,y+6.2)],front)
            + polygon([(x,t),(x+5.5,t+6.2),(x+5.5,y+6.2),(x,y)],side)
            + ('<path d="M%.1f %.1fh10.8" stroke="#ffdeb2" stroke-opacity=".45" stroke-width=".8"/>' % (x,t) if d.count else '')
            + '</g>'))
    cells.sort(key=lambda item:(item[0],item[1]))
    # The conveyor is an explicitly illustrative animation; counts stay static.
    crate = '<path d="M0 6 8 0 25 0 33 6 25 12 8 12Z" fill="#d75d52"/><path d="M0 6 8 12 8 29 0 23Z" fill="#781d31"/><path d="M8 12 33 6 33 23 8 29Z" fill="#a73642"/><path d="M12 15h15v4H12Z" fill="#ffc47b"/>'
    moving = "".join(f'<g class="crate" transform="translate({55+i*175} 254)" style="animation-delay:{-i*1.7}s">{crate}</g>' for i in range(5))
    rivets = "".join(f'<rect x="{x}" y="8" width="4" height="4" fill="#9b8b7a"/><rect x="{x}" y="330" width="4" height="4" fill="#9b8b7a"/>' for x in range(16,900,36))
    legend = ''.join(f'<rect x="{653+i*26}" y="315" width="19" height="9" fill="{p[0]}" stroke="#4a3d3e"/>' for i,p in enumerate(colors))
    stats = [(f"{total:,}", "PUBLIC CONTRIBUTIONS"), (f"{active:,}", "ACTIVE DAYS"), (f"{peak:,}", "BUSIEST DAY")]
    metric = []
    for i,(v,label) in enumerate(stats):
        x=528+i*126
        metric.append(f'<g><rect x="{x}" y="19" width="119" height="49" rx="2" fill="#1a191d" stroke="#51434a"/>'
                      f'<text x="{x+9}" y="39" fill="#ffb877" font-size="19" font-weight="bold">{v}</text>'
                      f'<text x="{x+9}" y="56" fill="#c6b8aa" font-size="8.5" letter-spacing=".6">{label}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">{escape(username)} contribution foundry</title>
<desc id="desc">Real public GitHub contribution calendar for {first.isoformat()} to {last.isoformat()}: {total} contributions, {active} active days, busiest day {peak}. Each block is one date; height scales with the square root of count. Moving scanner and conveyor are illustrative.</desc>
<style>
text {{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}
.crate{{animation: conveyor 8.5s linear infinite}}
.scanner{{animation:scan 7s linear infinite}}
.signal{{animation:signal 2.4s ease-in-out infinite}}
@keyframes conveyor {{from{{transform:translate(-45px,254px)}}to{{transform:translate(940px,254px)}}}}
@keyframes scan {{0%{{transform:translateX(0px);opacity:0}}5%,90%{{opacity:.55}}100%{{transform:translateX(810px);opacity:0}}}}
@keyframes signal{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.crate,.scanner,.signal{{animation:none}}.scanner{{opacity:0}}}}
</style>
<defs><clipPath id="belt"><rect x="20" y="247" width="880" height="45"/></clipPath><clipPath id="grid"><rect x="20" y="97" width="881" height="132"/></clipPath></defs>
<rect width="{W}" height="{H}" rx="4" fill="#101013"/>
<path d="M8 18V8h904v326H8V324" fill="none" stroke="#544549" stroke-width="2"/>
{rivets}
<path d="M17 14H491V16H17Z" fill="#c33743"/>
<path d="M17 73H902" stroke="#87303e" stroke-width="3"/>
<path d="M21 77H902" stroke="#2d252d" stroke-dasharray="10 6" stroke-width="2"/>
<text x="24" y="34" font-size="24" font-weight="bold" fill="#fff0d8" letter-spacing="1">KYZ3N / CONTRIBUTION FOUNDRY</text>
<text x="25" y="56" font-size="11" fill="#e7ac8e">365-DAY PUBLIC ACTIVITY • {first.isoformat()} — {last.isoformat()}</text>
{''.join(metric)}
{''.join(months)}
<polygon points="23,136 842,136 893,220 73,220" fill="#1e2027" stroke="#473b43" stroke-width="2"/>
<path d="M27 139 842 139 M72 224H893" stroke="#ab343f" stroke-width="2"/>
{''.join(item[2] for item in cells)}
<g clip-path="url(#grid)"><g class="scanner" opacity=".5"><path d="M26 100 68 226" stroke="#79e6d8" stroke-width="2"/><path d="M28 100 70 226" stroke="#acefe4" opacity=".22" stroke-width="5"/></g></g>
<rect x="20" y="236" width="880" height="58" fill="#17151a" stroke="#52454a" stroke-width="2"/>
<path d="M22 242H898 M22 290H898" stroke="#b63c43" stroke-width="3"/>
<path d="M29 246H892 M29 286H892" stroke="#554449" stroke-width="2" stroke-dasharray="20 6"/>
<g clip-path="url(#belt)">{moving}</g>
<path d="M30 298H890" stroke="#614347" stroke-width="2" stroke-dasharray="10 6"/>
<rect class="signal" x="25" y="311" width="7" height="7" fill="#64d7c2"/>
<text x="40" y="320" fill="#e2cbb9" font-size="11">PUBLIC DATA • BLOCK HEIGHT = RELATIVE DAILY CONTRIBUTIONS</text>
<text x="605" y="322" fill="#bfb0a1" font-size="10">LOW</text>{legend}<text x="785" y="322" fill="#bfb0a1" font-size="10">HIGH</text>
</svg>'''


def streaks(days: list[Day]) -> tuple[int, int]:
    best = run = 0
    prev = None
    for d in days:
        if d.count:
            run = run + 1 if prev == d.day - timedelta(days=1) else 1
            best = max(best, run)
            prev = d.day
        else:
            run = 0
            prev = None
    # A streak is still current if its latest active day was yesterday.
    recent = days[-1].day
    positive = {d.day for d in days if d.count}
    end = recent if recent in positive else recent - timedelta(days=1)
    current = 0
    while end in positive:
        current += 1
        end -= timedelta(days=1)
    return current, best


def render_metrics(days: list[Day]) -> str:
    current, best = streaks(days)
    active = sum(d.count > 0 for d in days)
    groups = []
    for i, (value, label, accent) in enumerate([
        (current, "CURRENT STREAK", "#e65c53"),
        (best, "LONGEST STREAK", "#ffc47b"),
        (active, "ACTIVE DAYS", "#79d9ca"),
    ]):
        x = 12 + i * 154
        groups.append(f'<g><rect x="{x}" y="38" width="148" height="83" rx="2" fill="#1b1a20" stroke="#57484c"/>'
                      f'<path d="M{x+8} 46h132v3H{x+8}Z" fill="{accent}"/>'
                      f'<text x="{x+74}" y="79" fill="#fff0db" text-anchor="middle" font-size="30" font-weight="700">{value}</text>'
                      f'<text x="{x+74}" y="102" text-anchor="middle" fill="#e4cabb" font-size="10">{label}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="147" viewBox="0 0 480 147" role="img" aria-label="Current streak {current} days, longest streak {best} days, {active} active days in the publicly visible calendar">
<title>Public contribution streak metrics</title>
<rect width="480" height="147" rx="3" fill="#101013" stroke="#68534f" stroke-width="2"/>
<path d="M8 8H472v3H8Z" fill="#af3b43"/>
<g font-family="ui-monospace,Consolas,monospace">
<text x="14" y="27" font-size="15" font-weight="bold" fill="#fff0db">FOUNDRY OUTPUT</text>
<rect x="451" y="20" width="7" height="7" fill="#79d9ca"/>
{''.join(groups)}
<text x="14" y="137" font-size="10" fill="#b5a599">PUBLIC CALENDAR • THROUGH {days[-1].day.isoformat()}</text></g>
</svg>'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--username", default="ItsKyz3n")
    p.add_argument("--input-html", type=Path)
    p.add_argument("--output", type=Path, default=Path("assets/factory/contribution-foundry.svg"))
    args = p.parse_args()
    html = args.input_html.read_text(encoding="utf-8") if args.input_html else fetch_calendar(args.username)
    days = parse_calendar(html)
    result = render(days, args.username)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result, encoding="utf-8")
    args.output.with_name("foundry-metrics.svg").write_text(render_metrics(days), encoding="utf-8")
    print(f"Rendered {len(days)} days, {sum(d.count for d in days)} public contributions, {sum(d.count>0 for d in days)} active days.")


if __name__ == "__main__":
    main()
