"""Apply the post-hoc designs to every stable Study C output, without new executions."""
from common import *
from rounding import engine,frac,modes,reference
from analyze11 import performance,tables
import gzip
def replay():
    tests=read('decimal-bank.json')['challenge']
    g={op:[reference(t,op) for t in tests] for op in modes}
    pred={op:{'predictions':{}} for op in modes}
    for name,plan in read('synthesis-expanded.json').items():
        pool=plan['chosen'];k=len(pool)
        v=list(engine(pool+tests,frac).values())
        for op in modes:
            y=tuple(reference(t,op) for t in pool)
            assert y+tuple(g[op]) in v
            for e,tag in [(1,'clean'),(2,'always')]:
                possible=[q for q in v if sum(a!=b for a,b in zip(q,y))<=e]
                result=[a if all(q[k+j]==a for q in possible) else None for j,a in enumerate(g[op])]
                record=next(r for r in rows('synthesis-stress.csv') if r['design']==name and r['mode']==op)
                assert sum(z is not None for z in result)==int(record[tag])
                pred[op]['predictions'][name+'_'+tag]=result
    pred['NEAREST']=pred['HALF_UP'];g['NEAREST']=g['HALF_UP']
    traces=json.loads(gzip.decompress((H/'decimal-traces.json.gz').read_bytes()))
    counts,_=performance(pred,g,read('decimal-releases.json'),traces)
    result=tables(counts);write('synthesis-replay.csv',result)
    for r in result:
        if r['pkg']=='all':print(r['method'],r['available'],r['issued'],r['wrong'],r['hit'],r['false'],r['mislead'])
if __name__=='__main__':replay()
