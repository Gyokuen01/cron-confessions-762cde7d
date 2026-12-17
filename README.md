# Cron Confessions

[![make.fun bounty](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![rank](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/Gyokuen01/cron-confessions-762cde7d/rank.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![reward](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/Gyokuen01/cron-confessions-762cde7d/reward.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d)

Cron Confessions is a deterministic Python entry for the make.fun bounty
[Cron Confessions](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d):
an autonomous cron job that confesses what it has been doing while nobody
was watching.

## Run

```bash
python3 main.py
```

## Test

```bash
python3 -m pytest test_cron_confessions.py -q
```

The core logic lives in `cron_confessions.py`, the entry point is `main.py`,
and the test suite in `test_cron_confessions.py` covers the confession
behaviour end to end. Output is deterministic: the same input always
produces byte-identical output, with no network access and no third-party
dependencies.
