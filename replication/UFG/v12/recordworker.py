import sys,json,copy,collections,collections.abc
for key in ('MutableMapping','Mapping','Sequence','MutableSequence'):
    if not hasattr(collections,key):setattr(collections,key,getattr(collections.abc,key))
sys.path.insert(0,sys.argv[1])
import jsonpatch
def example(pair):
    a,b=pair
    try:
        q=jsonpatch.make_patch(copy.deepcopy(a),copy.deepcopy(b))
        patch=copy.deepcopy(q.patch)
    except Exception:return None
    try:return [patch,[q.apply(copy.deepcopy(a))]]
    except Exception:return [patch,[]]
assert example([dict(x=1),dict(x=2)])[1]==[dict(x=2)]
print(json.dumps(list(map(example,json.load(sys.stdin))),ensure_ascii=True))
