"""Prepare method-masked worksheets. No response is assumed or fabricated."""
from pathlib import Path
import csv,json,random,hashlib
D=Path(__file__).resolve().parent
E=D/'evidence'
def read(k):return json.loads((E/(k+'.json')).read_text())
def write(k,rows):
    with (E/(k+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def main():
    rng=random.Random(85261)
    group={}
    def add(i,fn,option,args,source):
        group.setdefault((i,fn,option,tuple(args)),set()).add(source)
    for row in read('lens'):
        i=row['id'];_,fn,option,v=row['mutation']
        add(i,fn,option,row['chosen'],'lens')
        add(i,fn,option,row['input'],'seed')
        for seed,r in read('budget').items():
            for args in r['calls'].get(fn,[])[:4]:add(i,fn,option,args,'typed-'+seed)
    keys=list(group);rng.shuffle(keys)
    masked=[];answer=[]
    for n,k in enumerate(keys):
        i,fn,option,args=k
        q='C%04d'%n
        masked.append(dict(code=q,wrapper=fn,option=option,input_ascii=ascii(args),plausible='',expected_effect='',reason=''))
        answer.append(dict(code=q,substitution=i,methods='|'.join(sorted(group[k]))))
    write('masked-inputs',masked);write('input-key',answer)
    cases=read('changes')['cases']
    rng.shuffle(cases)
    write('historical-review',[dict(change=c['pair'],instance=c['id'],source=c['path'],function=c['api'],option=c['option'],
         executable='',receiver='',endpoint='',sufficient_evidence='',decision_notes='') for c in cases])
    print(len(keys),'unique input and target combinations')
if __name__=='__main__':main()
