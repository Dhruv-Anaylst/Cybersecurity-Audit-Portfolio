import unittest

from model_review import gate, outputs, population, read, summarize


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.raw = read()
        self.rows, self.exclusions = population(self.raw)

    def test_maturity_ignores_early_labels(self):
        self.assertEqual(len(self.rows), 48)
        self.assertIn("M50", [item["record"] for item in self.exclusions])

    def test_day_seven_included(self):
        self.raw[0]["day"] = "2026-08-24"
        self.raw[0]["verified_on"] = "2026-08-31"
        self.assertEqual(len(population(self.raw)[0]), 48)

    def test_duplicate_pair(self):
        with self.assertRaises(ValueError):
            population(self.raw + self.raw[:1])

    def test_missing_mature_label(self):
        self.raw[0].update(label="", verified_on="")
        with self.assertRaises(ValueError):
            population(self.raw)

    def test_accuracy_and_urgent_misses(self):
        current = summarize(self.rows, "current", 50)
        candidate = summarize(self.rows, "candidate", 50)
        self.assertEqual((current["accuracy_pct"], candidate["accuracy_pct"]), ("75.0", "91.7"))
        self.assertEqual(gate(self.rows, "candidate", 50)["urgent_misses"], 2)
        self.assertEqual(gate(self.rows, "current", 50)["urgent_misses"], 0)

    def test_inclusive_score_boundary(self):
        self.assertEqual(gate(self.rows, "candidate", 42)["urgent_misses"], 0)
        self.assertEqual(gate(self.rows, "candidate", 43)["urgent_misses"], 1)

    def test_capacity_uses_peak(self):
        self.assertEqual(gate(self.rows, "candidate", 25)["peak_daily"], 7)
        self.assertEqual(gate(self.rows, "candidate", 26)["peak_daily"], 6)

    def test_empty_class(self):
        sample = [r for r in self.rows if not r["label"]]
        self.assertEqual(summarize(sample, "candidate", 50)["recall_pct"], "NA")
        self.assertEqual(gate(sample, "candidate", 50)["decision"], "Hold")

    def test_paired_disagreements(self):
        edits = outputs(self.raw)["disagreements.csv"]
        self.assertEqual(len(edits), 12)
        self.assertEqual([r["record"] for r in edits if r["effect"] == "Regression"], ["M02", "M26"])

    def test_feasible_set(self):
        sweep = outputs(self.raw)["thresholds.csv"][1:]
        self.assertEqual([r["threshold"] for r in sweep if r["decision"] != "Hold"], list(range(26, 43)))
