"""Default extended grapheme segmentation by Unicode edition. No ICU or host Unicode API."""
from base12 import read
from functools import lru_cache
from bisect import bisect_right
class Ranges:
    def __init__(self,rows):
        self.rows=rows
        self.starts=[r[0] for r in rows]
        assert all(a[1]<b[0] for a,b in zip(rows,rows[1:]))
    def get(self,k):
        i=bisect_right(self.starts,k)-1
        if i>=0 and k<=self.rows[i][1]:return self.rows[i][2]
        return 'Other'
@lru_cache(maxsize=1)
def tables():return read('ucd-tables.gz')
@lru_cache(maxsize=10)
def segmenter(edition):
    if edition not in tables():raise ValueError('Unavailable edition')
    t=tables()[edition];cls,ep,ic=[Ranges(t.get(n,[])) for n in ('break','ep','incb')]
    legacy=edition=='10.0.0';recent=edition=='18.0.0'
    control=('CR','LF','Control')
    @lru_cache(maxsize=8192)
    def token(c):
        k=ord(c)
        if 0xD800<=k<=0xDFFF:raise ValueError('Scalar values only')
        return cls.get(k),ep.get(k)=='Extended_Pictographic',ic.get(k)
    def split(text):
        prev=None;flags=0;zbase=zwj=modbase=False;indic=0;start=0
        for i,c in enumerate(text):
            x,pic,conj=token(c)
            if prev is None:join=False
            elif prev=='CR' and x=='LF':join=True
            elif prev in control or x in control:join=False
            elif prev=='L' and x in ('L','V','LV','LVT'):join=True
            elif prev in ('LV','V') and x in ('V','T'):join=True
            elif prev in ('LVT','T') and x=='T':join=True
            elif x in ('Extend','ZWJ','SpacingMark') or prev=='Prepend':join=True
            elif indic==2 and conj=='Consonant':join=True
            elif legacy and x=='E_Modifier' and modbase:join=True
            elif legacy and prev=='ZWJ' and x in ('Glue_After_Zwj','E_Base_GAZ'):join=True
            elif zwj and pic:join=True
            else:join=x=='Regional_Indicator' and flags%2==1
            if i and not join:
                yield text[start:i];start=i
            flags=flags+1 if x=='Regional_Indicator' else 0
            zwj=(x=='ZWJ' and zbase)
            if x!='Extend':
                zbase=pic;modbase=x in ('E_Base','E_Base_GAZ')
            if conj=='Consonant':indic=1
            elif conj=='Linker':indic=2 if recent or indic else 0
            elif conj!='Extend':indic=0
            prev=x
        if text:yield text[start:]
    return split
def lengths(text,edition='17.0.0'):
    return ','.join(str(len(p)) for p in segmenter(edition)(text))
if __name__=='__main__':
    import sys
    print(lengths(sys.argv[2],sys.argv[1]))
