import unittest

from examplelens.explorer import curve, matrix, prepare, render


def fixture():
    hit = {"kind": "values", "matrix": "[[1, 2], [0, 0]]"}
    miss = {"kind": "hidden", "matrix": "[[1, 2], [2, 1]]"}
    row = {"id": "one", "input": "[1, 2]", "api": "sum",
           "attempts": {"random": [miss, miss, hit, miss],
                        "structured": [miss, hit, miss, hit]}}
    data = dict(python="3", numpy="2", pandas="2", seed=7219, original=[row], transfer=[row])
    trials = {str(s): {"one": 3} for s in range(7219, 7229)}
    hits = {"original": trials, "transfer": trials}
    totals = [dict(seed=s, original=1, transfer=1) for s in range(7219, 7229)]
    return data, hits, totals


class ReportTests(unittest.TestCase):
    def test_cumulative(self):
        data = prepare(*fixture())
        self.assertEqual([r[1:3] for r in curve(data["transfer"])],
                         [(0, 0), (1, 0), (1, 1), (1, 1)])

    def test_stale_seed(self):
        data, hits, totals = fixture()
        hits["transfer"]["7219"]["one"] = 1
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            prepare(data, hits, totals)

    def test_special_values(self):
        self.assertEqual(matrix("[[True, False], [nan, -inf]]"), [[True, False], ["nan", "-inf"]])

    def test_single_file(self):
        data = prepare(*fixture())
        data["original"][0]["input"] = "</script><bad>"
        result = render(data)
        self.assertNotIn("<bad>", result)
        self.assertNotIn("<!--BENCHMARK-->", result)
        self.assertNotIn("<script src", result)
