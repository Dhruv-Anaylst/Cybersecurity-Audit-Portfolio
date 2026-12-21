"""Boundary, provenance and independent reference-calculation tests."""
import random
import sqlite3
import unittest
from collections import Counter
from datetime import datetime, timedelta

from retention_engine import UTC, build, load, results


class TestRetention(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        load(self.db)

    def get(self, case, copy):
        return next(r for r in results(self.db) if (r["case_id"], r["copy_name"]) == (case, copy))

    def test_population_and_dispositions(self):
        rows = results(self.db)
        self.assertEqual(len(rows), 24)
        self.assertEqual(Counter(r["status"] for r in rows),
                         dict(Pass=7, Fail=6, Held=3, Pending=4, Review=4))

    def test_one_second_distinguishes_timely_purge(self):
        self.assertEqual(self.get("C01", "primary")["status"], "Pass")
        self.assertEqual(self.get("C01", "index")["reason"], "late_purge")

    def test_union_and_copy_scope(self):
        self.assertEqual(self.get("C02", "primary")["paused_seconds"], 17 * 86400)
        self.assertEqual(self.get("C02", "index")["paused_seconds"], 10 * 86400)
        self.assertEqual(self.get("C02", "primary")["reason"], "late_purge")

    def test_calendar_reference_for_generated_integer_day_intervals(self):
        # A separate, intentionally simple day-by-day model for 40 deterministic portfolios.
        # This oracle shares neither the SQL windowing nor the paused-time formula.
        rng = random.Random(106)
        start = datetime(2026, 7, 1)
        date_at = lambda day: (start + timedelta(days=day)).strftime(UTC)
        self.db.execute("DELETE FROM events WHERE case_id='C01'")
        for trial in range(40):
            self.db.execute("DELETE FROM holds WHERE case_id='C01'")
            blocked = set()
            for i in range(8):
                a = rng.randint(0, 65)
                b = a + rng.randint(1, 16)
                blocked.update(range(a, b))
                self.db.execute("INSERT INTO holds VALUES (?, 'C01','primary',?,?)",
                                (f"H{100+i}", date_at(a), date_at(b)))
            active = 0
            day = 0
            while active < 30:
                active += int(day not in blocked)
                day += 1
            with self.subTest(trial=trial):
                self.assertEqual(self.get("C01", "primary")["assessed_due_utc"], date_at(day))

    def test_hold_start_inclusive_and_release_exclusive(self):
        for stamp, reason in [("2026-08-25T00:00:00Z", "purge_during_hold"),
                              ("2026-09-01T00:00:00Z", "verified_removal")]:
            self.db.execute("UPDATE events SET at_time=? WHERE event_id='E13'", (stamp,))
            self.assertEqual(self.get("C06", "index")["reason"], reason)

    def test_late_hold_preserves_historical_breach(self):
        row = self.get("C04", "primary")
        self.assertEqual((row["hold_open"],row["paused_seconds"],row["reason"]),
                         (1, 0, "overdue_present"))
        self.assertEqual(self.get("C04", "archive")["status"], "Held")
        self.assertEqual(self.get("C04", "index")["holds"], "")

    def test_hold_starting_at_deadline_cannot_move_it(self):
        self.db.execute("UPDATE holds SET started_at='2026-08-31T00:00:00Z' WHERE hold_id='H05'")
        self.assertEqual(self.get("C04", "primary")["paused_seconds"], 0)
        self.assertEqual(self.get("C04", "index")["reason"], "purge_during_hold")

    def test_missing_read_keeps_copy_in_scope(self):
        self.assertEqual(self.get("C07", "index")["reason"], "missing_read")
        self.assertEqual(self.get("C06", "primary")["reason"], "stale_read")
        self.db.execute("DELETE FROM observations WHERE read_id='O01'")
        self.assertEqual(self.get("C01", "primary")["status"], "Review")

    def test_hold_violation_survives_missing_observation(self):
        self.db.execute("DELETE FROM observations WHERE read_id='O17'")
        self.assertEqual(self.get("C06", "index")["reason"], "purge_during_hold")

    def test_presence_conflict_and_requests(self):
        self.assertEqual(self.get("C03", "index")["reason"], "present_after_purge")
        self.assertEqual(self.get("C05", "primary")["reason"], "unproven_absence")
        self.assertEqual(self.get("C05", "index")["reason"], "overdue_present")
        self.assertEqual(self.get("C08", "index")["status"], "Pending")

    def test_hold_does_not_explain_absent_copy(self):
        self.assertEqual(self.get("C07", "archive")["status"], "Review")

    def test_observation_must_follow_receipt(self):
        self.db.execute("UPDATE events SET at_time='2026-09-30T23:59:59Z', "
                        "outcome='confirmed' WHERE event_id='E15'")
        self.assertEqual(self.get("C08", "index")["reason"], "read_not_after_purge")

    def test_database_integrity(self):
        for query in [
            "INSERT INTO events SELECT 'E99',case_id,copy_name,outcome,at_time "
            "FROM events WHERE event_id='E01'",
            "UPDATE events SET case_id='C99' WHERE event_id='E01'",
            "UPDATE holds SET released_at=started_at WHERE hold_id='H01'",
        ]:
            with self.subTest(query=query), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(query)

    def test_population_loss_stops_execution(self):
        self.db.execute("DELETE FROM policy WHERE rule_id='P01'")
        with self.assertRaisesRegex(ValueError, "24 distinct"):
            results(self.db)

    def test_determinism(self):
        self.assertEqual(build(), build())
