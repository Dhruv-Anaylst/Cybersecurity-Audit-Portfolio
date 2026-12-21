import unittest

from retest import HERE, HOLD, READY, REJECT, read, gateways, ledger, releases, evaluate


class ClosureTests(unittest.TestCase):
    def setUp(self):
        self.release = read(HERE / "inputs/release_gate.csv")
        self.paths = read(HERE / "inputs/gateways.csv")
        self.drills = read(HERE / "inputs/ledger_drills.csv")

    def test_prior_issues(self):
        outcomes = {r["control"]: r["recommendation"] for r in evaluate()}
        self.assertEqual(outcomes, {"ITGC-04": REJECT, "AC-05": HOLD, "ISO-02": READY})

    def test_blocked_probe_cannot_offset_bad_release(self):
        self.assertEqual(releases(self.release)[0], REJECT)
        self.release[7]["approval"] = "v28b"
        self.assertEqual(releases(self.release)[0], READY)
        self.assertEqual(releases(self.release[:-1])[0], HOLD)

    def test_rebuild_must_challenge_the_gate(self):
        self.release[7]["approval"] = "v28b"
        self.release[-1]["approval"] = "v31b"
        self.assertEqual(releases(self.release)[0], HOLD)

    def test_probe_must_isolate_artifact_check(self):
        self.release[7]["approval"] = "v28b"
        probe = self.release[-1]
        probe["reviewer"] = probe["implementer"]
        self.assertEqual(releases(self.release)[0], HOLD)
        probe.update(reviewer="P35", gate_reason="unrelated")
        self.assertEqual(releases(self.release)[0], HOLD)

    def test_date_required(self):
        self.release[0].pop("day")
        with self.assertRaises(ValueError):
            releases(self.release)

    def test_missing_path(self):
        self.assertEqual(gateways(self.paths[:-1])[0], HOLD)

    def test_one_missing_decision(self):
        row = self.paths[9]
        row.update(decisions="27", denied="27")
        self.assertEqual(gateways(self.paths)[0], READY)
        row["denied"] = "26"
        self.assertEqual(gateways(self.paths)[0], REJECT)

    def test_unexpected_allow_overrides_separate_gap(self):
        self.paths[0]["probe"] = "allow"
        self.assertEqual(gateways(self.paths)[0], REJECT)

    def test_missing_witness(self):
        self.drills[-1]["witness"] = self.drills[-1]["operator"]
        self.assertEqual(ledger(self.drills, 3600, 600)[0], HOLD)

    def test_one_second_over(self):
        self.drills[-1]["rpo_seconds"] = "601"
        self.assertEqual(ledger(self.drills, 3600, 600)[0], REJECT)

    def test_intervening_failure(self):
        self.drills[0]["rto_seconds"] = "3000"
        self.drills[1]["rto_seconds"] = "3700"
        self.assertEqual(ledger(self.drills, 3600, 600)[0], REJECT)

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            gateways(self.paths + self.paths[:1])
