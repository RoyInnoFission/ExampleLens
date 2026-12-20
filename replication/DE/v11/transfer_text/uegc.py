import sys,json
sys.path.insert(0,sys.argv[1])
from pyuegc import EGC
def predict(x):
    try:
        seq=list(EGC(x))
        if ''.join(seq)==x and all(seq):return ','.join(str(len(t)) for t in seq)
    except Exception:return None
assert predict("abc")=='1,1,1' and predict('ab\u0301')=='1,2'
print(json.dumps(list(map(predict,json.load(sys.stdin)))))
