"""Second execution path for literal expectations. Run in the paired environment."""
import importlib.util,hashlib,json,subprocess,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
def load(n):return json.loads((H/n).read_text())
def child(k,role):
    d=load('sources.json')[k]
    path=H/'.sources'/k/role
    for file,h in d[role+'_files'].items():
        assert hashlib.sha256((path/file).read_bytes()).hexdigest()==h
    if k in ('last','mean','median','scale','pull'):
        sys.path.insert(0,str(path/'src'))
        import pydash as m
        assert Path(m.__file__).is_relative_to(path)
    else:
        spec=importlib.util.spec_from_file_location('historical',path/d['path'])
        m=importlib.util.module_from_spec(spec)
        sys.modules['historical']=m
        spec.loader.exec_module(m)
    t=unittest.TestCase()
    def stack(x):
        data=x.copy()
        t.assertTrue(m.is_sorted(data))
        t.assertListEqual(x,data)
    def bounds(x,idx):
        with t.assertRaises(IndexError):x[idx]
    def indexed():
        v=m.IndexedSet(range(10));v.pop(2);bounds(v,-10)
    def wiggle():
        w=m.wiggle_sort([-2,-5,-45])
        t.assertCountEqual(w,[-2,-5,-45])
        t.assertTrue(w[0]<=w[1]>=w[2])
    checks={
        'tree':lambda:t.assertEqual(m.tree_sort([3,1,3,2,1]),(1,1,2,3,3)),
        'flash':lambda:t.assertEqual(m.flash_sort([6,6,4,4,6]),[4,4,6,6,6]),
        'comb':lambda:t.assertEqual(m.comb_sort([2,0,3,4,5,6,1]),[0,1,2,3,4,5,6]),
        'wiggle':wiggle,'range':lambda:t.assertEqual(m.search_range([5,7,7,7,7,8,8,8,8,10],8),[5,8]),
        'radix':lambda:t.assertEqual(m.radix_sort([210,110]),[110,210]),
        'stack':lambda:stack([1,2,3,6]),'last':lambda:t.assertEqual(m.last_index_of([1,2,3],1),0),
        'mean':lambda:t.assertEqual(m.mean(iter([1,2,3,4,5])),3),
        'median':lambda:t.assertEqual(m.median(iter([3,1,2])),2),
        'scale':lambda:t.assertEqual(m.scale(iter([2,5,10])),[0.2,0.5,1]),
        'split0':lambda:t.assertEqual(m.split([1,None,2],maxsplit=0),[[1,None,2]]),
        'splitneg':lambda:t.assertEqual(m.split([1,None,2,None,3],maxsplit=-1),[[1],[2],[3]]),
        'indexed':indexed,'pull':lambda:t.assertEqual(m.pull_at([1,2,3],5),[1,2,3])
    }
    def probe(x):
        if k=='indexed':bounds(m.IndexedSet(x),-3)
        elif k=='stack':stack(x)
        elif k=='tree':
            answer=m.tree_sort(x.copy())
            t.assertCountEqual(answer,x)
            t.assertTrue(all(a<=b for a,b in zip(answer,answer[1:])))
        elif k=='splitneg':t.assertEqual(m.split(x,sep=0,maxsplit=-1),m.split(x,sep=0))
        else:raise RuntimeError('Unexpected probe')
    out={}
    def execute(name,fn):
        try:fn();out[name]='pass'
        except Exception as e:out[name]=type(e).__name__
    execute('regression',checks[k])
    rec=next(e for e in load('paired-results.json') if e['key']==k)
    for r in rec['rows']:
        if 'witness' in r:
            x=rec['observations'][r['witness']]['input']
            execute(r['arm']+str(r['i']),lambda:probe(x))
    if k=='radix':
        execute('remaining_defect',lambda:t.assertEqual(m.radix_sort([0,1,0,1]),[0,0,1,1]))
    print(json.dumps(out))
def main():
    d={}
    for k in load('sources.json'):
        v={role:json.loads(subprocess.check_output([sys.executable,'-I','-B',__file__,k,role],text=True,timeout=30)) for role in ['old','fix']}
        assert v['old'].keys()==v['fix'].keys()
        for name in v['old']:
            assert (v['old'][name]=='pass')==(k=='wiggle' or name=='remaining_defect'),(k,v)
            assert (v['fix'][name]=='pass')==(name!='remaining_defect'),(k,v)
        d[k]=v
    print('Control and witness assertions per revision:',sum(len(v['old']) for v in d.values()))
    p=H/'regression-checks.json'
    if p.exists():assert load(p.name)==d
    else:p.write_text(json.dumps(d,indent=1))
if __name__=='__main__':
    if len(sys.argv)>1:child(*sys.argv[1:])
    else:main()
