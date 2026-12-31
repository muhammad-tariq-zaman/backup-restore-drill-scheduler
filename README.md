# backup-restore-drill-scheduler

Schedule backup restore drills from a CSV: each system's next drill date is its last drill plus its frequency, flagged OVERDUE, DUE SOON within 14 days, or SCHEDULED.

Sample input is included (sample-drills.csv).

## How to run

```sh
python3 main.py sample-drills.csv --as-of 2026-11-22
```

## Example output

```
Restore drill schedule as of 2026-11-22: 6 systems
File Server: next drill 2026-11-14 - OVERDUE (drill was due 8 day(s) ago)
Database: next drill 2026-11-19 - OVERDUE (drill was due 3 day(s) ago)
Print Server: next drill 2026-11-22 - DUE SOON (drill is due today)
Web Server: next drill 2026-11-24 - DUE SOON (drill is due in 2 day(s))
Mail Server: next drill 2026-12-01 - DUE SOON (drill is due in 9 day(s))
ERP System: next drill 2027-02-18 - SCHEDULED (drill is due in 88 day(s))
2 overdue, 3 due soon, 1 scheduled.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
