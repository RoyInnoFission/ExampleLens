from pathlib import Path
from collections import defaultdict,Counter
import sys,hashlib,json,gzip,csv,io
X=Path(__file__).resolve().parent
sys.path.insert(0,str(X.parent))
from common import enc,sha
def readfile(name):
    data=(X/name).read_bytes()
    return json.loads(gzip.decompress(data) if name.endswith('.gz') else data)
def safe(n,b):
    f=X/n
    if f.exists():
        if b!=f.read_bytes():raise ValueError('Different '+n)
    else:f.write_bytes(b)
def writefile(n,obj):
    b=enc(obj);safe(n,gzip.compress(b,mtime=0) if n.endswith('.gz') else b)
def tab(n,rs):
    out=io.StringIO(newline='')
    a=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n')
    a.writeheader();a.writerows(rs);safe(n,out.getvalue().encode('utf8'))
def lock(n,names):
    writefile(n,{k:sha((X/k).read_bytes()) for k in names})
def check(n):
    for k,d in readfile(n).items():
        if sha((X/k).read_bytes())!=d:raise ValueError(k)
def signature(seq):return ','.join(str(len(s)) for s in seq)
def blocks(s):return ['x\u0301','\0',s,'\0','y\u0301']
def examples():
    # Explicit, hand-specified boundaries. Include different scripts in each question.
    return [['a\u0301','\r\n','\u1100\u1161','!'],['b\u0308','\u1101\u1162','\r\n','?'],
            ['c\u0300','\r\n','z','\u1102\u1163'],['\u0915\u093e','m','\u0600b'],
            ['\u0916\u093e','n','\u0600c'],['\u0917\u093e','o','\u0600d'],
            ['🇫🇷','a','👍🏻'],['🇩🇪','b','👍🏼'],['🇯🇵','c','👍🏽'],
            ['👨\u200d👩','+','q'],['👩\u200d👩','-','r'],['👧\u200d👦','/','s'],
            ['A','\0','\u0301','B'],['C','\n','\u0308','D'],['E','\r','\u0302','F'],['a','b','c']]
def policy(name,v):
    k=tuple(map(int,v.split('.')))
    if name=='grapheme-splitter':return '10.0.0'
    if name=='unicode-segmenter' and k>=(0,1,1):return '16.0.0' if k>=(0,11,0) else '15.1.0'
    if name=='graphemer' and k>=(1,1,0):return '15.0.0' if k>=(1,4,0) else '14.0.0' if k>=(1,3,0) else '13.0.0'
    if name=='grapheme' and k>=(0,4,0):return '12.0.0' if k>=(0,5,0) else '11.0.0'
    if name=='graphemeu':return '17.0.0' if k>=(0,8,0) else '16.0.0'
    if name=='uniseg' and k>=(0,9,1):return '16.0.0'
    return ''
def family(name):
    if name in ['grapheme','graphemeu']:return 'grapheme-py'
    if name in ['graphemer','grapheme-splitter']:return 'splitter-js'
    return name
