import sys,subprocess,os,json,re,time,zipfile,hashlib
from panel import ROOT,SRC,OUT,PROJECTS,MUTANTS,mutation,sha
def run_suite(k,idx):
    import pytest
    sys.path.insert(0,str(SRC/k))
    os.chdir(SRC/k)
    class Report:
        def __init__(self):self.outcomes={}
        def pytest_runtest_logreport(self,report):
            if report.when=='call' or report.outcome!='passed':
                self.outcomes[report.nodeid]=report.outcome
    monitor=Report()
    start=time.perf_counter()
    with mutation(idx):
        extra=['-p','pytest_mock.plugin','-p','_hypothesis_pytestplugin','--hypothesis-seed=137'] if k=='natsort' else []
        code=pytest.main(['-q','--tb=short','-p','no:cacheprovider',*extra,'.'],plugins=[monitor])
    rec=dict(project=k,idx=idx,code=int(code),seconds=time.perf_counter()-start,outcomes=monitor.outcomes)
    (OUT/f'suite-{k}-{idx}.json').write_text(json.dumps(rec,indent=1))
    sys.exit(code)
if __name__=='__main__':
    if len(sys.argv)==4:
        run_suite(sys.argv[2],int(sys.argv[3]))
    (ROOT/'.bench').mkdir(exist_ok=True)
    for k in PROJECTS:
        ids=[-1]+([i for i,m in enumerate(MUTANTS) if m[0]==k] if '--all' in sys.argv else [])
        for i in ids:
            dest=OUT/f'suite-{k}-{i}.json'
            if '--fresh' not in sys.argv and dest.exists() and json.loads(dest.read_text())['code'] in ([0] if i==-1 else [0,1]): continue
            if i!=-1 and json.loads((OUT/f'suite-{k}--1.json').read_text())['code']!=0:break
            p=subprocess.run([sys.executable,'-B',__file__,'worker',k,str(i)],cwd=ROOT,
               env=dict(os.environ,PYTHONHASHSEED='137',PYTHONUTF8='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'),
               capture_output=True,encoding='utf8',errors='replace',timeout=480)
            text=(p.stdout+p.stderr).replace(str(ROOT),'PROJECT')
            (ROOT/'.bench'/f'{k}-{i}.log').write_text(text,encoding='utf8')
            print(k,i,p.returncode,text[-220:],flush=True)
            if p.returncode not in [0,1] or (i==-1 and p.returncode):break
