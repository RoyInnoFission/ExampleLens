"""Offline release check. Does not contact npm or execute any archived target."""
from common import *
import subprocess,gzip,unittest
if not __debug__:raise RuntimeError('Do not disable assertions')
def run():
    if (H/'checksums.json').exists():verify('checksums.json')
    for n in ('design','forecast-lock','runner-lock','transfer-design','holdout-lock','adapter-lock','decimal-design','decimal-lock','decimal-adapter'):verify(n+'.json')
    from check11 import check
    check()
    suite=unittest.defaultTestLoader.discover(str(H),pattern='test*.py')
    if not unittest.TextTestRunner().run(suite).wasSuccessful():raise SystemExit(1)
    for roster,names in [('releases',sorted(set(x['pkg'] for x in read('releases.json')))),('transfer-releases',['transfer-traces']),('decimal-releases',['decimal-traces'])]:
        keys=[]
        for f in names:keys.extend(json.loads(gzip.decompress((H/(f+'.json.gz')).read_bytes())))
        assert sorted(keys)==sorted(r['key'] for r in read(roster+'.json'))
        print(roster,len(keys),'entries checked',flush=True)
    if '--full' in sys.argv:
        import analyze11 as a
        z=json.loads(gzip.decompress((H/'transfer-traces.json.gz').read_bytes()))
        g=read('transfer-key.json');r=read('transfer-releases.json')
        assert list(a.transitions(r,z,g))==read('transfer-changes.json')
        c,p=a.performance(read('transfer-predictions.json'),g,r,z)
        write('transfer-metrics.csv',a.tables(c));write('transfer-availability.csv',p)
        del z,c,p
        for script in ['audit_final','analyze11','confirmed11','robustness','rescore','decimal_analysis','repair_stress','extension_audit','synth11','synthesis_eval','synthesis_replay']:
            print('Checking',script,flush=True)
            subprocess.run([sys.executable,'-B',str(H/(script+'.py'))]+(['--optima'] if script=='audit_final' else []),check=True)
    print('Offline verification passed.')
if __name__=='__main__':run()
