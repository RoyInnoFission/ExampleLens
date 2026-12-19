"""Offline axis study on the examples distributed with NumPy 2.2.6."""
import ast
from collections import Counter
import doctest
import inspect
import json
from html import escape
import sys
import warnings
from pathlib import Path

import numpy as np

FUNCTIONS = """all any argmax argmin max min mean median ptp std var sum prod count_nonzero nanmax nanmin nanmean nanmedian nanprod nanstd nansum nanvar nanargmax nanargmin cumprod cumsum nancumsum nancumprod percentile quantile nanpercentile nanquantile average""".split()
SCALARS = {"np.nan": np.nan, "np.inf": np.inf, "np.True_": True, "np.False_": False,
           "nan": np.nan, "inf": np.inf}
DTYPES = {f"np.{n}": np.dtype(n) for n in
          "float16 float32 float64 int8 int16 int32 int64 uint8 uint16 uint32 uint64".split()}
DTYPES.update({k[3:]: v for k, v in DTYPES.items()})
DTYPES.update({"int": int, "float": float, "bool": bool})
MAX_SIZE = 4096


def numeric(x):
    a = np.asarray(x)
    if a.size > MAX_SIZE or a.ndim > 4 or a.dtype.kind not in "biuf":
        raise ValueError("outside numeric domain")
    return a


def read(node, env):
    """Interpret only the numeric setup constructs needed by this pinned corpus."""
    if isinstance(node, ast.Name) and node.id in env:
        return env[node.id]
    if isinstance(node, ast.Constant) and type(node.value) in (bool, int, float, type(None)):
        return node.value
    if isinstance(node, (ast.List, ast.Tuple)):
        parts = [read(x, env) for x in node.elts]
        return tuple(parts) if isinstance(node, ast.Tuple) else parts
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -read(node.operand, env)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = read(node.left, env), read(node.right, env)
        if isinstance(left, np.ndarray) and np.isscalar(right):
            return left + right
    title = ast.unparse(node)
    if title in SCALARS:
        return SCALARS[title]
    if title in DTYPES:
        return DTYPES[title]
    if not isinstance(node, ast.Call):
        raise ValueError("unsupported numeric expression")
    name = ast.unparse(node.func)
    args = [read(a, env) for a in node.args]
    kw = {k.arg: read(k.value, env) for k in node.keywords}
    if set(kw) - {"dtype"}:
        raise ValueError("unsupported setup keywords")
    if name in {"array", "np.array"} and len(args) == 1:
        return numeric(np.array(args[0], **kw))
    if name == "np.arange" and 1 <= len(args) <= 3 and all(type(x) is int for x in args):
        if len(range(*args)) <= MAX_SIZE:
            return np.arange(*args, **kw)
    if name == "np.eye" and len(args) == 1 and type(args[0]) is int and 0 < args[0] <= 64:
        return np.eye(*args, **kw)
    if isinstance(node.func, ast.Attribute) and not kw:
        if node.func.attr == "reshape":
            return numeric(read(node.func.value, env)).reshape(*args)
        if node.func.attr == "copy" and not args:
            return numeric(read(node.func.value, env)).copy()
    if name in {"np.int64", "np.float64", "np.float32", "np.int32"} and len(args) == 1:
        return DTYPES[name].type(args[0])
    raise ValueError("unsupported setup function")


def assign(stmt, env):
    # Invalidate previous bindings even when new data cannot be reconstructed.
    for node in stmt.targets:
        base = node
        while isinstance(base, ast.Subscript):
            base = base.value
        if not isinstance(base, ast.Name):
            continue
        key = base.id
        try:
            value = read(stmt.value, env)
            if isinstance(node, ast.Name):
                env[key] = value
            elif isinstance(node, ast.Subscript):
                indices = []
                while isinstance(node, ast.Subscript):
                    indices.append(read(node.slice, env))
                    node = node.value
                array = env[key].copy()
                if len(indices) == 1:
                    array[indices[0]] = value
                else:
                    array[tuple(reversed(indices))] = value
                env[key] = array
        except (TypeError, ValueError, IndexError, KeyError, AttributeError):
            env.pop(key, None)


def equal(a, b):
    if a.shape != b.shape:
        return False
    if a.dtype.kind in "biu" and b.dtype.kind in "biu":
        return np.array_equal(a, b)
    return np.allclose(a, b, rtol=1e-7, atol=1e-10, equal_nan=True)


def probe(fn, x, tail, options):
    """Use a shape-aware distinction and report the type of difference."""
    y, z = [np.asarray(fn(x.copy(), *tail, axis=axis, **options)) for axis in (0, -1)]
    if y.size != z.size:
        kind = "length"
    elif not equal(y.ravel(), z.ravel()):
        kind = "values"
    elif y.shape != z.shape:
        kind = "shape_only"
    else:
        kind = "hidden"
    return {"kind": kind, "first": repr(y.tolist()), "last": repr(z.tolist()),
            "shapes": [list(y.shape), list(z.shape)]}


def run_call(name, call, env, want, row, capture=None):
    fn = getattr(np, name)
    allowed = {"axis", "keepdims", "initial", "ddof", "dtype"}
    if any(k.arg not in allowed for k in call.keywords):
        raise ValueError("unsupported option")
    needed = 2 if name.endswith(("percentile", "quantile")) else 1
    if len(call.args) != needed:
        raise ValueError("unsupported positional signature")
    x = numeric(read(call.args[0], env))
    tail = [read(a, env) for a in call.args[1:]]
    kw = {k.arg: read(k.value, env) for k in call.keywords}
    row["explicit_axis"] = "axis" in kw
    row["input"] = repr(x.tolist())
    row["shape"] = list(x.shape)
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        original = np.asarray(fn(x.copy(), *tail, **kw))
        expected = numeric(read(ast.parse(want.strip(), mode="eval").body, {}))
        row["checked"] = True
        if not equal(original, expected):
            row["observed"] = repr(original.tolist())
            raise ValueError("reference mismatch")
        row["verified"] = True
        if not x.ndim or not x.size:
            raise ValueError("empty or scalar input")
        kw.pop("axis", None)
        base = probe(fn, x, tail, kw)
        row["base"] = base
        if base["kind"] != "hidden":
            return
        # Same budget: one extra row, one candidate, two calls per method.
        # Restrict edits to 1D examples to avoid altering existing axis semantics.
        if x.ndim != 1:
            row["no_edit"] = "already multidimensional"
            return
        if capture is not None:
            capture.append((row["id"], name, x.copy(), tail, dict(kw)))
        for key, other in [("repeat", x), ("zero", np.zeros_like(x))]:
            try:
                result = probe(fn, np.stack((x, other)), tail, kw)
                row[key] = result
            except (ValueError, RuntimeWarning, TypeError, FloatingPointError) as e:
                row[key] = {"kind": "invalid", "reason": str(e)}


def collect(capture=None):
    if np.__version__ != "2.2.6":
        raise RuntimeError("Install the pinned requirements-study.txt for this experiment")
    rows = []
    for name in FUNCTIONS:
        env = {}
        examples = doctest.DocTestParser().get_examples(inspect.getdoc(getattr(np, name)))
        for i, ex in enumerate(examples, 1):
            try:
                tree = ast.parse(ex.source)
            except SyntaxError:
                continue
            target = "np." + name
            matched = any(isinstance(n, ast.Call) and ast.unparse(n.func) == target
                          for n in ast.walk(tree))
            if matched:
                row = dict(id=f"{name}-{i}", api=name, call=ex.source.strip(),
                           expected=ex.want.strip(), verified=False)
                rows.append(row)
                try:
                    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.Expr):
                        raise ValueError("assignment or statement")
                    call = tree.body[0].value
                    if not isinstance(call, ast.Call) or ast.unparse(call.func) != target:
                        raise ValueError("nested call")
                    if not ex.want or ex.exc_msg:
                        raise ValueError("missing result or expected exception")
                    run_call(name, call, env, ex.want, row, capture)
                except (ValueError, IndexError, TypeError, SyntaxError, RuntimeWarning,
                        OverflowError, FloatingPointError) as exc:
                    row["skip"] = str(exc)
            for stmt in tree.body:
                if isinstance(stmt, ast.Assign):
                    assign(stmt, env)
    return rows


def summarize(rows):
    summary = {
        "python": sys.version.split()[0], "numpy": np.__version__,
        "functions": len({r["api"] for r in rows}), "prompts": len(rows),
        "reference_checked": sum(bool(r.get("checked")) for r in rows),
        "reference_matched": sum(r["verified"] for r in rows),
        "compared": sum("base" in r for r in rows),
        "skipped": dict(Counter(r["skip"] for r in rows if "skip" in r)),
    }
    for key in ("base", "repeat", "zero"):
        summary[key] = dict(Counter(r[key]["kind"] for r in rows if key in r))
    wins = Counter()
    for r in rows:
        if "zero" in r:
            a, b = [r[k]["kind"] in {"length", "values", "shape_only"} for k in ("repeat", "zero")]
            wins["both" if a and b else "repeat" if a else "zero" if b else "neither"] += 1
    summary["paired_success"] = dict(wins)
    return summary


def page(rows, summary):
    s = summary
    parts = [f"""<!doctype html><html lang="en"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ExampleLens | Axis study</title><style>
    *{{box-sizing:border-box}}body{{margin:0 auto;padding:32px 5%;max-width:1080px;color:#172c39;
    font:16px/1.55 system-ui;background:#fafaf7}}small{{letter-spacing:.09em;color:#17605b}}
    header{{border-top:5px solid #14645d;padding-top:20px}}h1{{font-size:clamp(32px,5vw,50px);
    line-height:1.12;margin:14px 0 20px;letter-spacing:-.04em}}p{{max-width:80ch}}
    section{{display:flex;flex-wrap:wrap;gap:10px}}article{{flex:1 1 180px;background:#e6f1ec;padding:20px}}
    b{{display:block;font-size:30px}}table{{border-collapse:collapse;background:white;width:100%}}
    td,th{{text-align:right;padding:10px;border-bottom:1px solid #cadad4}}
    td:first-child,th:first-child{{text-align:left}}details{{border-bottom:1px solid #ccd7d8;padding:11px}}
    summary{{cursor:pointer}}pre{{background:white;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere}}
    select,input{{font:inherit;padding:6px;max-width:100%}}a{{color:#14645d}}.wide{{overflow:auto}}
    </style></head><body><header><small>EXAMPLELENS / NUMPY {s['numpy']} / PYTHON {s['python']}</small>
    <h1>Does a change of axis show up?</h1>
    <p>From {s['prompts']} prompts across {s['functions']} functions, we replayed the original call
    and checked it against the numeric output printed in the documentation wherever possible.</p></header>
    <section><article>Reference matches<b>{s['reference_matched']} / {s['reference_checked']}</b></article>
    <article>Axis comparisons<b>{s['compared']} / {s['prompts']}</b></article>
    <article>No initial difference<b>{s['base']['hidden']} / {s['compared']}</b></article></section>
    <h2>One extra row, two ways</h2>
    <p>On each eligible one-dimensional input, compare axis 0 with axis −1 after appending
    a copy of the input or an equally long row of zeros. Runtime warnings count as failures.
    A change in length alone can make outputs easy to tell apart.</p>
    <div class="wide"><table><tr><th>Input</th><th>Length</th><th>Values*</th>
    <th>Shape only</th><th>Hidden</th><th>Invalid</th></tr>"""]
    for key, title in [("base","Original"), ("repeat","Append copy"), ("zero","Append zeros")]:
        parts.append("<tr><td>" + title + "</td>" + "".join(
            f"<td>{s[key].get(k,0)}</td>" for k in
            ("length","values","shape_only","hidden","invalid")) + "</tr>")
    parts.append(f"""</table></div>
    <p>*Values differ after flattening equal-length outputs. The original row includes all
    comparable prompts. Each edit row covers only {sum(s['zero'].values())} one-dimensional cases.
    Some prompts reuse inputs. These are exploratory observations, with no test of learner comprehension.</p>
    <h2>Review the evidence</h2>
    <p>Skipped prompts include unsupported code, empty and scalar inputs, and reference mismatches.
    Each entry links to the <a href="https://numpy.org/doc/2.2/reference/">NumPy 2.2 reference</a>
    for that function. The installed version is the authoritative source for this run.</p>
    <select id="group" aria-label="Filter calls"><option value="">All prompts</option>
    <option>compared</option><option>hidden</option><option>edited</option><option>skipped</option>
    <option>mismatch</option></select> <input id="search" placeholder="Filter by function" aria-label="Function">
    <span id="amount">{len(rows)} results</span>""")
    for r in rows:
        state = r.get("skip", r.get("base", {}).get("kind"))
        group = "skipped" if "skip" in r else "compared"
        if state == "reference mismatch":
            group += " mismatch"
        if state == "hidden":
            group += " hidden"
        if "zero" in r:
            group += " edited"
        parts.append(f"""<details data-group="{group}" data-api="{r['api']}">
            <summary>{r['id']} · {escape(state)}</summary>
            <a href="https://numpy.org/doc/2.2/reference/generated/numpy.{r['api']}.html">API documentation</a>
            <pre>{escape(json.dumps(r,indent=2,ensure_ascii=False))}</pre></details>""")
    parts.append("""<script>
    const g=document.querySelector('#group'), q=document.querySelector('#search');
    function filter(){let count=0;for (const item of document.querySelectorAll('details')){
      item.hidden=!(item.dataset.group.includes(g.value)&&item.dataset.api.includes(q.value.toLowerCase()));
      if(!item.hidden) count++;
    }document.querySelector('#amount').textContent=count+' results'}
    g.onchange=filter;q.oninput=filter;
    </script></body></html>""")
    return "".join(parts)


def main():
    rows = collect()
    summary = summarize(rows)
    out = Path(__file__).resolve().parents[1] / "reports"
    out.mkdir(exist_ok=True)
    (out / "numpy-axis.json").write_text(json.dumps({"summary":summary, "cases":rows}, indent=2),
                                         encoding="utf-8")
    (out / "numpy-axis.html").write_text(page(rows, summary), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
