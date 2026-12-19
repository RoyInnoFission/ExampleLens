"""Post-outcome control. One shared accented example on all eight similarity wrappers."""
from panel import MUTANTS,FUZZ,mutation,OUT,json
import subjects
def run():
    vals={}
    for i,(k,f,o,v) in enumerate(MUTANTS):
        if f not in FUZZ:continue
        fn=getattr(subjects,f)
        a=fn('aéb','ab')
        with mutation(i):b=fn('aéb','ab')
        vals[i]=[a,b]
    extra={i for i,(a,b) in vals.items() if a!=b}
    gen=json.loads((OUT/'generated.json').read_text())['scores']
    unions={k:sorted(extra.union(x['killed'])) for k,x in gen.items() if k.startswith('typed/')}
    print('added template detects',sorted(extra),'suite totals',[len(x) for x in unions.values()])
    (OUT/'ablation.json').write_text(json.dumps(dict(values=vals,union=unions),indent=1))
if __name__=='__main__':run()
