"""Regression and boundary tests for effective access and exception handling."""
from collections import Counter
import unittest

from sod_engine import AS_OF, decisions, paths, read_inputs, waiver_decision


class EntitlementTests(unittest.TestCase):
    def setUp(self):
        self.data = read_inputs()

    def status(self, person, scope, rule):
        return waiver_decision(self.data, person, scope, rule, AS_OF)[0]

    def test_control_totals(self):
        routes = paths(self.data)
        self.assertEqual(len(routes), 19)
        self.assertEqual(len({(r["person"], r["scope"], r["function"]) for r in routes}), 18)
        self.assertEqual(Counter(r["status"] for r in decisions(self.data, routes)),
                         {"One side": 10, "Open": 5, "Monitored": 1})

    def test_duplicate_paths_are_preserved_but_one_exception(self):
        routes = paths(self.data)
        self.assertEqual(sum(r["person"] == "P11" and r["function"] == "F02"
                             for r in routes), 2)
        self.assertEqual(sum(r["person"] == "P11" and r["status"] == "Open"
                             for r in decisions(self.data, routes)), 1)

    def test_scope_intersection_and_grant_boundaries(self):
        routes = paths(self.data)
        self.assertEqual([(r["scope"], r["function"]) for r in routes if r["person"] == "P19"],
                         [("EU", "F02")])
        self.assertFalse(any(r["function"] == "F02" and r["person"] == "P17" for r in routes))

    def test_split_entities_do_not_conflict(self):
        rows = decisions(self.data, paths(self.data))
        self.assertEqual({r["status"] for r in rows if r["person"] == "P12"}, {"One side"})

    def test_disabled_person_or_intermediate_node(self):
        self.data["directory"]["G07"]["active"] = "0"
        self.assertFalse(any(r["person"] in ("P19", "P20") for r in paths(self.data)))

    def test_shared_path_survives_direct_removal(self):
        remaining = lambda removed: any(r["person"] == "P11" and r["function"] == "F02"
                                        for r in paths(self.data, removed=removed))
        self.assertTrue(remaining(["E03"]))
        self.assertTrue(remaining(["E02"]))
        self.assertFalse(remaining(["E02", "E03"]))

    def test_cycle_fails_closed(self):
        self.data["grants"]["E25"]["target"] = "G03"
        with self.assertRaisesRegex(ValueError, "Cycle"):
            paths(self.data)

    def test_unknown_target_rejected(self):
        self.data["grants"]["E02"]["target"] = "missing"
        with self.assertRaisesRegex(ValueError, "endpoint"):
            paths(self.data)

    def test_waiver_stop_is_exclusive(self):
        self.assertEqual(self.status("P14", "EU", "SD03"), "Open")
        self.data["waivers"]["W02"]["stop"] = "2026-10-01"
        self.assertEqual(self.status("P14", "EU", "SD03"), "Monitored")

    def test_invalid_independence(self):
        self.assertEqual(self.status("P16", "US", "SD02"), "Open")

    def test_scope_specific_waiver(self):
        self.assertEqual(self.status("P15", "EU", "SD04"), "Open")

    def test_monitoring_age_boundary(self):
        self.data["monitoring"]["M05"]["reviewed"] = "2026-09-23"
        self.assertEqual(self.status("P18", "US", "SD03"), "Monitored")
        self.data["monitoring"]["M05"]["reviewed"] = "2026-09-22"
        self.assertEqual(self.status("P18", "US", "SD03"), "Open")

    def test_review_evidence_missing(self):
        del self.data["monitoring"]["M01"]
        self.assertEqual(self.status("P13", "US", "SD02"), "Review")

    def test_overlapping_waivers(self):
        self.data["waivers"]["W06"] = dict(self.data["waivers"]["W01"], id="W06")
        self.assertEqual(self.status("P13", "US", "SD02"), "Review")

    def test_no_reviewed_transactions_or_open_exceptions(self):
        proof = self.data["monitoring"]["M01"]
        proof["unresolved"] = "1"
        self.assertEqual(self.status("P13", "US", "SD02"), "Open")
        proof.update(unresolved="0", transactions="0")
        self.assertEqual(self.status("P13", "US", "SD02"), "Review")
