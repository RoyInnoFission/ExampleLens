"""Post-replay review. Each indicator must be absent from the before module and present in the after module."""
from record_run import module,locate
from base12 import *
import tarfile
rules={
 'fast-json-patch@0.5.1': ('src/json-patch-duplex.js','typeof newVal == "object"','object-to-scalar','Check the new value before recursively comparing object members.'),
 'fast-json-patch@1.1.2': ('src/json-patch-duplex.js','oldVal !== newVal','typed-values','Strict inequality preserves differences between primitive types.'),
 'fast-json-patch@2.1.0': ('dist/fast-json-patch.js','Array.isArray(mirror) === Array.isArray(obj)','container-kind','Account for array versus object when generating changes.'),
 'rfc6902@1.0.6': ('rfc6902.js','var padding = 0','array-order','Track offsets during ordered edits instead of reversing operations.'),
 'rfc6902@1.2.2': ('diff.js','padded_index < (input_length + padding)','array-order','Adjust the append threshold after insertions. Group with the earlier array correction.'),
 'jiff@0.4.1': ('jiff.js',"path: path + '/' + j,", 'insert-position','Use the numerical position for ordered insertions instead of appending in reverse order.'),
 'jiff@0.7.2': ('lib/jsonPatch.js',"Object.prototype.toString.call(x) === '[object Object]'",'container-kind','Distinguish objects and arrays during comparison.'),
 'jsonpatch@1.16': ('jsonpatch.py','return JsonPatch.from_diff(src, dst, False)','patch-fallback','Replay the optimized edit script and retry without optimization when the result changes.'),
 'jsonpatch@1.25': ('jsonpatch.py','elif json.dumps(src) == json.dumps(dst):','typed-values','Compare serializations to preserve false versus zero.'),
 'jsonpatch@1.32': ('jsonpatch.py','typed_key = (value, type(value))','typed-values','Track the type during matching for moves. Group with the earlier typed-value correction.')}
def review(d):
    roster={z['key']:z for z in read('record-archives.json')}
    out=[]
    for z in rows('record-changes.csv'):
        if not int(z['fixed']):continue
        k=z['after'];path,needle,group,explain=rules[k]
        item=dict(before=z['before'],after=k,module=path,marker=needle,group=k.split('@')[0]+':'+group,explanation=explain)
        for col in ['before','after']:
            r=roster[z[col]]
            if r['pkg']=='jsonpatch':b=module(r,d)
            else:
                with tarfile.open(locate(r,d)) as f:b=f.extractfile('package/'+path).read()
            assert (needle in b.decode('utf8'))==(col=='after'),(k,col)
            item[col+'_url']=r['url'];item[col+'_source_sha256']=digest(b)
        out.append(item)
    save('record-evidence.json',out);print(len(out),len(set(x['group'] for x in out)))
if __name__=='__main__':review(Path(sys.argv[1]))
