"""Recompute the recorded endpoints without importing or running any project."""
from paired import H,SEEDS,read,spec,verify,prepare,CASES,valid,expected,classify,summary
import csv,json,statistics,math,random,collections
def write(name,data):
    p=H/name
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
def main():
    assert read('freeze.json')==verify() and read('design-lock.json')==spec()
    data=read('paired-results.json')
    refs=read('regression-checks.json')
    examples=read('examples.json')
    details=[];links=[];totals={}
    assert len(data)==len(CASES)==15 and {c['key'] for c in data}==set(CASES)
    for d in data:
        k=d['key'];c=read('sources.json')[k]
        obs=d['observations'];rule,kind,x,origin=CASES[k]
        assert d['confirmed']==(refs[k]['old']['regression']!='pass' and refs[k]['fix']['regression']=='pass')
        assert obs[0]['input']==x
        url='https://github.com/'+c['repo']+'/commit/'
        links.append(dict(case=k,project=c['repo'],path=c['path'],before=url+c['old'],after=url+c['fix'],source=origin,reference=json.dumps(x),parent=json.dumps(obs[0]['old']),fixed=json.dumps(obs[0]['fix']),confirmed=d['confirmed']))
        for i,o in enumerate(obs):
            assert expected(k,o['input'],i==0)==o['expected']
            assert classify(o['old'],o['fix'],o['expected'])==o['status']
        for r in d['rows']:
            seed=(SEEDS[r['i']] if r['arm']=='fixed_seeds' else examples[k]['inputs'][r['i']]['values'])
            xs,orders,costs=prepare(seed,rule,kind)
            assert xs==r['inputs'] and costs==r['costs'] and orders['lens']==r['lens_order']
            for a,j in zip(xs,r['loc'],strict=True):
                assert (j is not None)==valid(k,a)
                if j is not None:assert obs[j]['input']==a
            assert r['eligible']==(d['confirmed'] and r['base']=='pass')
            entry=dict(arm=r['arm'],project=d['repo'],case=k,id=r['i'],seed=json.dumps(seed),base=r['base'],confirmed=d['confirmed'],eligible=r['eligible'],candidates=None,invalid=None,successes=None,minimum=None,first_lens=None,first_cartesian=None,first_generic=None,random_at4=None,exact_random_at4=None,witness=None,parent=None,fixed=None)
            details.append(entry)
            if not r['eligible']:continue
            positive={i for i,j in enumerate(r['loc'][1:]) if j and obs[j]['status'] in ('value','exception')}
            m=len(costs);v=len(positive)
            entry.update(candidates=m,invalid=r['loc'].count(None),successes=v,minimum=min((costs[j] for j in positive),default=None))
            assert entry['minimum']==r['minimum']
            for a,p in orders.items():
                assert sorted(p)==list(range(m))
                if a.isdigit():
                    tmp=list(range(m));random.Random(int(a)).shuffle(tmp);assert tmp==p
                first=min((p.index(j)+1 for j in positive),default=None)
                assert r['first'][a]==first
                if not a.isdigit():entry['first_'+a]=first
            entry['random_at4']=sum((r['first'][str(s)] or 100)<=4 for s in range(7219,7249))/30
            entry['exact_random_at4']=1-math.comb(m-v,4)/math.comb(m,4)
            if v:
                j=orders['lens'][entry['first_lens']-1]
                assert r['loc'][1+j]==r['witness']
                a=obs[r['witness']]
                assert sum(x!=y for x,y in zip(a['input'],seed))==r['minimum']
                entry.update(witness=json.dumps(a['input']),parent=json.dumps(a['old']),fixed=json.dumps(a['fix']))
    for arm in ['fixed_seeds','parent_inputs']:
        a=[r for r in details if r['arm']==arm]
        eligible=[r for r in a if r['eligible']]
        visible=[r for r in a if r['confirmed'] and r['base'] in ('value','exception')]
        vis=set(r['case'] for r in visible)
        stats=dict(seeds=len(a),confirmed_seeds=sum(r['confirmed'] for r in a),visible=len(visible),visible_bugs=len(vis),eligible=len(eligible),eligible_bugs=len({r['case'] for r in eligible}),exhaustive=sum(bool(r['successes']) for r in eligible),exhaustive_bugs=len({r['case'] for r in eligible if r['successes']}),edits=sum(r['candidates'] for r in eligible),random_exact=sum(r['exact_random_at4'] for r in eligible),random_mean=sum(r['random_at4'] for r in eligible))
        print(arm,stats)
        for name in ['lens','cartesian','generic']:
            for b in [4,5,7,24]:
                hits=[r for r in eligible if (r['first_'+name] or 100)<=b]
                bugs={r['case'] for r in hits}
                stats[name+str(b)]=dict(hits=len(hits),bugs=len(bugs),additional=sorted(bugs-vis))
        totals[arm]=stats
    write('bugs.csv',links);write('seeds.csv',details)
    (H/'totals.json').write_text(json.dumps(totals,indent=1))
    assert sum(r['confirmed'] for r in data)==14
    assert [x['lens4']['hits'] for x in totals.values()]==[0,0]
    assert [x['cartesian4']['hits'] for x in totals.values()]==[4,5]
    assert [x['exhaustive'] for x in totals.values()]==[5,6]
    print('all checks passed')
if __name__=='__main__':main()
