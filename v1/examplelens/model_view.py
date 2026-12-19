"""Portable three-way review of saved pandas inputs."""
import json
from html import escape
from .model_report import METHODS, paired
from .transfer import OPS, OUT


def render(result):
    s = result["summary"]
    if paired(result["cases"]) != s["paired"]:
        raise ValueError("Saved model report is inconsistent")
    names = {"qwen":"Qwen 0.5B", "structured":"Structured", "random":"Random"}
    content = ["""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ExampleLens · Model trial</title><style>
    *{box-sizing:border-box}body{margin:auto;max-width:1160px;background:#f5f6f1;color:#172e30;font:16px/1.5 system-ui;padding:28px 4%}
    header{border-top:5px solid #006f65;padding:20px 0 6px}h1{font-size:clamp(30px,4vw,46px);line-height:1.15;letter-spacing:-1.7px;margin:12px 0}
    p{max-width:84ch;margin:8px 0 15px;color:#44595a}small{font-weight:600;color:#146859}
    h2{font-size:21px;margin-bottom:6px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,255px),1fr));gap:12px}
    article,details{background:white;border-radius:10px;border:1px solid #d2dfd7;padding:16px;min-width:0}
    .cards article{border-top:4px solid #167566}.cards article:nth-child(2){border-top-color:#5669aa}.cards article:nth-child(3){border-top-color:#b8623c}
    strong{font-size:34px;letter-spacing:-1px;display:block}table{border-collapse:collapse;width:100%;font-size:14px}
    th,td{text-align:right;padding:6px 5px;border-bottom:1px solid #dbe4df}th:first-child,td:first-child{text-align:left}
    summary{cursor:pointer;font-weight:650}select{font:inherit;color:inherit;background:white;border:1px solid #a6bdb3;padding:7px;border-radius:5px;max-width:100%}
    label{display:flex;flex-direction:column;gap:3px;font-size:14px;min-width:0}nav{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:15px}
    .scroll{overflow:auto}pre{font:14px/1.55 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0 15px}
    .yes,.no{font-size:14px;padding:4px 10px;border-radius:4px;background:#d9f2e7;color:#075a4e;display:inline-block}
    .no{background:#f8e6d4;color:#78421d}.matrix{background:#f4f6f5;padding:10px;line-height:1.7}
    details{margin-top:18px}h3{margin:0 0 10px;font-size:17px}
    </style><header><small>EXAMPLELENS &nbsp; / &nbsp; LOCAL MODEL TRIAL &nbsp; / &nbsp; PANDAS</small>
    <h1>Which edits reveal the difference?</h1>
    <p>Each method proposes four ways to complete the same matrix. A case succeeds if changing the axis changes at least one finite value while preserving output shape.</p></header><section class="cards">"""]
    for m in METHODS:
        total = s["solved"][-1][m]
        content.append(f"<article>{names[m]}<strong>{total/s['total']:.1%}</strong>{total} / {s['total']} cases<br>"
                       f"<small>{s['unique_candidates'][m]} distinct proposals across inputs</small></article>")
    content.append(f"""</section><p>{s['inputs']} inputs × 12 operations. The random baseline uses seed 7219.
    Qwen received only the input, operation names and formatting rules. This comparison uses the same number of candidates, with different costs.</p>
    <section><article><h3>Cases solved within each limit</h3><table><tr><th>Tries</th><th>Rules</th><th>Random</th><th>Qwen</th></tr>""")
    def row(name, vals):
        return f"<tr><td>{escape(str(name))}</td>" + "".join(f"<td>{vals[m]}</td>" for m in METHODS) + "</tr>"
    for i, counts in enumerate(s["solved"],1):
        content.append(row(i,counts))
    p=s["paired"]
    content.append(f"""</table></article><article><h3>Structured edits vs Qwen</h3>
    <p>Both methods succeeded on <b>{p['both']}</b> cases. Only the structured method worked on <b>{p['structured_only']}</b>.
    Only Qwen worked on <b>{p['qwen_only']}</b>. Neither worked on <b>{p['neither']}</b>.</p>
    <p>The model ran locally for {s['inference_seconds']:.1f} seconds of generation. Repeated proposals used up attempts.</p></article></section>
    <h2>Compare one attempt</h2><nav><label>Operation<select id="op"></select></label>
    <label>Original input<select id="vec"></select></label><label>Attempt<select id="n"><option>1</option><option>2</option><option>3</option><option>4</option></select></label></nav>
    <section id="grid"></section><details open><summary>Cases solved by operation, out of {s['inputs']}</summary>
    <table><tr><th>Operation</th><th>Rules</th><th>Random</th><th>Qwen</th></tr>""")
    for op in OPS:
        content.append(row(op,s["operations"][op]))
    content.append(f"""</table></details><p><b>Why does attempt four help?</b> The test inserts a missing value into every method's fourth matrix. This alone reveals the effect of axis for count on all {s['inputs']} inputs. On {s['identical_fills']} inputs, Qwen proposed four identical fills before that insertion.</p>
    <p>This exploratory test reuses documentation inputs. A successful contrast does not establish that the example is easier to understand. The model result represents one small quantized model with constrained decoding.</p>
    <script type="application/json" id="cases">""")
    content.append(json.dumps(result["cases"],separators=(",",":")).replace("<",r"\u003c"))
    content.append("""</script><script>
    const rows=JSON.parse(document.querySelector('#cases').textContent);
    const el=id=>document.getElementById(id);
    for(const [id,key] of [['op','api'],['vec','input']]){
      for(const v of new Set(rows.map(r=>r[key])))el(id).add(new Option(v,v));
    }
    function add(parent,tag,value,cls=''){
      const c=document.createElement(tag);c.textContent=value;c.className=cls;parent.append(c)
    }
    function show(){
      const r=rows.find(r=>r.api===el('op').value&&r.input===el('vec').value);
      el('grid').replaceChildren();
      for(const [key,label] of [['structured','Structured'],['random','Random'],['qwen','Qwen 0.5B']]){
        const t=r.attempts[key][Number(el('n').value)-1];
        const a=document.createElement('article');el('grid').append(a);add(a,'h3',label);
        add(a,'span',t.kind==='values'?'Contrast found':t.kind==='hidden'?'Same outputs':'No finite contrast',t.kind==='values'?'yes':'no');
        add(a,'pre',t.matrix.split('], [').join('],\\n ['),'matrix');
        add(a,'small','Column results · axis 0');add(a,'pre',t.columns);
        add(a,'small','Row results · axis 1');add(a,'pre',t.rows);
      }
    }
    el('op').value='sum';el('vec').value='(1.0, 2.0, 3.0)';
    document.querySelectorAll('select').forEach(x=>x.onchange=show);show();
    </script></html>""")
    return "".join(content)


if __name__ == "__main__":
    data = json.loads((OUT / "model-results.json").read_text(encoding="utf8"))
    (OUT / "model-view.html").write_text(render(data),encoding="utf8")
    print(OUT / "model-view.html")
