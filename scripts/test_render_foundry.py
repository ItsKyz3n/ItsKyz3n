"""Tests use synthetic HTML solely to exercise the parser; no demo data is published."""
import datetime as dt
import unittest
import xml.etree.ElementTree as ET
from render_foundry import parse_calendar, render, render_metrics, streaks

def fixture(missing=None):
    start = dt.date(2026, 1, 1)
    out = []
    for i in range(365):
        date = start + dt.timedelta(days=i)
        key = f"contribution-day-component-{i}"
        count = 7 if i == 12 else (1 if i == 40 else 0)
        tip = f"{count} contributions" if count else "No contributions"
        out.append(f'<td data-date="{date}" id="{key}" data-level="{1 if count else 0}"></td>')
        if i != missing:
            out.append(f'<tool-tip for="{key}">{tip} on a day.</tool-tip>')
    return "\n".join(out)

class FoundryTest(unittest.TestCase):
    def test_exact_counts_and_valid_svg(self):
        days = parse_calendar(fixture())
        self.assertEqual(len(days), 365)
        self.assertEqual(sum(d.count for d in days), 8)
        self.assertEqual(max(d.count for d in days), 7)
        svg = render(days, "ItsKyz3n")
        root = ET.fromstring(svg)
        self.assertIn("8 contributions, 2 active days, busiest day 7", ET.tostring(root, encoding="unicode"))
        self.assertIn("prefers-reduced-motion:reduce", svg)
        self.assertIn("2026-01-13: 7 public contributions", svg)
        self.assertEqual(streaks(days), (0, 1))
        self.assertIn("longest streak 1 days", render_metrics(days))
        ET.fromstring(render_metrics(days))

    def test_refuse_missing_exact_counts(self):
        with self.assertRaisesRegex(ValueError, "Exact contribution count missing"):
            parse_calendar(fixture(missing=12))

if __name__ == "__main__":
    unittest.main()
