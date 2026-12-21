"""Behavioral tests for the synthetic recovery exercise."""
from dataclasses import replace
from itertools import combinations
import unittest

from resilience_engine import assess, earliest, limiting_path, load, solve


class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.services, cases = load()
        cls.cases = {c.name: c for c in cases}
        cls.plans = {c.name: solve(cls.tasks, cls.services, c) for c in cases}

    def service(self, case, service="V02"):
        rows = assess(self.services, self.cases[case], self.plans[case])
        return next(row for row in rows if row["service_id"] == service)

    def test_each_schedule_honors_technical_dependencies_and_exclusive_crews(self):
        for plan in self.plans.values():
            for key, task in plan.tasks.items():
                slot = plan.timeline[key]
                self.assertEqual(slot.finish - slot.start, task.minutes)
                self.assertGreaterEqual(slot.finish, plan.lower_bound[key].finish)
                for needed in task.needs:
                    self.assertLessEqual(plan.timeline[needed].finish, slot.start)
            for first, second in combinations(plan.tasks.values(), 2):
                if first.pool == second.pool:
                    a, b = plan.timeline[first.name], plan.timeline[second.name]
                    self.assertTrue(a.finish <= b.start or b.finish <= a.start)

    def test_enumeration_rejects_circular_orders(self):
        ordered = self.plans["ORDER"]
        self.assertEqual((ordered.examined, ordered.feasible), (288, 12))
        self.assertIsNone(earliest(self.tasks, [("QL", "QD")]))

    def test_ordering_restores_settlement_but_ledger_is_dependency_bound(self):
        self.assertEqual(self.service("BASE")["ready_min"], 210)
        self.assertEqual(self.service("ORDER")["ready_min"], 70)
        self.assertEqual(self.service("ORDER")["capacity_delay_min"], 0)
        self.assertEqual(self.service("ORDER","V01")["outcome"], "Meets")
        self.assertEqual(self.service("LANE")["time_over_min"], 10)
        self.assertEqual(limiting_path(self.plans["LANE"].timeline, "QL"),
                         ["M", "N", "D", "QD", "QL"])

    def test_native_recovery_point_does_not_guarantee_joint_recovery(self):
        r = self.service("WARM")
        self.assertEqual((r["native_age_min"], r["common_age_min"]), (8,14))
        self.assertEqual((r["time_over_min"], r["loss_over_min"]), (0,4))
        self.assertEqual(r["outcome"], "Miss")

    def test_snapshot_change_has_no_timing_effect(self):
        self.assertEqual(self.plans["WARM"].timeline, self.plans["PAIR"].timeline)
        self.assertEqual(self.plans["ORDER"].timeline, self.plans["DATA"].timeline)
        self.assertEqual(self.service("DATA")["outcome"], "Miss")
        self.assertEqual(self.service("PAIR")["outcome"], "Meets")

    def test_exact_threshold_and_one_minute_late(self):
        for duration in (25,26):
            case = replace(self.cases["PAIR"], directory_minutes=duration)
            plan = solve(self.tasks, self.services, case)
            self.assertEqual(plan.timeline["QL"].finish, 35 + duration)

    def test_replay_buffer_helps_only_if_directory_is_ready(self):
        for directory, target in ((15,60),(25,65)):
            tasks = dict(self.tasks)
            tasks["M"] = replace(tasks["M"], minutes=13)
            tasks["L"] = replace(tasks["L"], minutes=27)
            case = replace(self.cases["PAIR"], directory_minutes=directory)
            self.assertEqual(solve(tasks, self.services, case).timeline["QL"].finish, target)

    def test_invalid_graph_is_rejected_before_search(self):
        for parent in ("UNKNOWN", "QL"):
            tasks = dict(self.tasks)
            tasks["N"] = replace(tasks["N"], needs=(parent,))
            with self.assertRaises(ValueError):
                solve(tasks, self.services, self.cases["ORDER"])

    def test_fixed_queue_conflict_is_reported(self):
        tasks = dict(self.tasks)
        tasks["QL"] = replace(tasks["QL"], queue=0)
        with self.assertRaisesRegex(ValueError, "No acyclic"):
            solve(tasks, self.services, self.cases["BASE"])

    def test_enumeration_limit_prevents_partial_results(self):
        with self.assertRaisesRegex(ValueError, "exceed"):
            solve(self.tasks, self.services, self.cases["ORDER"], limit=287)

    def test_input_insertion_order_does_not_change_solution(self):
        shuffled = dict(reversed(list(self.tasks.items())))
        self.assertEqual(solve(shuffled, self.services, self.cases["ORDER"]), self.plans["ORDER"])


if __name__ == "__main__":
    unittest.main()
