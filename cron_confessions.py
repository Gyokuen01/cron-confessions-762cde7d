#!/usr/bin/env python3
"""Cron Confessions: your schedule, finally telling the truth.

Tournament notes (24 candidate twists considered, strongest one built):
 1. Plain cron-to-English translator            -> useful, forgettable.
 2. Next-run calculator only                    -> every cron site has one.
 3. Cron expression builder wizard              -> form-filling, no soul.
 4. Cron linter with style warnings             -> close, but dry.
 5. "Will it ever run?" impossibility detector  -> sharp, too narrow alone.
 6. Frequency heatmap of a year                 -> pretty, hard to read fast.
 7. Two-cron collision finder                   -> niche, needs two inputs.
 8. Cron golf (shortest equivalent expression)  -> fun, mostly cosmetic.
 9. Cron-to-systemd-timer converter             -> practical, no story.
10. Cron diary written in first person          -> charming, vague facts.
11. Confession booth: the cron admits its sins -> WINNER, see below.
12. Cron roast generator                        -> funny once, wrong often.
13. Leap-year and short-month trap hunter       -> great as one confession.
14. DST double-run / skipped-run warner         -> great as one confession.
15. DOM/DOW OR-logic explainer                  -> great as one confession.
16. "Runs while you sleep" night-shift report   -> one good confession.
17. Yearly run-count and cost estimator         -> one good confession.
18. Longest-silence gap finder                  -> one good confession.
19. Cron expression diff in plain words         -> needs a second input.
20. Random valid cron generator                 -> a toy, teaches nothing.
21. Cron quiz game                              -> teaches, but slow to value.
22. ASCII calendar of firing days               -> nice extra view.
23. Cron fortune teller                         -> jokes over facts.
24. Migration assistant for @reboot jobs        -> too narrow.

Winner: #11, absorbing #5, #13, #14, #15, #16, #17, #18 and #22.
The schedule itself confesses, in first person, every uncomfortable
truth a plain translator hides: the OR trap, leap-day-only runs,
months it silently skips, 3 a.m. shifts, how often it really fires
in a year, and the longest silence between two runs. Every claim is
computed from the expression, never guessed, and the whole report is
deterministic: same input, byte-identical output, every time.
"""

from __future__ import annotations

import argparse
import calendar
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta

MONTH_NAMES = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}
DOW_NAMES = {
    "SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6,
}
ALIASES = {
    "@yearly": "0 0 1 1 *",
    "@annually": "0 0 1 1 *",
    "@monthly": "0 0 1 * *",
    "@weekly": "0 0 * * 0",
    "@daily": "0 0 * * *",
    "@midnight": "0 0 * * *",
    "@hourly": "0 * * * *",
}
FIELD_SPECS = (
    ("minute", 0, 59, {}),
    ("hour", 0, 23, {}),
    ("day-of-month", 1, 31, {}),
    ("month", 1, 12, MONTH_NAMES),
    ("day-of-week", 0, 7, DOW_NAMES),
)
DEFAULT_FROM = datetime(2026, 1, 1, 0, 0)
SCAN_YEARS = 8


class CronError(ValueError):
    """Raised when an expression cannot be parsed."""


@dataclass(frozen=True)
class CronSchedule:
    raw: str
    minutes: frozenset
    hours: frozenset
    doms: frozenset
    months: frozenset
    dows: frozenset
    dom_restricted: bool
    dow_restricted: bool

    def day_matches(self, moment: datetime) -> bool:
        if moment.month not in self.months:
            return False
        dom_hit = moment.day in self.doms
        cron_dow = (moment.weekday() + 1) % 7
        dow_hit = cron_dow in self.dows
        if self.dom_restricted and self.dow_restricted:
            return dom_hit or dow_hit
        if self.dom_restricted:
            return dom_hit
        if self.dow_restricted:
            return dow_hit
        return True

    def matches(self, moment: datetime) -> bool:
        return (
            moment.minute in self.minutes
            and moment.hour in self.hours
            and self.day_matches(moment)
        )


def _atom(token: str, names: dict, label: str) -> int:
    upper = token.upper()
    if upper in names:
        return names[upper]
    try:
        return int(token)
    except ValueError:
        raise CronError(f"bad {label} value: {token!r}") from None


def _parse_field(text: str, label: str, low: int, high: int, names: dict) -> frozenset:
    values = set()
    for part in text.split(","):
        if not part:
            raise CronError(f"empty item in {label} field")
        base, slash, step_text = part.partition("/")
        step = 1
        if slash:
            try:
                step = int(step_text)
            except ValueError:
                raise CronError(f"bad step in {label} field: {part!r}") from None
            if step <= 0:
                raise CronError(f"step must be positive in {label} field: {part!r}")
        if base in ("*", "?"):
            start, end = low, high
        elif "-" in base:
            left, _, right = base.partition("-")
            start = _atom(left, names, label)
            end = _atom(right, names, label)
            if start > end:
                raise CronError(f"reversed range in {label} field: {part!r}")
        else:
            start = _atom(base, names, label)
            end = high if slash else start
        if start < low or end > high:
            raise CronError(
                f"{label} value out of range {low}-{high}: {part!r}"
            )
        values.update(range(start, end + 1, step))
    if label == "day-of-week" and 7 in values:
        values.discard(7)
        values.add(0)
    return frozenset(values)


def parse(expression: str) -> CronSchedule:
    text = expression.strip()
    if not text:
        raise CronError("empty expression")
    if text.lower() in ALIASES:
        text = ALIASES[text.lower()]
    fields = text.split()
    if len(fields) != 5:
        raise CronError(
            f"expected 5 fields (minute hour day month weekday), got {len(fields)}"
        )
    parsed = [
        _parse_field(field, label, low, high, names)
        for field, (label, low, high, names) in zip(fields, FIELD_SPECS)
    ]
    return CronSchedule(
        raw=expression.strip(),
        minutes=parsed[0],
        hours=parsed[1],
        doms=parsed[2],
        months=parsed[3],
        dows=parsed[4],
        dom_restricted=fields[2] not in ("*", "?"),
        dow_restricted=fields[4] not in ("*", "?"),
    )


def next_runs(schedule: CronSchedule, start: datetime, count: int) -> list:
    """Next `count` fire times strictly after `start`, scanning day by day."""
    runs = []
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    limit = day + timedelta(days=366 * SCAN_YEARS + 2)
    times = sorted((h, m) for h in schedule.hours for m in schedule.minutes)
    while day <= limit and len(runs) < count:
        if schedule.day_matches(day):
            for hour, minute in times:
                moment = day.replace(hour=hour, minute=minute)
                if moment > start:
                    runs.append(moment)
                    if len(runs) >= count:
                        break
        day += timedelta(days=1)
    return runs


def runs_in_window(schedule: CronSchedule, start: datetime, days: int) -> list:
    end = start + timedelta(days=days)
    found = []
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    times = sorted((h, m) for h in schedule.hours for m in schedule.minutes)
    while day < end:
        if schedule.day_matches(day):
            for hour, minute in times:
                moment = day.replace(hour=hour, minute=minute)
                if start <= moment < end:
                    found.append(moment)
        day += timedelta(days=1)
    return found


def _join_words(items: list) -> str:
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def describe(schedule: CronSchedule) -> str:
    minute_part = (
        "every minute"
        if len(schedule.minutes) == 60
        else "at minute " + _join_words([str(m) for m in sorted(schedule.minutes)])
    )
    hour_part = (
        "of every hour"
        if len(schedule.hours) == 24
        else "of hour " + _join_words([str(h) for h in sorted(schedule.hours)])
    )
    if schedule.dom_restricted and schedule.dow_restricted:
        day_part = (
            "on day-of-month "
            + _join_words([str(d) for d in sorted(schedule.doms)])
            + " OR on "
            + _join_words(
                [calendar.day_name[(d + 6) % 7] for d in sorted(schedule.dows)]
            )
        )
    elif schedule.dom_restricted:
        day_part = "on day-of-month " + _join_words(
            [str(d) for d in sorted(schedule.doms)]
        )
    elif schedule.dow_restricted:
        day_part = "on " + _join_words(
            [calendar.day_name[(d + 6) % 7] for d in sorted(schedule.dows)]
        )
    else:
        day_part = "every day"
    month_part = (
        ""
        if len(schedule.months) == 12
        else " in " + _join_words([calendar.month_name[m] for m in sorted(schedule.months)])
    )
    return f"Runs {minute_part} {hour_part}, {day_part}{month_part}."


def confess(schedule: CronSchedule, start: datetime) -> list:
    """First-person truths, each one computed, none of them decorative."""
    notes = []
    upcoming = next_runs(schedule, start, 1)
    if not upcoming:
        notes.append(
            "I will never run. No date in the next eight years satisfies me; "
            "I am a wish, not a schedule."
        )
        return notes
    year_runs = runs_in_window(schedule, start, 365)
    per_day = len(schedule.minutes) * len(schedule.hours)
    if len(schedule.minutes) == 60 and len(schedule.hours) == 24:
        notes.append(
            "I never rest: I fire every single minute, 1,440 times a day. "
            "Whatever I run had better be cheap and idempotent."
        )
    elif per_day >= 96:
        notes.append(
            f"I fire {per_day} times on each day I run. "
            "That is not a job, that is a heartbeat."
        )
    if schedule.dom_restricted and schedule.dow_restricted:
        notes.append(
            "My dirtiest secret: day-of-month and day-of-week are both set, "
            "so cron ORs them. I run when EITHER matches, not both. "
            "Almost everyone who wrote me believed the opposite."
        )
    if 2 in schedule.months and 29 in schedule.doms and schedule.dom_restricted:
        notes.append(
            "I only exist on 29 February. Three years out of four I am "
            "silently skipped, and nobody gets an error."
        )
    short_months = [
        calendar.month_name[m]
        for m in sorted(schedule.months)
        if schedule.dom_restricted
        and min(schedule.doms) > calendar.monthrange(2027, m)[1]
    ]
    if short_months and not (2 in schedule.months and 29 in schedule.doms):
        notes.append(
            "Some months are too short for me: I never fire in "
            + _join_words(short_months)
            + ", and cron will not warn you."
        )
    night_hours = sorted(h for h in schedule.hours if h < 5)
    if night_hours and len(schedule.hours) < 24:
        notes.append(
            "I work the night shift (hour "
            + _join_words([str(h) for h in night_hours])
            + "). If I fail, I fail while everyone is asleep."
        )
    if schedule.dows == frozenset({0, 6}) and schedule.dow_restricted:
        notes.append("Weekends only. I respect the work week more than you do.")
    if schedule.dows == frozenset({1, 2, 3, 4, 5}) and schedule.dow_restricted:
        notes.append("Weekdays only: I take every weekend off, no exceptions.")
    if year_runs:
        notes.append(
            f"In the 365 days after {start.date().isoformat()} I fire "
            f"{len(year_runs):,} times. Budget logs, API calls and patience "
            "accordingly."
        )
        if len(year_runs) >= 2:
            gaps = [
                (b - a).total_seconds() / 3600
                for a, b in zip(year_runs, year_runs[1:])
            ]
            longest = max(gaps)
            if longest >= 48:
                notes.append(
                    f"My longest silence in that year is {longest / 24:.1f} days. "
                    "If you monitor me, do not page anyone during it."
                )
    notes.append(
        "My times are wall-clock times. On a daylight-saving jump I can "
        "fire twice or not at all; cron makes no promise either way."
    )
    return notes


def calendar_view(schedule: CronSchedule, year: int, month: int) -> str:
    """ASCII month where firing days are marked with a star."""
    lines = [f"{calendar.month_name[month]} {year}  (* = I run)"]
    lines.append("Mo Tu We Th Fr Sa Su")
    for week in calendar.monthcalendar(year, month):
        cells = []
        for day in week:
            if day == 0:
                cells.append("   ")
            else:
                mark = "*" if schedule.day_matches(datetime(year, month, day)) else " "
                cells.append(f"{day:2d}{mark}")
        lines.append(" ".join(cells).rstrip())
    return "\n".join(lines)


def report(expression: str, start: datetime, count: int) -> dict:
    schedule = parse(expression)
    runs = next_runs(schedule, start, count)
    return {
        "expression": schedule.raw,
        "description": describe(schedule),
        "from": start.isoformat(),
        "next_runs": [moment.isoformat() for moment in runs],
        "confessions": confess(schedule, start),
        "calendar": calendar_view(schedule, start.year, start.month),
    }


def render_text(data: dict) -> str:
    lines = [
        "CRON CONFESSIONS",
        f"Expression : {data['expression']}",
        f"Plain words: {data['description']}",
        f"From       : {data['from']}",
        "",
        "Next runs:",
    ]
    if data["next_runs"]:
        lines.extend(f"  {moment}" for moment in data["next_runs"])
    else:
        lines.append("  (none in the next eight years)")
    lines.extend(["", "My confessions:"])
    lines.extend(f"  - {note}" for note in data["confessions"])
    lines.extend(["", data["calendar"]])
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Make a cron expression confess what it really does."
    )
    parser.add_argument("expression", help='five-field cron, e.g. "0 9 * * MON-FRI"')
    parser.add_argument(
        "--from",
        dest="start",
        default=DEFAULT_FROM.isoformat(),
        help="reference moment, ISO format (default 2026-01-01T00:00:00, "
        "fixed so output is deterministic)",
    )
    parser.add_argument("--count", type=int, default=5, help="next runs to show")
    parser.add_argument("--json", action="store_true", help="emit JSON instead")
    args = parser.parse_args(argv)
    try:
        start = datetime.fromisoformat(args.start)
        data = report(args.expression, start, max(1, args.count))
    except (CronError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
    else:
        sys.stdout.write(render_text(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
