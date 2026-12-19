"""Direct numeric literals in pre-fix calls and inline documentation only."""
import re,math,ast,json
from fetch import H,S,sha
def extract(k,c):
    vals=[]
    # The normal API accepts the vector in position one. Ramda data are last.
    name=re.escape(c['api'])
    prefix=r'\b'+name+r'\s*\(\s*'
    if k=='assoc':prefix+=r'-?\d+\s*,\s*-?\d+\s*,\s*'
    if k=='drop':prefix+=r'-?\d+\s*,\s*'
    if k=='slice':prefix=r'_\(\s*'
    if k in ('threshold','histogram'):prefix=r'\b(?:histogram|h)\s*\(\s*'
    pattern=prefix+r'(\[[\d,eE.+\-\s]+\])'
    for file in ['example.txt',c['file']]:
        p=S/k/'old'/file
        if not p.exists():continue
        assert sha(p.read_bytes())==c['old_files'][file]
        src=p.read_text(encoding='utf8')
        for m in re.finditer(pattern,src):
            if k=='slice' and '.slice(' not in src[m.end():m.end()+70]:continue
            try:v=ast.literal_eval(m[1])
            except (SyntaxError,ValueError):continue
            if not 2<=len(v)<= (6 if k=='permute' else 10 if k=='choose' else 20):continue
            if not all(type(a) in (int,float) and math.isfinite(a) and abs(a)<=10000 for a in v):continue
            if v in [a['x'] for a in vals]:continue
            vals.append(dict(x=v,path=c['test'] if file=='example.txt' else file,line=1+src[:m.start()].count('\n')))
    return vals
if __name__=='__main__':
    d={k:extract(k,c) for k,c in json.loads((H/'sources.json').read_text()).items()}
    f=H/'examples.json'
    if f.exists():assert json.loads(f.read_text())==d
    else:f.write_text(json.dumps(d,indent=1))
    for k,v in d.items():print(k,len(v),[r['x'] for r in v][:2])
