"""Public npm data, with no installation or execution. Remove scratch cache after verification."""
from collect import *
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
targets=['big.js','bignumber.js','accounting','numeral','currency.js','round-to','number-precision','dinero.js','accounting-js']
packages.clear();packages.update({k:range(0,13) for k in targets})
def one(r):
    p=W/'decimal-cache'/(r['key']+'.tgz')
    b=p.read_bytes() if p.exists() else get(r['tar'])
    if len(b)>4000000:return 'skipped-size'
    if hashlib.sha1(b).hexdigest()!=r['sha1']:raise ValueError(r['key'])
    if r['sri']:
        alg,s=r['sri'].split('-',1)
        if hashlib.new(alg,b).digest()!=base64.b64decode(s):raise ValueError(r['key'])
    if not p.exists():p.write_bytes(b)
    return sha(b)
if __name__=='__main__':
    root=W/'decimal-cache';root.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as executor:
        ls=read('decimal-releases.json') if (H/'decimal-releases.json').exists() else [r for group in executor.map(versions,targets) for r in group]
        print(Counter(x['pkg'] for x in ls),flush=True)
        save('decimal-releases.json',ls)
        digest={}
        for j in range(0,len(ls),10):
            if sum(p.stat().st_size for p in root.glob('*.tgz'))>60000000:raise ValueError('cache cap')
            group=ls[j:j+10]
            digest.update({r['key']:h for r,h in zip(group,executor.map(one,group))})
        save('decimal-hashes.json',digest)
        print('download size',sum(p.stat().st_size for p in root.glob('*.tgz')))
