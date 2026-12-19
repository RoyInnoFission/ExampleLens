"""Secondary portability check on the previously published-in-draft 920 inputs."""
import json,warnings
from evaluate import V2,H,s,np,write,dump,Planner,allocate
from targets import TASKS
def vector(y):return [float(v) if np.isfinite(v) else None for v in y.flat]
def encode(a):
    if a.ndim==0:return float(a) if np.isfinite(a) else str(float(a))
    return [encode(b) for b in a]
def main():
    warnings.simplefilter('ignore')
    tasks=[]
    for row in map(json.loads,(V2/'results/trials.jsonl').read_text().splitlines()):
        if row['base']!='same':continue
        t=TASKS[row['target']];x=s.make_input(t,row['vector'])
        assert s.observe(t,x)=='same'
        pairs,letters=s.domain(x)
        cand=[vector(s.edit(x,p,letters)) for p in pairs]
        tasks.append((row,t,x,pairs,letters,cand))
    def agents():return [Planner(vector(x),cand,encode(s.evaluate(t,x))) for row,t,x,pairs,letters,cand in tasks]
    def call(i,j):
        row,t,x,pairs,letters,cand=tasks[i]
        y=s.edit(x,pairs[j],letters);out=s.observe(t,y)
        assert out==row['kinds'][j]
        if s.success(out):
            assert s.cost(pairs[j])==row['minimum']
            return 'value',None
        if out=='same':return 'pass',encode(s.evaluate(t,y))
        return 'invalid',None
    assert len(tasks)==920
    records=[dict(id=r['id'],target=r['target'],v2=r['hits']['lens'][0][0]) for r,*_ in tasks]
    for name,dyn,cap in [('v3',False,4),('dynamic',True,8),('round_robin',False,8)]:
        a=agents()
        trace=allocate(a,call,4*len(tasks),cap,dyn)
        for r,o in zip(records,a):
            r[name]=len(o.visited) if o.solved else None
            r[name+'_calls']=len(o.visited)
        print(name,len(trace),sum(o.solved for o in a),flush=True)
    write(H/'numeric.csv',records)
if __name__=='__main__':main()
