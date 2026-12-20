from base12 import *
from polygons import square,corpus,projection
from fractions import Fraction
sys.path.insert(0,str(H.parent/'v11'))
from protected import maximize,vectors
from oracle11 import decode
from lens11 import schedule
import math
def texts():
    words=['','a','b','hello','Hello','a b',' a','a ',' ','  ','line\n','line','\n','\n\n','\t','x\tz','a\nb','a\nb\n','abc\ndef\nghi\n','\nlast','\nstart\n','Ελλάδα','café','e\u0301','🦊','🌕','汉字','\U0001F1EE\U0001F1F3']
    pairs=[(a,b) for a in words for b in words if a!=b]
    for x in ['x',' ','ab','\n','line\n',' \n','\t\n']:
        for n in (1,2,4,9,24):
            a=x*n
            for b in (a+'tail',a+'tail\n',a.strip()+'a','x\n'+a+'x\n'):
                if a!=b:pairs.extend([(a,b),(b,a)])
    return sorted(set(pairs))
def scalars():
    tokens=['',' ', '  ','yes','Y','n','on','NO','No','oFF','true','false','null','~','00','09','-0','+1',
        '0xA','0o17','0b101','3:14','1_2','1e3','1E+3','01:20','2020-01-02','1999-12-31T12:00:00Z',
        'a ',' x','⚽','é','東京','e\u0301','\t',' foo: bar','a # b','x:y','? a','%20','---','...','A\nB',
        'a\tb','a\rb','a\r\nb','a\n\nb','a\n\n','\nx','\u2028','\u2029','\u0085','a\u00a0b','📚','x'*95,'one two '*25]
    for c in ['#',':','?','!','-','.',',','>','|','[',']','{','}','@','%','&','*','\\','"',"'"]:
        tokens.extend([c,c+'x',c+' x','x'+c,'x '+c,'x'+c+'y'])
    for a in ['\n','\n\n',' \n','\t','  ','\r\n','a\n','b\n  ']:
        for b in ['','\n','\n\n',' \n','Hello','key: value','  hello\n\nworld','a\n b','x'*97]:
            tokens.extend([a+b,b+a])
    return sorted(set(tokens))
def frac(x,y,op):
    if op=='add':return x+y
    if op=='sub':return x-y
    if op=='mul':return x*y
    if op=='div':return x/y
    if op=='pow':return x**int(y)
    if op=='gcd':return Fraction(math.gcd(x.numerator,y.numerator),math.lcm(x.denominator,y.denominator))
    if op=='lcm':return Fraction(math.lcm(x.numerator,y.numerator),math.gcd(x.denominator,y.denominator))
    raise ValueError(op)
def qstr(z):return f'{z.numerator}/{z.denominator}'
def relations(tag,data):
    if tag=='mesh':return projection(data)
    if tag.startswith('math-'):
        a,b,c,d=data;x,y=Fraction(a,b),Fraction(c,d)
        z=frac(x,y,tag[5:])
        return list(map(qstr,[z,-z,abs(z),x,y,x+y,x-y,x*y,x/y if y else x,Fraction(int(z)),Fraction(z.numerator)]))
    if tag in ['diff','patch']:
        a,b=data
        def pair(u,w):return enc([u,w]).decode()
        return [pair(a,b),pair(a,a),pair(b,a),pair(b,b),pair(a.strip(),b.strip()),pair(a.rstrip('\n'),b.rstrip('\n')),pair(a.lower(),b.lower()),pair(a,b+'\n')]
    return [data,data.strip(),data.upper(),data.lower(),data.strip('\n'),data.rstrip(),data.replace('\n',' '),data.replace('  ',' '),data+' ']
def make(tag):
    if tag=='mesh':
        P=[[square(0,0,40+q),square(4,4,2+q)] for q in range(16)]
        raw=corpus()
    elif tag.startswith('math-'):
        power=tag=='math-pow'
        P=[[(-1)**j*(22+j),2+j%5,(j%5-2 if power else 10-j*2 or 4),1 if power else 7+j%4] for j in range(16)]
        nums=[(a,b) for a in (-12,-7,-4,-3,-2,-1,0,1,2,3,4,7,12) for b in (1,2,3,4,6,7,9)]
        combos=itertools.product(nums,[(i,1) for i in range(-3,5)] if power else nums)
        raw=[['grid',[a,b,c,d]] for (a,b),(c,d) in combos if (not power and c and (a or tag not in ['math-lcm','math-gcd'])) or (power and (a or c>0))]
        raw=sorted(raw,key=lambda r:digest(enc(r)))[:850]
    elif tag in ('diff','patch'):
        P=[[f' A{j}\n',f' b{j}\n'] for j in range(16)]
        raw=[['pair',list(z)] for z in texts()]
    else:
        P=[f'\n CaL  {j} \n' for j in range(16)]
        raw=[['scalar',z] for z in scalars() if tag=='yaml' or z]
    seen=set(map(enc,P));tests=[];src=[]
    for n,z in raw:
        if enc(z) in seen:continue
        seen.add(enc(z));tests.append(z);src.append(n)
    assert len(set(map(enc,P)))==16
    allx=P+tests
    ts=[relations(tag,d) for d in allx]
    views=[dict(enumerate(zip(*ts)))];v=vectors(views)
    plan=maximize(views)
    y=[r[0] for r in ts[:16]]
    active=list(schedule([[i,len(enc(a))] for i,a in enumerate(P)],y.__getitem__,v))
    preds={}
    for key,ii in dict(exact=plan['indices'],pair=plan['pair_indices'],first=list(range(8)),adaptive=active).items():
        answers={i:y[i] for i in ii};preds[key]=decode(views,answers)[0]
        if key=='exact':
            preds['nearest']=list(min(v,key=lambda p:sum(p[j]!=a for j,a in answers.items()))[16:])
    return dict(pool=P,labels=y,tests=tests,source=src,pred=preds,plan=plan,active=active)
def run():
    tasks=['mesh','diff','patch','yaml','compress']+['math-'+k for k in ('add','sub','mul','div','pow','gcd','lcm')]
    data={}
    for k in tasks:
        z=make(k);data[k]=z;print(k,len(z['tests']),sum(p!=None for p in z['pred']['exact']),flush=True)
    save('predictions.gz',data)
    lock('method-lock.json',['../v11/'+n+'.py' for n in ('lens11','protected','distance11','oracle11','bank11','operators11','rounding','common')]+
        ['base12.py','acquire.py','protocol.md','polygons.py','design12.py','fixtures.gz','geometry-source.json','fixture-flow.csv','roster.json','predictions.gz'])
if __name__=='__main__':run()
