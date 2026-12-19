"""Emit and run snapshot regression tests for every exhaustively found witness."""
import json,sys,unittest,warnings
from pathlib import Path
import numpy as np
from targets import TASKS,evaluate

OUT=Path('results')
def export():
    tests=[{k:r[k] for k in ('id','target','witness','expected','minimum')}
           for r in map(json.loads,(OUT/'trials.jsonl').read_text().splitlines()) if r.get('witness')]
    (OUT/'snapshots.json').write_text(json.dumps(tests,indent=1))
    print(len(tests),'snapshots generated')

def check(r,alternate=False):
    x=np.asarray(r['witness'],float)
    expected=np.asarray(r['expected'],float)
    actual=evaluate(TASKS[r['target']],x,alternate)
    if expected.shape!=actual.shape or not np.allclose(expected,actual,rtol=1e-7,atol=1e-10,equal_nan=True):
        raise AssertionError(f"Setting changed for {r['target']} on {x!r}: {actual!r} vs {expected!r}")

class Snapshots(unittest.TestCase):
    pass

def suite():
    def run(r):
        def test(self):
            check(r)
            with self.assertRaises(AssertionError):check(r,True)
        return test
    for r in json.loads((OUT/'snapshots.json').read_text()):
        setattr(Snapshots,'test_change_%04d'%r['id'],run(r))
    return unittest.defaultTestLoader.loadTestsFromTestCase(Snapshots)

if __name__=='__main__':
    if '--export' in sys.argv:export()
    warnings.simplefilter('ignore')
    res=unittest.TextTestRunner(verbosity=0).run(suite())
    sys.exit(not res.wasSuccessful() or res.testsRun==0)
