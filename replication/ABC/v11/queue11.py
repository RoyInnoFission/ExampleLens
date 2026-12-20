"""Optional parallel tail of a release queue using the same immutable runner."""
from run11 import *
def back(pkg,shard,n):
    verify('design.json');verify('forecast-lock.json');verify('runner-lock.json')
    h=read('archives.json');b=read('bank.json')
    dest=W/('runs-'+sha((H/'runner-lock.json').read_bytes())[:10]);dest.mkdir(exist_ok=True)
    ls=[r for r in read('releases.json') if r['pkg']==pkg]
    for j,r in enumerate(ls[::-1][shard::n]):
        path=dest/(r['key']+'.json')
        if path.exists():break
        z=replay(r,b,h);tmp=path.with_suffix('.tmp')
        tmp.write_bytes(enc(z))
        try:tmp.rename(path)
        except FileExistsError:
            if path.read_bytes()!=enc(z):raise ValueError('runner discrepancy')
        if j%5==0:print(pkg,j,z['status'],flush=True)
if __name__=='__main__':back(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
