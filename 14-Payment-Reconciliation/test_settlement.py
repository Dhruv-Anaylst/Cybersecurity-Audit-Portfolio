"""Boundary tests for synthetic three-way reconciliation."""
import sqlite3
import unittest

from run import read, reconcile


class SettlementReview(unittest.TestCase):
    def setUp(self):
        self.data = read()

    def decision(self, merchant, movement, **kwargs):
        rows, _ = reconcile(self.data, **kwargs)
        return next(r for r in rows if (r["merchant"], r["movement"]) == (merchant, movement))

    def test_offset_amounts_and_count_tie(self):
        rows, totals = reconcile(self.data)
        usd = next(r for r in totals if r["currency"] == "USD")
        for src in ("platform","processor","ledger"):
            self.assertEqual(usd[src+"_minor"], 30100)
            self.assertEqual(usd[src+"_rows"], 6)
        diffs = [r["ledger_less_platform_minor"] for r in rows if r["merchant"] == "US01"]
        self.assertEqual((sum(diffs),sum(map(abs,diffs))), (0,4600))

    def test_valid_refund_signed_once(self):
        r = self.decision("US01","R01")
        self.assertEqual((r["decision"],r["platform_minor"]), ("Matched",-2500))

    def test_refund_cannot_exceed_capture(self):
        self.data["platform"][1]["amount_minor"] = "10001"
        with self.assertRaisesRegex(ValueError, "refund"):
            reconcile(self.data)

    def test_cumulative_refund_limit_uses_exclusive_cutoff(self):
        original = reconcile(self.data)
        second = dict(self.data["platform"][1], id="A99", movement="R99",
                      amount_minor="8000", at="2026-10-02T00:00:00Z", due="2026-10-03T00:00:00Z")
        self.data["platform"].append(second)
        self.assertEqual(reconcile(self.data), original)
        with self.assertRaisesRegex(ValueError, "refund"):
            reconcile(self.data, cutoff="2026-10-02T00:00:01Z")

    def test_excluded_merchant_and_batch_cannot_invalidate_refunds(self):
        original = reconcile(self.data)
        refund = self.data["platform"][1]
        self.data["platform"].extend([
            dict(refund, id="A90", merchant="LAB1", parent="missing"),
            dict(refund, id="A91", batch="B929", parent="missing"),
        ])
        self.assertEqual(reconcile(self.data), original)

    def test_parent_from_wrong_merchant_cannot_resolve_refund(self):
        self.data["platform"][0]["merchant"] = "EU01"
        self.data["platform"][0]["movement"] = "C99"
        self.data["platform"][1]["parent"] = "C99"
        with self.assertRaisesRegex(ValueError, "refund"):
            reconcile(self.data)

    def test_posting_before_platform_event(self):
        self.data["ledger"][0]["at"] = "2026-09-29T12:00:00Z"
        self.assertEqual(self.decision("US01","C01")["decision"], "Sequence exception")

    def test_clearing_before_platform_event(self):
        self.data["processor"][0]["at"] = "2026-09-30T07:59:59Z"
        self.assertEqual(self.decision("US01","C01")["decision"], "Sequence exception")

    def test_first_posting_controls_sequence_even_if_later_duplicate_is_valid(self):
        self.data["ledger"][4]["at"] = "2026-09-30T10:00:30Z"
        row = self.decision("US01","C04")
        self.assertEqual(row["decision"], "Sequence exception")
        self.assertLess(row["first_post"], row["processor_at"])
        self.assertLess(row["processor_at"], row["last_post"])
        self.assertEqual(row["n_ledger"], 2)

    def test_same_second_allowed(self):
        at = self.data["platform"][0]["at"]
        self.data["processor"][0]["at"] = self.data["ledger"][0]["at"] = at
        self.assertEqual(self.decision("US01","C01")["decision"], "Matched")

    def test_missing_and_duplicate(self):
        self.assertEqual(self.decision("US01","C04")["n_ledger"],2)
        self.assertEqual(self.decision("US01","C05")["decision"],"Missing posting")

    def test_currency_is_not_an_amount_delta(self):
        r = self.decision("EU01","C01")
        self.assertEqual(r["decision"],"Currency mismatch")
        self.assertIsNone(r["ledger_less_platform_minor"])

    def test_cutoff_exclusive(self):
        self.assertEqual(self.decision("EU01","C07",cutoff="2026-10-02T02:30:00Z")["decision"],"Pending")
        self.assertEqual(self.decision("EU01","C07",cutoff="2026-10-02T02:30:01Z")["decision"],"Matched")

    def test_exact_deadline(self):
        self.assertEqual(self.decision("EU01","C11")["decision"],"Late posting")
        self.data["ledger"][10]["at"] = "2026-10-01T04:00:00Z"
        self.assertEqual(self.decision("EU01","C11")["decision"],"Matched")

    def test_unmatched_keys_retained_on_both_sides(self):
        self.assertEqual(self.decision("EU01","C08")["decision"],"Missing processor")
        self.assertEqual(self.decision("EU01","C10")["decision"],"Unlinked downstream")

    def test_invalid_amount(self):
        self.data["processor"][0]["net_minor"] = "1.01"
        with self.assertRaises(ValueError):
            reconcile(self.data)

    def test_duplicate_processor_movement_rejected(self):
        self.data["processor"].append(dict(self.data["processor"][0],id="P99"))
        with self.assertRaises(sqlite3.IntegrityError):
            reconcile(self.data)

    def test_reference_reuse(self):
        self.assertEqual(self.decision("US01","C01")["records"],"A01 L01 P01")
        self.assertEqual(self.decision("EU01","C01")["records"],"A07 L07 P07")
