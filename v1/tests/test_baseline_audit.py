import importlib.util
import json
import unittest


@unittest.skipUnless(importlib.util.find_spec("pandas"), "requires transfer dependencies")
class BaselineAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examplelens import baseline_audit
        cls.audit = baseline_audit

    def test_uniform_replays_default(self):
        a = self.audit
        for v in [(1.,), (1., 0., -5.), (0., 0.)]:
            args = (v, "random", a.vector_key(v))
            for old, replay in zip(a.candidates(*args),
                                   a.candidates(*args, zero_probs=a.PROBS["uniform"]), strict=True):
                a.np.testing.assert_array_equal(old, replay)

    def test_schedule_changes_only_added_cells(self):
        a = self.audit
        v = (1., 2., 3.)
        matrices = list(a.candidates(v, "random", "input", zero_probs=(1, 0, 1, 0)))
        self.assertEqual(len(matrices), 4)
        for i, m in enumerate(matrices):
            a.np.testing.assert_array_equal(m[0], v)
            self.assertEqual(a.np.isnan(m).sum(), int(i == 3))
            self.assertEqual(a.np.isnan(m[-1, 0]), i == 3)
            self.assertTrue(((m[1:] == 0) == (i % 2 == 0)).all())

    def test_reject_bad_schedule(self):
        for p in [(1,), (0, 1, 2, 0), (0, -0.1, 0, 0)]:
            with self.assertRaises(ValueError):
                list(self.audit.candidates((2.,), "random", "k", zero_probs=p))

    def test_first_success_and_exclusions(self):
        a = self.audit
        self.assertEqual(a.hit(["nonfinite", "hidden", "values", "values"]), 3)
        self.assertIsNone(a.hit(["hidden", "shape"]))
        h = {"any-x": 1, "sum-x": None, "all-x": 3, "min-x": 4}
        self.assertEqual(a.count_cases(h, ("any",), 3), 1)
        self.assertEqual(a.count_cases(h), 3)

    def test_saved_scores(self):
        a = self.audit
        path = a.OUT / "baseline-audit.json"
        if not path.exists():
            self.skipTest("No saved audit")
        data = json.loads(path.read_text(encoding="utf8"))
        runs = data["first_hits"]
        old = json.loads((a.OUT / "first-hits.json").read_text(encoding="utf8"))
        self.assertEqual(runs["uniform"], old["transfer"])
        expected = {f"{op}-{key}" for key in data["inputs"] for op in a.OPS}
        for name, scores in runs.items():
            self.assertEqual(len(scores), 10 if name in a.PROBS else 1)
            for hits in scores.values():
                self.assertEqual(set(hits), expected)
                for k, t in hits.items():
                    self.assertIn(t, (None, 1, 2, 3, 4))
                    if k.startswith("count-"):
                        self.assertEqual(t, 4)
                    elif name == "structured":
                        self.assertNotEqual(t, 4)
        self.assertEqual(a.report(data), (a.OUT / "baseline-audit.md").read_text(encoding="utf8"))
