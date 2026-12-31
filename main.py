"""Schedule backup restore drills, from a CSV.

Usage: python3 main.py sample-drills.csv [--as-of YYYY-MM-DD]
The CSV holds: system, last_drill_date, drill_frequency_days. The
next drill is due on the last drill date plus the frequency in days.
A system is OVERDUE when its next drill date has passed, DUE SOON
when it falls within 14 days of --as-of (default: today), otherwise
SCHEDULED. Systems are listed by next drill date, soonest first.
Rows with a bad date or frequency are reported and skipped.
"""
import argparse
import csv
import sys
from datetime import date, timedelta

DUE_SOON_DAYS = 14


def load_systems(path):
    systems = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                last = date.fromisoformat(row["last_drill_date"].strip())
                frequency = int(row["drill_frequency_days"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            systems.append({
                "system": row["system"], "last": last,
                "frequency": frequency,
            })
    return systems, skipped


def next_due(system):
    return system["last"] + timedelta(days=system["frequency"])


def days_until(system, as_of):
    return (next_due(system) - as_of).days


def verdict(system, as_of):
    days = days_until(system, as_of)
    if days < 0:
        return ("OVERDUE", f"drill was due {abs(days)} day(s) ago")
    if days == 0:
        return ("DUE SOON", "drill is due today")
    if days <= DUE_SOON_DAYS:
        return ("DUE SOON", f"drill is due in {days} day(s)")
    return ("SCHEDULED", f"drill is due in {days} day(s)")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="restore drills CSV file")
    parser.add_argument("--as-of", default=None,
                        help="reference date YYYY-MM-DD (default: today)")
    args = parser.parse_args(argv)
    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    systems, skipped = load_systems(args.path)
    results = [(s, next_due(s), *verdict(s, as_of)) for s in systems]
    results.sort(key=lambda r: (r[1], r[0]["system"]))
    print(f"Restore drill schedule as of {as_of.isoformat()}: "
          f"{len(results)} systems")
    for system, due, label, detail in results:
        print(f"{system['system']}: next drill {due.isoformat()} - "
              f"{label} ({detail})")
    counts = {v: sum(1 for _, _, label, _ in results if label == v)
              for v in ("OVERDUE", "DUE SOON", "SCHEDULED")}
    print(f"{counts['OVERDUE']} overdue, {counts['DUE SOON']} due soon, "
          f"{counts['SCHEDULED']} scheduled.")
    if skipped:
        print(f"Skipped {skipped} row(s) with a bad date or frequency.",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
