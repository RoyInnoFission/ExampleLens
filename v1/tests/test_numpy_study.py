import ast
import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("numpy"), "install requirements-study.txt")
class AxisStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examplelens import numpy_study
        cls.study = numpy_study
        cls.rows = cls.study.collect()

    def test_accounting(self):
        s = self.study.summarize(self.rows)
        self.assertEqual(s["functions"], 33)
        self.assertEqual(s["prompts"], 197)
        self.assertEqual(len(set(r["id"] for r in self.rows)), len(self.rows))
        self.assertEqual(s["compared"] + sum(s["skipped"].values()), s["prompts"])
        self.assertEqual(s["reference_checked"], s["reference_matched"] +
                         s["skipped"].get("reference mismatch", 0))
        self.assertEqual(sum(s["repeat"].values()), sum(s["zero"].values()))
        self.assertEqual(sum(s["repeat"].values()), sum(s["paired_success"].values()))

    def test_assign(self):
        env = {}
        for stmt in ast.parse("a=np.arange(6).reshape(2,3);a[0][1]=10").body:
            self.study.assign(stmt, env)
        self.assertEqual(env["a"].tolist(), [[0,10,2],[3,4,5]])
        self.study.assign(ast.parse("a=unavailable()").body[0], env)
        self.assertNotIn("a",env)

    def test_distinction(self):
        np = self.study.np
        for x, expected in [([1,2],"hidden"), ([[1,2],[0,0]],"values"),
                            ([[1,2,3],[0,0,0]],"length")]:
            self.assertEqual(self.study.probe(np.sum, np.array(x), [], {})["kind"], expected)

    def test_skipped_inputs(self):
        for row in self.rows:
            if "base" in row:
                self.assertTrue(row["verified"])
            if "zero" in row:
                self.assertEqual(len(row["shape"]), 1)
                self.assertEqual(row["base"]["kind"], "hidden")
                self.assertIn("repeat",row)

    def test_report(self):
        html = self.study.page(self.rows, self.study.summarize(self.rows))
        self.assertEqual(html.count("<details "), len(self.rows))
        self.assertIn("Append zeros",html)
