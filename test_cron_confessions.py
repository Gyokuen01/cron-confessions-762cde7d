"""Deterministic tests: fixed reference moments, no clock, no network."""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from cron_confessions import CronError, confess, next_runs, parse, report

HERE = Path(__file__).resolve().parent
START = datetime(2026, 1, 1, 0, 0)  # a Thursday


def test_weekday_morning_runs():
    runs = next_runs(parse("0 9 * * MON-FRI"), START, 3)
    assert [r.isoformat() for r in runs] == [
        "2026-01-01T09:00:00",
        "2026-01-02T09:00:00",
        "2026-01-05T09:00:00",
    ]


def test_dom_dow_or_trap_is_real_and_confessed():
    schedule = parse("0 0 1 * MON")
    runs = next_runs(schedule, START, 4)
    # Every Monday, even though day-of-month says the 1st: OR, not AND.
    # (1 Jan 00:00 itself is excluded: next runs are strictly after start.)
    assert [(r.month, r.day) for r in runs] == [(1, 5), (1, 12), (1, 19), (1, 26)]
    assert any("ORs them" in note for note in confess(schedule, START))


def test_leap_day_only():
    runs = next_runs(parse("30 4 29 2 *"), START, 2)
    assert [r.isoformat() for r in runs] == [
        "2028-02-29T04:30:00",
        "2032-02-29T04:30:00",
    ]
    notes = confess(parse("30 4 29 2 *"), START)
    assert any("29 February" in note for note in notes)


def test_impossible_date_never_runs():
    data = report("0 0 30 2 *", START, 5)
    assert data["next_runs"] == []
    assert any("never run" in note for note in data["confessions"])


def test_steps_ranges_lists_and_names():
    runs = next_runs(parse("*/15 9-10 * JAN,MAR *"), START, 5)
    assert [r.strftime("%H:%M") for r in runs] == [
        "09:00", "09:15", "09:30", "09:45", "10:00",
    ]


def test_alias_and_sunday_seven():
    assert next_runs(parse("@daily"), START, 1)[0].isoformat() == "2026-01-02T00:00:00"
    sunday = next_runs(parse("0 12 * * 7"), START, 1)[0]
    assert sunday.weekday() == 6


def test_every_minute_confession_and_year_count():
    notes = confess(parse("* * * * *"), START)
    assert any("1,440 times a day" in note for note in notes)
    assert any("525,600 times" in note for note in notes)


def test_short_month_skip_confession():
    notes = confess(parse("0 0 31 * *"), START)
    assert any("too short" in note and "February" in note for note in notes)


def test_bad_expressions_raise():
    for bad in ("", "0 9 * *", "99 9 * * *", "0 9 * FOO *", "*/0 * * * *",
                "0 9 5-2 * *"):
        try:
            parse(bad)
        except CronError:
            continue
        raise AssertionError(f"accepted bad expression: {bad!r}")


def test_cli_is_byte_identical_across_runs():
    command = [
        sys.executable, str(HERE / "cron_confessions.py"),
        "0 3 1 * MON", "--from", "2026-01-01T00:00:00", "--json",
    ]
    first = subprocess.run(command, capture_output=True, check=True).stdout
    second = subprocess.run(command, capture_output=True, check=True).stdout
    assert first == second
    payload = json.loads(first)
    assert payload["expression"] == "0 3 1 * MON"
    assert payload["next_runs"][0] == "2026-01-01T03:00:00"


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as error:
                failures += 1
                print(f"FAIL {name}: {error}")
    raise SystemExit(1 if failures else 0)
