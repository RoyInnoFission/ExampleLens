"""Run independently generated edit scripts through an additional patch consumer."""
import sys,json
sys.path.insert(0,sys.argv[1])
import jsonpatch
def check(p):
    try:return [jsonpatch.apply_patch(*p)]
    except Exception:return []
print(json.dumps([check(p) for p in json.load(sys.stdin)]))
