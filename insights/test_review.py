"""Independent checks of the comparison and its boundary cases."""

import unittest

from . import review


class ReviewTests(unittest.TestCase):
    def test_which_movements(self):
        a, b, c, d = review.calculate()
        self.assertEqual(b.detail, "C04, C05")
        self.assertEqual(c.detail, "C02, C03, C04, C05")
        self.assertEqual([x.value for x in (a, b, c, d)], [0, 2, 4, 4])

    def test_balanced_split_still_fails_count(self):
        def row(k, n):
            return {
                "batch": "B930",
                "merchant": "US01",
                "currency": "USD",
                "movement": k,
                "kind": "capture",
                "amount_minor": n,
                "posted_minor": n,
            }

        rows = [row("A", 20), row("B", 10), row("B", 10)]
        ledger = [row("A", 10), row("A", 10), row("B", 20)]
        self.assertEqual([i.value for i in review.compare(rows, ledger)], [0, 2, 0, 2])
        with self.assertRaises(ValueError):
            review.compare(rows, ledger[:-1])
