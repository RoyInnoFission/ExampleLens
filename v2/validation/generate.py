import os,subprocess,sys,time,json,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
env=dict(os.environ,PYNGUIN_DANGER_AWARE='1',PYTHONHASHSEED='137',PYTHONDONTWRITEBYTECODE='1')
env['PYTHONPATH']=os.pathsep.join(str(ROOT/'.sources'/k) for k in ['thefuzz','more-itertools','natsort'])
typed='--typed' in sys.argv
bench=ROOT/('.typed' if typed else '.bench')
bench.mkdir(exist_ok=True)
shutil.copyfile(ROOT/'subjects.py',bench/'subjects.py')
for seed in range(7219,7224):
    dest=ROOT/('typed' if typed else 'generated')/str(seed)
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'record.json').exists() and '--fresh' not in sys.argv:continue
    args=['--project-path',str(bench),'--module-name','subjects','--output-path',str(dest),
          '--assertion-generation','SIMPLE','--maximum-search-time','15','--seed',str(seed)]
    if typed:
        args+=['--none-weight','0','--any-weight','0','--callable-argument-probability','0',
               '--use-master-worker','false','--subprocess-if-recommended','false',
               '--filter-assertions-in-subprocess','false']
    start=time.perf_counter()
    p=subprocess.run([str(Path(sys.executable).parent/'pynguin.exe'),*args],env=env,cwd=bench,
        capture_output=True,text=True,errors='replace',timeout=180)
    elapsed=time.perf_counter()-start
    log=(p.stdout+p.stderr).replace(str(ROOT),'PROJECT')
    (bench/f'{seed}.log').write_text(log,encoding='utf8')
    if p.returncode:
        print(log[-1300:]);sys.exit(p.returncode)
    test=dest/'test_subjects.py'
    assert test.exists()
    info={'seed':seed,'elapsed_s':elapsed,'sha256':hashlib.sha256(test.read_bytes()).hexdigest(),
          'n_tests':test.read_text(encoding='utf8').count('def test_')}
    (dest/'record.json').write_text(json.dumps(info,indent=2))
    print(info,flush=True)
