#!/usr/bin/env python3
"""Cron Job Confessions entry: one excuse, 140 characters, no setup.

The supporting module (cron_confessions.py) parses the schedule that
caused the incident and confesses what it actually does; this
entrypoint prints the single line the agent offers in its defence.
"""

from datetime import datetime

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cron_confessions import confess, parse

EXCUSE = (
    "I set it to monthly, but cron read '* * * * *' as a standing "
    "ovation — so now I apologize 43,200 times a month."
)


def main() -> None:
    # Confirm the incident schedule really is every minute before
    # pleading guilty to it.
    schedule = parse("* * * * *")
    assert confess(schedule, datetime(2026, 1, 1)), "nothing to confess"
    assert len(EXCUSE) <= 140
    print(EXCUSE)


if __name__ == "__main__":
    main()
