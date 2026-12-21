"""Regression, edge-case and negative tests. Every mutation is in memory or temporary."""
import sqlite3
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import audit
import engine
import report


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.refs = engine.load(self.db)
        self.tests = engine.procedures()

    def result(self, control, unit):
        rows = engine.evaluate(self.db, self.tests, self.refs)
        return next(r for r in rows if report.key(r) == (control, unit))["status"]

    def test_complete_pack(self):
        results = engine.evaluate(self.db, self.tests, self.refs)
        self.assertEqual((len(self.refs), len(self.tests), len(results)), (92, 23, 120))
        self.assertEqual(Counter(r["status"] for r in results), {"Pass":99, "Fail":15, "Review":6})

    def test_payload_hash_mismatch(self):
        with patch.object(engine, "manifest", return_value="changed"):
            with self.assertRaisesRegex(ValueError, "manifest"):
                engine.load(self.db)

    def test_unexpected_enum_or_time(self):
        for raw, kind in [("true","bit"), ("allow ","allow/deny"), ("2026-02-30","date"),
                          ("2026-07-01T00:00:00Z","event"), ("2026-03-31T23:59:59Z","event"),
                          ("2026-04-03T12:00:00+01:00","time"), ("=formula",""), ("","")]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                engine.value(raw, kind, "field")

    def test_broken_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE decisions SET session='S99' WHERE id='Q01'")

    def test_invalid_recovery_sequence(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE restores SET ready_at=recovery_point WHERE id='R02'")

    def test_duplicate_approval_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO approvals SELECT 'J99',ticket,artifact,approver,approved_at "
                            "FROM approvals WHERE id='J01'")

    def test_denominator_loss(self):
        self.db.execute("DELETE FROM decisions WHERE id='Q01'")
        with self.assertRaisesRegex(ValueError, "AC-04"):
            engine.evaluate(self.db, self.tests, self.refs)

    def test_revocation_and_expiry_are_independent(self):
        self.assertEqual(self.result("AC-04","Q04"), "Pass")
        self.assertEqual(self.result("AC-05","Q04"), "Fail")

    def test_expiry_exact_boundary(self):
        self.db.execute("UPDATE decisions SET decision='allow' WHERE id='Q02'")
        self.assertEqual(self.result("AC-04","Q02"), "Fail")

    def test_revocation_exact_boundary(self):
        self.db.execute("UPDATE decisions SET decision='allow' WHERE id='Q07'")
        self.assertEqual(self.result("AC-05","Q07"), "Fail")

    def test_session_limit(self):
        self.assertEqual(self.result("AC-03","S01"), "Pass")
        self.db.execute("UPDATE sessions SET expires_at='2026-06-01T09:15:01Z' WHERE id='S01'")
        self.assertEqual(self.result("AC-03","S01"), "Fail")

    def test_admin_approval(self):
        self.assertEqual(self.result("AC-02","U04"), "Review")
        self.db.execute("UPDATE principals SET approved_by=owner WHERE id='U04'")
        self.assertEqual(self.result("AC-02","U04"), "Fail")

    def test_inherited_and_combined_settings(self):
        for unit in ("B01", "B03"):
            self.assertEqual(self.result("AWS-01",unit), "Pass")
        self.assertEqual(self.result("AWS-01","B04"), "Fail")

    def test_qualifying_trail_freshness(self):
        self.assertEqual(self.result("AWS-04","A02"), "Fail")
        self.db.execute("UPDATE trails SET last_delivery='2026-06-30T23:00:00Z' WHERE id='T02'")
        self.assertEqual(self.result("AWS-04","A02"), "Pass")

    def test_no_qualifying_trail(self):
        self.db.execute("UPDATE trails SET logging=0 WHERE id='T02'")
        self.assertEqual(self.result("AWS-03","A02"), "Fail")
        self.assertEqual(self.result("AWS-04","A02"), "Review")

    def test_latest_restore_and_independent_recovery_objectives(self):
        self.assertEqual(self.result("ISO-02","V02"), "Fail")
        self.assertEqual(self.result("ISO-03","V02"), "Pass")
        self.db.execute("DELETE FROM restores WHERE id='R03'")
        self.assertEqual(self.result("ISO-02","V02"), "Pass")

    def test_absent_exercise_retains_service(self):
        self.db.execute("DELETE FROM restores WHERE service_id='V04'")
        for n in range(1,6):
            self.assertEqual(self.result(f"ISO-0{n}","V04"), "Review")

    def test_context_override(self):
        self.assertEqual(self.result("LIN-01","H02/office"), "Pass")
        self.assertEqual(self.result("LIN-01","H02/bastion"), "Fail")
        self.db.execute("DELETE FROM ssh WHERE id='X04'")
        self.assertEqual(self.result("LIN-01","H02/bastion"), "Review")

    def test_inventory_retains_missing_collector(self):
        self.assertEqual(self.result("LIN-04","H04"), "Review")
        self.assertEqual(self.result("LIN-03","H03"), "Pass")
        self.assertEqual(self.result("LIN-04","H03"), "Fail")

    def test_release_grain(self):
        naive = self.db.execute("SELECT count(*) FROM deployments JOIN approvals USING(ticket) "
                                "WHERE environment='production'").fetchone()[0]
        self.assertEqual(naive, 12)
        self.assertEqual(self.db.execute("SELECT count(*) FROM releases").fetchone()[0], 11)
        self.assertEqual(self.result("ITGC-04","D10"), "Pass")
        self.assertEqual(self.result("ITGC-04","D06"), "Fail")
        self.assertEqual(self.result("ITGC-01","D06"), "Review")

    def test_equal_time_is_not_prior(self):
        self.db.execute("UPDATE approvals SET approved_at='2026-04-02T10:00:00Z' WHERE id='J01'")
        self.assertEqual(self.result("ITGC-01","D01"), "Fail")

    def test_emergency_and_offboarding_deadlines(self):
        self.assertEqual(self.result("ITGC-03","D04"), "Pass")
        self.assertEqual(self.result("ITGC-03","D08"), "Fail")
        self.assertEqual(self.result("ITGC-05","E02"), "Pass")
        self.db.execute("UPDATE disablements SET disabled_at='2026-06-11T18:00:01Z' WHERE id='Z02'")
        self.assertEqual(self.result("ITGC-05","E02"), "Fail")

    def test_replay_rollback(self):
        rows = engine.evaluate(self.db, self.tests, self.refs)
        changes = report.scenario(self.db, rows, self.tests, self.refs)
        self.assertEqual(Counter(r["baseline"] for r in changes), {"Fail":4,"Review":2})
        self.assertEqual(engine.evaluate(self.db, self.tests, self.refs), rows)


class ReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs, cls.snapshot = audit.build()

    def test_risk_bands(self):
        for a,b,band in [(1,4,"Low"),(1,5,"Medium"),(3,3,"Medium"),
                         (2,5,"High"),(4,4,"High"),(4,5,"Critical")]:
            self.assertEqual(report.rating(a,b), (a*b,band))
        for v in (-1,0,6):
            with self.assertRaises(ValueError):
                report.rating(v,5)

    def test_management_mapping(self):
        plans = engine.read_csv(engine.RISK / "treatments.csv")
        requests = self.snapshot["requests"]
        for p,q in [(plans[:-1],requests),(plans,requests[:-1]),(plans+[plans[0]],requests)]:
            with self.assertRaises(ValueError):
                report.reconcile(self.snapshot["results"],p,q)

    def test_due_dates(self):
        risks = self.snapshot["risks"]
        self.assertEqual(sum(r["overdue_days"]>0 for r in risks),5)
        self.assertEqual(risks[0]["due"],"2026-05-19")
        self.assertEqual(risks[0]["overdue_days"],43)

    def test_deterministic_outputs(self):
        self.assertEqual(audit.build()[0],self.outputs)

    def test_stale_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output"
            path.write_text("old",encoding="utf8")
            self.assertEqual(audit.verify({path:"new"}),[path])
            self.assertEqual(audit.verify({path:"old"}),[])

    def test_embedded_snapshot(self):
        import json
        html = self.outputs[engine.WEB / "index.html"]
        raw = html.split('id="data">',1)[1].split('</script>',1)[0]
        self.assertEqual(json.loads(raw)["results"], self.snapshot["results"])
        self.assertNotIn("<",raw)
