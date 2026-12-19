"""Run the study or inspect one literal call from a document."""
import argparse
from html import escape
import json
from pathlib import Path

from .engine import analyze, scan
from .study import ROOT, evaluate

STYLE = """
*{box-sizing:border-box}body{margin:auto;padding:36px 5%;max-width:1080px;background:#f7f8f5;
color:#192d36;font:16px/1.5 system-ui}header{border-top:4px solid #04796a;padding:22px 0}
h1{letter-spacing:-.04em;font-size:clamp(30px,6vw,50px);margin:4px 0}
small,a{color:#05685d}small{letter-spacing:.1em;font-weight:bold}
p{max-width:78ch}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
article,details{background:white;border:1px solid #dce2df;border-radius:9px;padding:16px;margin:8px 0}
b{font-size:30px;display:block}summary{cursor:pointer;overflow-wrap:anywhere}
summary span{float:right;color:#086250}details[data-state=unresolved] span{color:#ac400b}
code,pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 Consolas,monospace}
pre{background:#f3f6f5;padding:10px}select{font:inherit;padding:7px}h2{margin-bottom:6px}
@media(max-width:500px){summary span{float:none;display:block}}
"""


def pair(observation):
    return "".join(f"<pre>{escape(a)}  →  {escape(b)}</pre>"
                   for a, b in zip(observation["settings"], observation["outputs"]))


def report(docs, summary):
    original = summary["documentation"]
    generated = summary["generated"]
    parts = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ExampleLens · Evidence review</title><style>{STYLE}</style>
    <header><small>EXAMPLELENS &nbsp; / &nbsp; PILOT 01 &nbsp; / &nbsp; PYTHON {summary['python']}</small>
    <h1>Which options change the output?</h1>
    <p>Each comparison changes one option and holds the input fixed. An invisible
    effect can be perfectly appropriate for the original example's purpose.</p></header>
    <section><article>Documentation calls<b>{original['total']}</b></article>
    <article>Effect already visible<b>{original['total']-original['hidden']}</b></article>
    <article>Revealed by an edit<b>{original['revealed']} / {original['hidden']}</b></article>
    <article>Still unresolved<b>{original['hidden']-original['revealed']}</b></article></section>
    <p>Agreement with provisional labels was {original['accuracy']:.1%}. In a separate
    set of {generated['total']} generated checks, agreement with rule-based references
    was {generated['accuracy']:.1%}. Neither score measures developer learning.</p>
    <h2>Review individual calls</h2>
    <p>Expand a row to compare outputs. Links open the original CPython documentation source.</p>
    <label>Show <select id="pick"><option value="">All calls</option>
    <option>visible</option><option>revealed</option><option>unresolved</option></select></label>"""]
    for r in sorted(docs, key=lambda x: (x["visible"], bool(x["suggestion"]))):
        edit = r["suggestion"]
        state = "visible" if r["visible"] else "revealed" if edit else "unresolved"
        parts.append(f"""<details data-state="{state}"><summary><span>{state}</span>
        {escape(r['id'])} · <strong>{escape(r['target'])}</strong></summary>
        <pre>{escape(r['call'])}</pre>Original input{pair(r)}""")
        if edit:
            parts.append(f"Revised arguments<pre>{escape(edit['arguments'])}</pre>{pair(edit)}")
        elif not r["visible"]:
            parts.append("<p>No tested edit revealed a difference. This does not prove equivalence.</p>")
        parts.append(f'<a href="{escape(r["source"], quote=True)}">Source example</a></details>')
    parts.append("""<script>document.querySelector('#pick').onchange=function(){
    document.querySelectorAll('details').forEach(d=>d.hidden=!!this.value&&d.dataset.state!==this.value)
    }</script></html>""")
    return "\n".join(parts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--scan", type=Path, help="List literal doctest or fenced calls")
    mode.add_argument("--compare", nargs=2, metavar=("CALL", "OPTION"))
    args = p.parse_args()
    if args.scan:
        print(json.dumps(list(scan(args.scan.read_text(encoding="utf8"))), indent=2))
    elif args.compare:
        try:
            print(json.dumps(analyze(*args.compare), indent=2))
        except (ValueError, TypeError, SyntaxError) as exc:
            p.error(str(exc))
    else:
        docs, generated, summary = evaluate()
        out = ROOT / "reports"
        out.mkdir(exist_ok=True)
        for name, data in [("documentation", docs), ("synthetic", generated), ("summary", summary)]:
            (out / (name + ".json")).write_text(json.dumps(data, indent=2), encoding="utf8")
        (out / "review.html").write_text(report(docs, summary), encoding="utf8")
        for group in ("documentation", "generated"):
            result = summary[group]
            print(f"{group}: {result['total']} cases, {result['accuracy']:.2%} agreement, "
                  f"{result['revealed']}/{result['hidden']} hidden effects revealed")
        print(out / "review.html")


if __name__ == "__main__":
    main()
