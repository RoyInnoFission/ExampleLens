"""Independent expected answers, frozen before execution. No project imports here."""
import math,statistics
# rule, numeric domain, regression input, origin
CASES={
 'tree':('order','real',[3,1,3,2,1],'added doctest'),
 'comb':('order','real',[2,0,3,4,5,6,1],'added doctest'),
 'flash':('order','real',[6,6,4,4,6],'added doctest'),
 'wiggle':('order','real',[-2,-5,-45],'changed doctest, check invariant rather than one arbitrary ordering'),
 'range':('order','real',[5,7,7,7,7,8,8,8,8,10],'added regression assertion, target 8'),
 'radix':('order','int',[210,110],'derived from skipped digit pass, compare ascending order'),
 'stack':('order','int',[1,2,3,6],'added test, check preservation only on success'),
 'last':('order','real',[1,2,3],'added test, search for 1'),
 'mean':('boundary','real',[1,2,3,4,5],'added iterator regression, one public function per commit'),
 'median':('order','real',[3,1,2],'added iterator regression'),
 'scale':('boundary','real',[2,5,10],'added iterator regression, maximum 1'),
 'split0':('boundary','real',[1,None,2],'added maxsplit=0 test'),
 'pull':('boundary','int',[1,2,3],'added test, pull position 5'),
 'indexed':('order','int',list(range(10)),'added negative index test after pop(2), index -10'),
 'splitneg':('boundary','real',[1,None,2,None,3],'added maxsplit=-1 test')
}
def valid(k,x):
    if k=='range':return x==sorted(x)
    if k=='radix':return min(x)>=0
    if k=='scale':return max(x)!=0
    return True
def expected(k,x,ref):
    if k in ('tree','comb','flash','radix'):return sorted(x)
    if k=='wiggle':return True
    if k=='stack':return [x==sorted(x),x if x==sorted(x) else None]
    if k in ('range','last'):
        indices=[i for i,a in enumerate(x) if a==(8 if ref and k=='range' else 1)]
        if k=='last':return max(indices,default=-1)
        return [min(indices,default=-1),max(indices,default=-1)]
    if k=='mean':return statistics.mean(x)
    if k=='median':return statistics.median(x)
    if k=='scale':return [v/max(x) for v in x]
    if k=='split0':return [x]
    if k=='splitneg':
        if ref:return [[1],[2],[3]]
        ans=[[]]
        for a in x:
            if a==0:ans.append([])
            else:ans[-1].append(a)
        return ans
    if k=='pull':return x[:5]+x[6:]
    if k=='indexed':
        v=list(dict.fromkeys(x))
        if ref:v.pop(2)
        pos=-10 if ref else -3
        return ['item',v[pos]] if len(v)>=-pos else ['error','IndexError']
    raise KeyError(k)
def agrees(a,b):
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(agrees(i,j) for i,j in zip(a,b))
    if type(a) in (int,float) and type(b) in (int,float):return math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-10)
    return type(a)==type(b) and a==b
def classify(old,new,answer):
    if 'limit' in (old[0],new[0]):return 'inconclusive'
    if new[0]!='ok' or not agrees(new[1],answer):return 'fixed_fails'
    if old[0]!='ok':return 'exception'
    if agrees(old[1],answer):return 'pass'
    return 'value'
