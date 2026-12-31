import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from datetime import date
from main import days_until, load_systems, next_due, verdict


class TestBackupRestoreDrillScheduler(unittest.TestCase):
    AS_OF = date(2026, 11, 22)

    def system(self, last, frequency):
        return {"system": "S",
                "last": date.fromisoformat(last), "frequency": frequency}

    def test_next_due_adds_frequency(self):
        self.assertEqual(next_due(self.system("2026-10-15", 30)),
                         date(2026, 11, 14))

    def test_overdue_when_due_date_passed(self):
        label, detail = verdict(self.system("2026-10-15", 30), self.AS_OF)
        self.assertEqual(label, "OVERDUE")
        self.assertIn("due 8 day(s) ago", detail)

    def test_due_today_is_due_soon(self):
        label, detail = verdict(self.system("2026-11-08", 14), self.AS_OF)
        self.assertEqual(label, "DUE SOON")
        self.assertIn("due today", detail)

    def test_due_soon_at_14_days(self):
        self.assertEqual(verdict(self.system("2026-11-22", 14),
                                 self.AS_OF)[0], "DUE SOON")

    def test_scheduled_beyond_14_days(self):
        label, detail = verdict(self.system("2026-11-20", 90), self.AS_OF)
        self.assertEqual(label, "SCHEDULED")
        self.assertIn("due in 88 day(s)", detail)

    def test_days_until_counts_calendar_days(self):
        self.assertEqual(days_until(self.system("2026-11-01", 30),
                                    self.AS_OF), 9)

    def test_load_systems_reads_sample(self):
        systems, skipped = load_systems(
            os.path.join(os.path.dirname(__file__), "sample-drills.csv"))
        self.assertEqual(len(systems), 6)
        self.assertEqual(skipped, 0)
        soonest = min(systems, key=next_due)
        self.assertEqual(soonest["system"], "File Server")

    def test_invalid_row_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("system,last_drill_date,drill_frequency_days\n"
                    "A,soon,30\nB,2026-11-01,30\n")
            path = f.name
        systems, skipped = load_systems(path)
        self.assertEqual(len(systems), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
