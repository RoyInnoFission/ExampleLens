"""Single-process paired measurements on the 920 hidden cases, excluding imports."""
import json,random,time,warnings,platform
from statistics import median
from study import OUT,SEEDS
from targets import TASKS
from search import make_input,domain,edit,plan,observe,success

def main():
    warnings.simplefilter("ignore")
    rows=[r for r in map(json.loads,(OUT/'trials.jsonl').read_text().splitlines()) if r['base']=='same']
    result=[]
    for iteration in range(4):
        for name in (['lens','random'] if iteration%2==0 else ['random','lens']):
            hits=calls=0
            start=time.perf_counter()
            for r in rows:
                t=TASKS[r['target']]
                x=make_input(t,r['vector'])
                pairs,letters=domain(x)
                if name=="lens":order=plan(t,x,pairs)
                else:
                    order=list(range(len(pairs)))
                    random.Random(7219).shuffle(order)
                for j,i in enumerate(order[:4],1):
                    calls+=1
                    if success(observe(t,edit(x,pairs[i],letters))):
                        hits+=1
                        break
                else:j=None
                assert j==r['hits'][name][0][0],r['id']
            result.append(dict(method=name,iteration=iteration,seconds=time.perf_counter()-start,calls=calls,hits=hits))
    print(result)
    (OUT/'times.json').write_text(json.dumps(dict(platform=platform.platform(),results=result),indent=2))

if __name__=='__main__':main()
