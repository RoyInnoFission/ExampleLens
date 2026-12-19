import unittest
import importlib.util

@unittest.skipUnless(importlib.util.find_spec("pandas"), "requires transfer dependencies")
class ModelChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from examplelens import model_trial, model_report
        cls.trial = model_trial
        cls.report = model_report

    def test_decoding_and_scale(self):
        vector = (4., 1.)
        a,b,c,d = self.trial.decode(vector,"03\n40\n10\n22")
        self.assertEqual(a.tolist(), [[4.,1.],[0.,6.]])
        self.assertEqual(b[1,0],-6)
        self.assertEqual(c[1,1],0)
        self.assertTrue(self.trial.np.isnan(d[1,0]))
        self.assertEqual(d[1,1],2)

    def test_no_execution_or_repair(self):
        for text in ("01\n02\n03", "01\n02\n03\n04\n00", "01\n02\n03\n05",
                     "[]", "foo()", "01\n03\n00\n1", "0.1\n2.0"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.trial.decode((1.,3.),text)

    def test_preserved(self):
        for n in range(1,9):
            vector = tuple(range(n))
            cells = max(2,n)*(max(2,n)-1)
            for m in self.trial.decode(vector, "\n".join(["0"*cells]*4)):
                self.assertEqual(tuple(m[0,:n]),vector)
                self.assertEqual(m.shape,(max(2,n),)*2)

    def test_pairs(self):
        def case(i,j):
            def outcomes(n):
                return [{"kind": "values" if k == n else "hidden"} for k in range(4)]
            return {"attempts":{"structured":outcomes(i), "qwen":outcomes(j)}}
        rows = [case(0,2), case(1,9), case(9,3), case(9,9)]
        self.assertEqual(self.report.paired(rows),dict(both=1,structured_only=1,qwen_only=1,neither=1))
        self.assertFalse(self.report.solved(rows[0],"qwen",2))
        self.assertTrue(self.report.solved(rows[0],"qwen",3))

    def test_checkpoint_if_present(self):
        import json
        f = self.trial.LOG
        if not f.exists():
            self.skipTest("no model output")
        log = json.loads(f.read_text(encoding="utf-8"))
        for r in log["rows"]:
            self.assertEqual(r["prompt"],self.trial.prompt(r["input"]))
            self.assertEqual(len(self.trial.decode(r["input"],r["response"])),4)
