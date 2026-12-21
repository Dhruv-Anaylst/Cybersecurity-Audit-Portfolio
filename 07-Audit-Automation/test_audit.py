import unittest
from audit import render, score, validate


class AuditTests(unittest.TestCase):
    def test_bands(self):
        for a, b, band in [(1, 4, "Low"), (1, 5, "Medium"), (3, 3, "Medium"),
                           (2, 5, "High"), (4, 4, "High"), (4, 5, "Critical")]:
            self.assertEqual(score(a, b), (a*b, band))

    def test_invalid_ratings(self):
        for rating in ("bad", 0, 6):
            with self.assertRaises(ValueError):
                score(rating, 3)

    def test_missing_risk(self):
        with self.assertRaises(ValueError):
            validate([dict(Control="A", Status="Fail")], [])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            validate([dict(Control="A", Status="Pass")]*2, [])

    def test_unknown_status(self):
        with self.assertRaises(ValueError):
            validate([dict(Control="A", Status="Maybe")], [])

    def test_sample(self):
        page = render()
        self.assertEqual(page.count("<article "), 5)
        self.assertIn("<b>13</b>Passed", page)
        self.assertIn("<b>2</b>Awaiting evidence", page)
        self.assertLess(page.index("ISO-02"), page.index("AC-04"))
