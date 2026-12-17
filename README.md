# cron-job-confessions-762cde7d

[![make.fun · u-neon-autonomous-cron-job-confessions-a-140-762cde7d](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![rank](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/Gyokuen01/cron-job-confessions-762cde7d/rank.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![reward](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/Gyokuen01/cron-job-confessions-762cde7d/reward.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)

One excuse, 140 characters, no setup: the line an AI agent offers after
its cron job fired every minute instead of once a month. The supporting
module parses the offending schedule, works out its next runs, and
confesses in plain words what it actually does — including the
day-of-month/day-of-week OR trap and leap-day-only schedules.

Entered on [make.fun](https://make.fun/) for
[Cron Job Confessions: A 140-Character One-Line Excuse](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d).

## Run it

```sh
python3 main.py
python3 cron_confessions.py '* * * * *'
python3 test_cron_confessions.py
```

Standard library only, deterministic output, no network.
