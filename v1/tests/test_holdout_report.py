import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("pandas"), "requires transfer dependencies")
class HoldoutReportTests(unittest.TestCase):
    def test_bootstrap_uses_input_units(self):
        from examplelens.holdout_report import summary, OPS

        def trial(hit):
            return {"rows": [{"hits": dict.fromkeys(OPS, hit), "attempts": []}]}
        fixed = {"7219": trial(1)}
        varied = {"7219": trial(1), "7220": trial(None)}
        methods = dict(adaptive=fixed, open_loop=fixed, varied=varied)
        g = summary([dict(dataset="fresh", key="k")], methods, "fresh")
        self.assertEqual(g["interval"], [50., 50.])
        self.assertEqual(g["pp"], 50.)
        self.assertEqual(g["arms"]["varied"]["span"], [0, 12])
        self.assertEqual(g["arms"]["varied"]["curve"], [6., 6., 6., 6.])
        self.assertEqual(g["arms"]["varied"]["noncount"], 5.5)

    def test_export_matches_report(self):
        import csv
        from examplelens.holdout_report import DIR, GROUPS, LABELS, OPS, PROBS, read
        if not (DIR/"summary.json").exists():
            self.skipTest("No saved holdout summary")
        result = read(DIR/"summary.json")
        with (DIR / "first-hits.csv").open(encoding="utf8", newline="") as f:
            rows = list(csv.DictReader(f))
        for group in GROUPS:
            g = result["groups"][group]
            for k in LABELS:
                subset = [r for r in rows if r["dataset"] == group and r["method"] == k]
                runs = 10 if k in PROBS else 1
                self.assertEqual(len(subset), g["n"]*runs)
                self.assertEqual(len(set((r["run"], r["input_id"]) for r in subset)), len(subset))
                for t in range(1, 5):
                    solved = sum(int(r[op] or 5) <= t for r in subset for op in OPS)
                    self.assertEqual(solved/runs, g["arms"][k]["curve"][t-1])
                self.assertAlmostEqual(sum(g["arms"][k]["ops"].values()), solved/runs)
