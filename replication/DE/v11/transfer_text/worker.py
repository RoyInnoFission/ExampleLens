"""Launch only from replay.py inside the controlled offline environment."""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
if sys.argv[2]=='uniseg':
    from uniseg.graphemecluster import grapheme_clusters as split
else:
    from grapheme import graphemes as split
def compute(x):
    try:
        gs=list(split(x))
        if ''.join(gs)==x and all(gs):return ','.join(str(len(g)) for g in gs)
    except Exception:return None
assert compute('abc')=='1,1,1' and compute('ab\u0301')=='1,2'
print(json.dumps([compute(x) for x in json.load(sys.stdin)]))
