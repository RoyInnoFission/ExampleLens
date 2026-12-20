"""Offline verification. No JS runtime, network access or installed target packages needed."""
from base12 import *
import subprocess,unittest
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if (H/'checksums.json').exists():check('checksums.json')
    for n in ['unicode-lock','method-lock','adapter-lock','record-lock','records-run-lock']:check(n+'.json')
    suite=unittest.defaultTestLoader.discover(str(H),pattern='test12.py')
    if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful():raise SystemExit(1)
    scripts=['audit12','robust12']
    if '--full' in sys.argv:scripts=['design12','records','unicode_audit','score12','record_score']+scripts
    for script in scripts:
        print('Checking',script,flush=True)
        subprocess.run([sys.executable,'-B',str(H/(script+'.py'))],check=True)
    print('All requested checks passed')
