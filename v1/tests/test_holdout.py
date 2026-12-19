import importlib.util
from itertools import product
import unittest


@unittest.skipUnless(importlib.util.find_spec("pandas"), "requires transfer dependencies")
class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examplelens import holdout, holdout_data, holdout_verify
        cls.h, cls.data, cls.verify = holdout, holdout_data, holdout_verify

    def test_changes_with_feedback(self):
        h = self.h
        vector = (-3., 2.)
        success = set(h.OPS) - {"min", "count"}
        m, _ = h.propose(vector, [success])
        other, _ = h.propose(vector, [set(h.OPS)-{"max", "count"}])
        fixed, _ = h.propose(vector, [success], False)
        self.assertLess(m[1, 0], min(vector))
        self.assertGreater(other[1, 0], max(vector))
        self.assertFalse(h.np.array_equal(m, fixed))
        self.assertEqual(h.classify(h.frames("min", m)), "values")

    def test_reject_bad_feedback(self):
        for history in [[{"unknown"}], [[], [], [], []]]:
            with self.assertRaises(ValueError):
                self.h.propose((0., 1.), history)

    def test_validator(self):
        h = self.h
        v = (-3., 2.)
        m, _ = h.propose(v, [])
        for p, val in [((0, 1), 99.), ((1, 0), h.np.nan), ((1, 1), 50.)]:
            bad = m.copy()
            bad[p] = val
            with self.assertRaises(ValueError):
                h.validate(bad, v, 1, "adaptive")
        with self.assertRaises(ValueError):
            h.validate(m, v, 4, "adaptive")

    def test_truth_and_extremes_small_grid(self):
        # Additional sanity check on development-scale numbers, separate from held-out data.
        h = self.h
        for v in product((-2., 0., 2.), repeat=2):
            r = dict(input=list(v), key=self.data.vector_key(v))
            for method in ("adaptive", "open_loop"):
                result = h.score(r, method)
                self.assertEqual(result["hits"]["any"], 1)
                self.assertEqual(result["hits"]["all"], 1)
                self.assertEqual(result["hits"]["count"], 4)
                for op in set(h.OPS)-{"count"}:
                    self.assertIn(result["hits"][op], (1, 2), (v, method, op))

    def test_independent_verifier(self):
        h = self.h
        for v in ((1., -1.), (0., 1., 2.), (0., 0., 0., 0.)):
            m, _ = h.propose(v, [[], [], []])
            kinds = {op: h.classify(h.frames(op, m)) for op in h.OPS}
            self.assertEqual(self.verify.check_groups({len(v): [(m, kinds)]}), 12)
            kinds["count"] = "hidden"
            with self.assertRaises(ValueError):
                self.verify.check_groups({len(v): [(m, kinds)]})

    def test_frozen_input_sets(self):
        if not (self.h.DIR / "inputs.json").exists():
            self.skipTest("No sealed dataset")
        rows = self.h.dataset()
        self.assertEqual(len(rows), 72)
        self.assertEqual(len({tuple(r["input"]) for r in rows}), 72)
        self.assertFalse({tuple(r["input"]) for r in rows} & self.data.previous())
        self.assertEqual(sum(r["dataset"] == "fresh" for r in rows), 48)
        self.assertEqual(len({r["group"] for r in rows if r["dataset"] == "banknote"}), 24)

    def test_saved_evidence(self):
        if not (self.h.DIR / "model-scores.json").exists():
            self.skipTest("No saved model scores")
        rows, methods, checked = self.verify.verify()
        self.assertEqual(checked, 72 * (2 + 4*(30+4)) * 12)
        self.assertEqual(len(methods), 9)
        for a, b in zip(methods["adaptive"]["7219"]["rows"], methods["open_loop"]["7219"]["rows"]):
            self.assertEqual(a["attempts"][0], b["attempts"][0])
            self.assertEqual(a["attempts"][3], b["attempts"][3])
