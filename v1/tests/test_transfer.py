import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy") and importlib.util.find_spec("pandas"),
                     "requires requirements-transfer.txt")
class TransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examplelens import transfer
        cls.t = transfer

    def test_finite_only(self):
        np = self.t.np
        for a, b, category in [([1], [2], "values"), ([1], [np.nan], "nonfinite"),
                               ([1], [[1]], "shape"), ([np.nan], [np.nan], "hidden")]:
            self.assertEqual(self.t.classify((np.array(a), np.array(b))), category)

    def test_budget_preservation(self):
        np = self.t.np
        for x in [np.array([3.]), np.array([1, 2, 3]), np.array([1, np.nan])]:
            for method in ("random", "structured"):
                candidates = list(self.t.candidates(x, method, "t"))
                self.assertEqual(len(candidates), 4)
                for m in candidates:
                    self.assertEqual(m.shape, (max(2, len(x)),) * 2)
                    np.testing.assert_equal(m[0, :len(x)], x)

    def test_axes(self):
        m = self.t.np.array([[1., 2.], [4., 1.]])
        columns, rows = self.t.frames("sum", m)
        self.assertEqual(list(columns), [5, 3])
        self.assertEqual(list(rows), [3, 5])

    def test_reference(self):
        for op in self.t.OPS:
            self.t.frames(op, self.t.np.array([[0., 2.], [4., float("nan")]]))

    def test_sources(self):
        inputs, stats = self.t.examples()
        self.assertEqual(len(inputs), len(set(inputs)))
        self.assertEqual(stats["numeric_lines"] + stats["unsupported_lines"], stats["candidate_lines"])
        self.assertEqual(sum(map(len,inputs.values())), stats["numeric_lines"])

    def test_budget_pairing(self):
        result = self.t.run()
        for name in ("original", "transfer"):
            summary = self.t.summarize(result[name])
            self.assertEqual(summary["cases"], sum(summary["paired"].values()))
            for kind in ("random", "structured"):
                self.assertEqual(summary[kind]["trials"], 4 * summary["cases"])
        self.assertEqual(len(result["original"]), 30)
        self.assertEqual(len(result["transfer"]), len(self.t.OPS)*result["extraction"]["distinct_vectors"])
