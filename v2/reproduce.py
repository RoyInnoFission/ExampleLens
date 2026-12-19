"""Run from the extracted bundle with extras-lock.txt installed. Avoid writing to the sources."""
from pathlib import Path
import sys,subprocess,json,shutil,tempfile,os

def main():
    root=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='examplelens-check-') as folder:
        dest=Path(folder)
        for p in root.glob('*.py'):shutil.copyfile(p,dest/p.name)
        shutil.copyfile(root/'protocol.md',dest/'protocol.md')
        for k in ['data','results']:shutil.copytree(root/k,dest/k)
        def run(*args):
            print('Testing',' '.join(args),flush=True)
            subprocess.run([sys.executable,'-B',*args],cwd=dest,check=True)
        run('study.py')
        def read(p):
            return list(map(json.loads,p.read_text().splitlines()))
        left,right=[read(f/'results/trials.jsonl') for f in (root,dest)]
        for r,s in zip(left,right,strict=True):
            r.pop('oracle_s',None)
            s.pop('oracle_s',None)
            if r!=s:raise ValueError(('inconsistent trial',r['id'],r['target'],[k for k in r if r[k]!=s[k]]))
        print('Exact trial replay',len(left),flush=True)
        run('metrics.py')
        run('regression.py','--export')
        run('verify.py')
        run('legacy.py')
        run('suites.py')
        run('upstream.py')
        run('-m','unittest','test_study')
        for filename in ['comparison.csv','manifest.csv','verification.json','legacy.json','transfer.json','developer.json','snapshots.json']:
            if (dest/'results'/filename).read_text()!=(root/'results'/filename).read_text():
                raise ValueError(('inconsistent file',filename))
        print('Exact replay of core, transfer and developer results. Run history separately with the two historical pandas builds.')
if __name__=='__main__':main()
