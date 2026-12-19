import unittest
from examplelens.engine import analyze, parse, scan
from examplelens.study import evaluate, select_examples, synthetic
from examplelens.__main__ import report


class LensTests(unittest.TestCase):
    def test_unsupported(self):
        for s in ["foo(1)", "print(1)", "json.dumps(make())", "re.findall('xyz','x')",
                  "json.dumps(2, **{})", "pprint.pformat(1,width=999999)"]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                parse(s)

    def test_explicit(self):
        r = analyze("json.dumps({'b':0,'a':1},sort_keys=True)", "sort_keys")
        self.assertEqual(r["settings"], ["True", "False"])
        self.assertTrue(r["visible"])
        self.assertIsNone(r["suggestion"])

    def test_unresolved(self):
        r = analyze(r"re.findall(r'(\w+)=(\d+)', 'n=3')", "flags")
        self.assertFalse(r["visible"])
        self.assertIsNone(r["suggestion"])

    def test_hidden(self):
        r = analyze("json.dumps({'a':1,'b':2})", "sort_keys")
        self.assertFalse(r["visible"])
        self.assertTrue(r["suggestion"]["visible"])

    def test_reject_unknown_switch(self):
        with self.assertRaises(ValueError):
            analyze("json.dumps(1)", "compact")

    def test_scanner(self):
        rows = list(scan("Hi\n>>> print(json.dumps('abc',indent=4))\n```py\nx()\n```"))
        self.assertEqual(rows[0]["explicit_options"], ["indent"])
        self.assertIn("skipped", rows[1])
        self.assertEqual(len(rows), 2)

    def test_maxsplit(self):
        self.assertEqual(parse("re.split(',', 'a,b,c', 1)")[2], {"maxsplit": 1})

    def test_grid(self):
        calls = ["textwrap.wrap(" + repr(s) + ", width=6)"
                 for s in ["tea", "teapots", "tea-cup", "tea-cup teapots"]]
        targets = ["break_long_words", "break_on_hyphens"]
        self.assertEqual(select_examples(calls, targets, 0)["after"], 0)
        self.assertEqual(select_examples(calls[:3], targets, 1)["after"], 5)
        self.assertEqual(select_examples(calls[:3], targets, 2)["after"], 6)
        self.assertEqual(select_examples(calls, targets, 1)["selected"], [0, 3])

    def test_unmatched_grid(self):
        with self.assertRaises(ValueError):
            select_examples(["json.dumps(1)", "textwrap.wrap('tea')"], ["sort_keys"], 1)

    def test_fresh_seed(self):
        for call, target, expected in synthetic(seed=833, n=25):
            with self.subTest(call=call, target=target):
                self.assertEqual(analyze(call, target)["visible"], expected)

    def test_pilot(self):
        docs, generated, summary = evaluate()
        self.assertEqual(len(docs), 30)
        self.assertEqual(len({(r["call"], r["target"]) for r in generated}), 700)
        for r in docs + generated:
            self.assertEqual(r["expected_visible"], r["visible"], r["id"] if "id" in r else r["call"])
        html = report(docs, summary)
        self.assertEqual(html.count("<details "), 30)
        self.assertEqual(html.count('data-state="unresolved"'), 1)
