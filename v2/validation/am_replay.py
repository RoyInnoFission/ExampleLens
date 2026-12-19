"""Replay the two public TheFuzz suites intact against the same released package."""
from panel import ROOT,OUT,SRC,mutation,MUTANTS,sha
import zipfile,os,subprocess,sys,hashlib,json,unittest,importlib.util
CHECKSUMS={'original':'d194f3563005ddf5ef95a366ff47b2c708524542abc18e98fb55871af71ad782',
           'amplified':'648b01ec17928a75aa9021dab32759457d00e5e3297610937274527556389802'}
def prepare():
    (ROOT/'.bench').mkdir(exist_ok=True)
    with zipfile.ZipFile(ROOT/'ampyfier-public.zip') as z:
        for phase,expected in CHECKSUMS.items():
            name='test_thefuzz'+('_ampyfier' if phase=='amplified' else '')+'.py'
            path=next(p for p in z.namelist() if p.endswith('/thefuzz/'+name))
            b=z.read(path)
            assert hashlib.sha256(b).hexdigest()==expected
            (ROOT/'.bench'/name).write_bytes(b)

def run(phase):
    path=ROOT/'.bench'/('test_thefuzz'+('_ampyfier' if phase=='amplified' else '')+'.py')
    assert sha(path)==CHECKSUMS[phase]
    spec=importlib.util.spec_from_file_location('archived',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite=unittest.defaultTestLoader.loadTestsFromModule(module)
    class Result(unittest.TestResult):
        def __init__(self):
            super().__init__()
            self.passed=[]
        def addSuccess(self,test):
            self.passed.append(test.id())
            super().addSuccess(test)
    result=Result()
    suite.run(result)
    return dict(passed=result.passed,fail={t.id():e.strip().splitlines()[-1][:200] for t,e in result.failures+result.errors},
                skips=[t.id() for t,e in result.skipped],ran=result.testsRun)
def main():
    prepare()
    os.chdir(SRC/'thefuzz')
    outputs={}
    for phase in CHECKSUMS:
        first=run(phase)
        second=run(phase)
        stable=set(first['passed'])&set(second['passed'])
        record=dict(first=first,second=second,stable=sorted(stable),kills={})
        for i,m in enumerate(MUTANTS):
            if m[0]!='thefuzz':continue
            with mutation(i):r=run(phase)
            record['kills'][str(i)]=sorted(stable.intersection(r['fail']))
        outputs[phase]=record
        print(phase,first['ran'],len(stable),list(first['fail'].items())[:2],
              [i for i,v in record['kills'].items() if v],flush=True)
    (OUT/'ampyfier.json').write_text(json.dumps(outputs,indent=1))
if __name__=='__main__':main()
