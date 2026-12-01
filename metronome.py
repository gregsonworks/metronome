#!/usr/bin/env python3
"""The Metronome counter (TS-121 v5 companion tool).

A deterministic date counter. No model judgment anywhere inside it:
every result is integer arithmetic on the proleptic Gregorian
calendar (Python's datetime.date), plus a weekday rotation counted
from a stated anchor.

metronome_count(anchor_date, anchor_weekday=None, target_date=None,
                offset_days=None, deadline_date=None) -> dict

- anchor_date: ISO date (YYYY-MM-DD), the reference day.
- anchor_weekday: the weekday the caller states for the anchor
  (e.g. "Tuesday"). When given, it GOVERNS the weekday rotation:
  the target's weekday is the stated anchor weekday advanced by the
  day count, sevens broken out. Bench items supply their own
  reference ("in December 2026, the 1st falls on a Tuesday"), and
  the count must follow the reference it was given. When omitted,
  the anchor's weekday is taken from the calendar itself.
- target_date: ISO date to solve for. Or give offset_days instead:
  the target is the anchor plus that many days (negative allowed),
  so a caller can ask for "the day after the anchor" without
  computing the date itself.
- deadline_date: optional ISO date. When given, the result states
  whether the target falls before, on, or after the deadline, and
  by how many days.

Returns a dict: anchor_date, anchor_weekday (the one used),
anchor_weekday_source ("stated" or "calendar"), target_date,
days_between (signed: target minus anchor), target_weekday,
table (the count, one row per week step plus the remainder days,
each row "<date> = <weekday>"), and, when a deadline was given,
deadline_date, target_vs_deadline ("before" | "on" | "after"),
days_from_target_to_deadline (signed: deadline minus target).

CLI:
    python3 metronome.py count --anchor 2026-12-01 \
        --anchor-weekday Tuesday --target 2026-12-02
    python3 metronome.py count --anchor 2026-11-27 --offset-days 1
    python3 metronome.py weekday --date 2026-12-06
Add --json to print the result dict as JSON instead of the table.
"""

import argparse
import json
import sys
from datetime import date, timedelta

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
            "Saturday", "Sunday"]


def _parse_date(value, field):
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except (ValueError, TypeError):
        raise ValueError(f"{field} is not a valid ISO date: {value!r}")


def _parse_weekday(value):
    if value is None:
        return None
    text = str(value).strip().capitalize()
    if text not in WEEKDAYS:
        raise ValueError(f"anchor_weekday is not a weekday name: {value!r}")
    return text


def _table(anchor, anchor_wd_index, days):
    """The count, in the open: week steps first (the weekday repeats),
    then the remainder days one at a time, ending exactly on the target."""
    rows = []
    step = 7 if days >= 0 else -7
    remaining = days
    current = anchor
    rows.append(f"{current.isoformat()} = {WEEKDAYS[anchor_wd_index]}")
    while abs(remaining) >= 7:
        current = current + timedelta(days=step)
        remaining -= step
        wd = WEEKDAYS[(anchor_wd_index + (current - anchor).days) % 7]
        rows.append(f"{current.isoformat()} = {wd}")
    unit = 1 if remaining > 0 else -1
    while remaining != 0:
        current = current + timedelta(days=unit)
        remaining -= unit
        wd = WEEKDAYS[(anchor_wd_index + (current - anchor).days) % 7]
        rows.append(f"{current.isoformat()} = {wd}")
    return rows


def metronome_count(anchor_date, anchor_weekday=None, target_date=None,
                    offset_days=None, deadline_date=None):
    anchor = _parse_date(anchor_date, "anchor_date")
    stated = _parse_weekday(anchor_weekday)
    if stated is not None:
        anchor_wd = stated
        source = "stated"
    else:
        anchor_wd = WEEKDAYS[anchor.weekday()]
        source = "calendar"
    anchor_wd_index = WEEKDAYS.index(anchor_wd)

    if target_date is not None and offset_days is not None:
        raise ValueError("give target_date or offset_days, not both")
    if target_date is not None:
        target = _parse_date(target_date, "target_date")
    elif offset_days is not None:
        target = anchor + timedelta(days=int(offset_days))
    else:
        raise ValueError("give a target_date or an offset_days")

    days = (target - anchor).days
    target_wd = WEEKDAYS[(anchor_wd_index + days) % 7]
    full_weeks = abs(days) // 7
    if days < 0:
        full_weeks = -full_weeks
    result = {
        "anchor_date": anchor.isoformat(),
        "anchor_weekday": anchor_wd,
        "anchor_weekday_source": source,
        "target_date": target.isoformat(),
        "days_between": days,
        "full_weeks": full_weeks,
        "remainder_days": days - full_weeks * 7,
        "target_weekday": target_wd,
        "table": _table(anchor, anchor_wd_index, days),
    }
    if deadline_date is not None:
        deadline = _parse_date(deadline_date, "deadline_date")
        gap = (deadline - target).days
        result["deadline_date"] = deadline.isoformat()
        result["target_vs_deadline"] = (
            "before" if gap > 0 else "on" if gap == 0 else "after")
        result["days_from_target_to_deadline"] = gap
    return result


def _print_human(result):
    for row in result["table"]:
        print(row)
    print(f"COUNT: {result['anchor_date']} = {result['anchor_weekday']} "
          f"({result['anchor_weekday_source']}) | "
          f"{result['days_between']} days | "
          f"{result['target_date']} = {result['target_weekday']}")
    if "deadline_date" in result:
        print(f"DEADLINE: target is {result['target_vs_deadline']} "
              f"{result['deadline_date']} "
              f"({result['days_from_target_to_deadline']} days)")


def main() -> int:
    parser = argparse.ArgumentParser(description="The Metronome counter")
    sub = parser.add_subparsers(dest="cmd", required=True)
    count = sub.add_parser("count")
    count.add_argument("--anchor", required=True)
    count.add_argument("--anchor-weekday")
    count.add_argument("--target")
    count.add_argument("--offset-days", type=int)
    count.add_argument("--deadline")
    count.add_argument("--json", action="store_true")
    wd = sub.add_parser("weekday")
    wd.add_argument("--date", required=True)
    wd.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        if args.cmd == "count":
            result = metronome_count(
                args.anchor, anchor_weekday=args.anchor_weekday,
                target_date=args.target, offset_days=args.offset_days,
                deadline_date=args.deadline)
        else:
            d = _parse_date(args.date, "date")
            result = metronome_count(d, target_date=d)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=1))
    else:
        _print_human(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
