"""Replay whole generated test suites on pristine source and every changed default."""
from panel import ROOT,OUT,PROJECTS,MUTANTS,mutation,sha,SRC
import json,sys,os,time,subprocess,collections
def run(i):
    import pytest
    class Monitor:
        outcomes={}
        def pytest_runtest_logreport(self,report):
            if report.when=='call' or report.outcome!='passed':
                self.outcomes[report.nodeid]=report.outcome
    plugin=Monitor()
    with mutation(i):
        rc=pytest.main(['-q','--tb=no','--import-mode=importlib','-p','no:cacheprovider','generated','typed'],plugins=[plugin])
    assert rc in [0,1],rc
    return plugin.outcomes

def main():
    files=sorted([*ROOT.glob('typed/*/test_subjects.py'),*ROOT.glob('generated/*/test_subjects.py')])
    assert len(files)==10
    for p in files:assert sha(p)==json.loads((p.parent/'record.json').read_text())['sha256']
    generated={}
    for i in [-1,-2,*range(len(MUTANTS))]:
        p=subprocess.run([sys.executable,'-B',__file__,str(i)],cwd=ROOT,env=dict(os.environ,PYTHONHASHSEED='137',PYTHONUTF8='1',
            PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'),capture_output=True,encoding='utf8',errors='replace',timeout=120)
        if p.returncode:raise RuntimeError(p.stdout[-800:]+p.stderr[-500:])
        generated[i]=json.loads(p.stdout.split('OUTCOME=')[-1])
    assert generated[-1]==generated[-2]
    assert all(g.keys()==generated[-1].keys() for g in generated.values())
    def killed(group):
        nodes=[n for n,v in generated[-1].items() if n.startswith(group) and v=='passed']
        return dict(passed=len(nodes),killed=[i for i in range(len(MUTANTS)) if any(generated[i][n]=='failed' for n in nodes)])
    scores={k:killed(k) for k in ['generated/test_lens',*[f'{d}/{s}/' for d in ('generated','typed') for s in range(7219,7224)]]}
    for k,s in scores.items():print(k,s['passed'],len(s['killed']),s['killed'])
    (OUT/'generated.json').write_text(json.dumps(dict(scores=scores,runs=generated),indent=1))
if __name__=='__main__':
    if len(sys.argv)>1:print('OUTCOME='+json.dumps(run(max(-1,int(sys.argv[1])))))
    else:main()
