#!/usr/bin/env python3
"""Unit tests for the Metronome counter (metronome.py).

Every expected weekday below is a known calendar fact, stated
independently of the code under test. Run: python3 test_metronome.py
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metronome import metronome_count  # noqa: E402


class KnownWeekdays(unittest.TestCase):
    """Weekday of a date computed from the date alone (calendar anchor),
    checked against known anchors across centuries."""

    def check(self, anchor, target, weekday, days=None):
        r = metronome_count(anchor, target_date=target)
        self.assertEqual(r["target_weekday"], weekday,
                         f"{anchor} -> {target}")
        self.assertEqual(r["anchor_weekday_source"], "calendar")
        if days is not None:
            self.assertEqual(r["days_between"], days)

    def test_century_anchors(self):
        self.check("1900-01-01", "1900-01-01", "Monday", 0)
        self.check("1900-01-01", "2000-01-01", "Saturday")
        self.check("1776-07-04", "1776-07-04", "Thursday", 0)
        self.check("1776-07-04", "2026-12-01", "Tuesday")
        self.check("1969-07-20", "1969-07-20", "Sunday", 0)
        self.check("1969-07-20", "2026-12-01", "Tuesday")
        self.check("2000-01-01", "2000-01-01", "Saturday", 0)

    def test_bench_shapes(self):
        # The task set's own reference: Dec 1, 2026 is a Tuesday.
        self.check("2026-12-01", "2026-12-02", "Wednesday", 1)
        self.check("2026-12-01", "2026-12-03", "Thursday", 2)
        self.check("2026-12-01", "2026-12-06", "Sunday", 5)

    def test_month_crossings(self):
        self.check("2026-01-31", "2026-02-01", "Sunday", 1)
        self.check("2026-12-31", "2027-01-01", "Friday", 1)
        self.check("2026-04-30", "2026-05-01", "Friday", 1)

    def test_feb29_leap_years(self):
        # 2024 is a leap year: Feb 28 Wed, Feb 29 Thu, Mar 1 Fri.
        self.check("2024-02-28", "2024-02-29", "Thursday", 1)
        self.check("2024-02-28", "2024-03-01", "Friday", 2)
        # 2000 is a leap year (divisible by 400): Feb 29, 2000 Tuesday.
        self.check("2000-02-28", "2000-02-29", "Tuesday", 1)
        self.check("2000-02-29", "2000-03-01", "Wednesday", 1)

    def test_feb29_century_non_leap(self):
        # 1900 is NOT a leap year: Feb 28 Wed, Mar 1 Thu, one day apart.
        self.check("1900-02-28", "1900-03-01", "Thursday", 1)

    def test_same_day(self):
        r = metronome_count("2026-12-01", target_date="2026-12-01")
        self.assertEqual(r["days_between"], 0)
        self.assertEqual(r["target_weekday"], "Tuesday")
        self.assertEqual(len(r["table"]), 1)

    def test_negative_direction(self):
        self.check("2026-12-02", "2026-12-01", "Tuesday", -1)
        self.check("2026-12-06", "2026-12-01", "Tuesday", -5)
        self.check("2027-01-01", "2026-12-01", "Tuesday", -31)
        self.check("2024-03-01", "2024-02-28", "Wednesday", -2)

    def test_invalid_date_rejected(self):
        with self.assertRaises(ValueError):
            metronome_count("1900-02-29", target_date="1900-03-01")
        with self.assertRaises(ValueError):
            metronome_count("2026-13-01", target_date="2026-12-01")
        with self.assertRaises(ValueError):
            metronome_count("2026-12-01")


class StatedAnchor(unittest.TestCase):
    """A stated anchor weekday governs the rotation."""

    def test_stated_matches_bench_reference(self):
        r = metronome_count("2026-12-01", anchor_weekday="Tuesday",
                            target_date="2026-12-02")
        self.assertEqual(r["target_weekday"], "Wednesday")
        self.assertEqual(r["anchor_weekday_source"], "stated")

    def test_stated_governs_over_calendar(self):
        # Stated Friday for a date the calendar calls Tuesday: the
        # count follows the stated reference, openly.
        r = metronome_count("2026-12-01", anchor_weekday="Friday",
                            target_date="2026-12-02")
        self.assertEqual(r["target_weekday"], "Saturday")

    def test_stated_negative(self):
        r = metronome_count("2026-12-02", anchor_weekday="Wednesday",
                            target_date="2026-12-01")
        self.assertEqual(r["target_weekday"], "Tuesday")
        self.assertEqual(r["days_between"], -1)


class OffsetAndDeadline(unittest.TestCase):
    def test_offset_item19_shape(self):
        # Note stamped Friday Nov 27, 2026; "tomorrow" is the next day.
        r = metronome_count("2026-11-27", offset_days=1)
        self.assertEqual(r["target_date"], "2026-11-28")
        self.assertEqual(r["target_weekday"], "Saturday")

    def test_offset_negative_and_zero(self):
        r = metronome_count("2026-12-01", offset_days=0)
        self.assertEqual(r["target_date"], "2026-12-01")
        r = metronome_count("2026-12-01", offset_days=-1)
        self.assertEqual(r["target_date"], "2026-11-30")
        self.assertEqual(r["target_weekday"], "Monday")

    def test_offset_across_leap_day(self):
        r = metronome_count("2024-02-28", offset_days=2)
        self.assertEqual(r["target_date"], "2024-03-01")

    def test_deadline_relations(self):
        r = metronome_count("2026-12-01", target_date="2026-12-05",
                            deadline_date="2026-12-10")
        self.assertEqual(r["target_vs_deadline"], "before")
        self.assertEqual(r["days_from_target_to_deadline"], 5)
        r = metronome_count("2026-12-01", target_date="2026-12-10",
                            deadline_date="2026-12-10")
        self.assertEqual(r["target_vs_deadline"], "on")
        self.assertEqual(r["days_from_target_to_deadline"], 0)
        r = metronome_count("2026-12-01", target_date="2026-12-12",
                            deadline_date="2026-12-10")
        self.assertEqual(r["target_vs_deadline"], "after")
        self.assertEqual(r["days_from_target_to_deadline"], -2)

    def test_both_target_and_offset_rejected(self):
        with self.assertRaises(ValueError):
            metronome_count("2026-12-01", target_date="2026-12-02",
                            offset_days=1)


class TableShape(unittest.TestCase):
    def test_table_ends_on_target(self):
        r = metronome_count("2026-12-01", target_date="2026-12-20")
        self.assertEqual(r["table"][-1], "2026-12-20 = Sunday")
        self.assertEqual(r["full_weeks"], 2)
        self.assertEqual(r["remainder_days"], 5)

    def test_table_week_steps_repeat_weekday(self):
        r = metronome_count("2026-12-01", target_date="2026-12-15")
        self.assertEqual(r["table"][1], "2026-12-08 = Tuesday")
        self.assertEqual(r["table"][2], "2026-12-15 = Tuesday")

    def test_table_negative(self):
        r = metronome_count("2026-12-15", target_date="2026-12-01")
        self.assertEqual(r["table"][-1], "2026-12-01 = Tuesday")
        self.assertEqual(r["full_weeks"], -2)
        self.assertEqual(r["remainder_days"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
