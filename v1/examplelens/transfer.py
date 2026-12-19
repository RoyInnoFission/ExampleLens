"""Compare axis edits on identical output shapes. Run via python -m examplelens.transfer."""
import ast
from collections import Counter
import hashlib
import inspect
import json
import math
from pathlib import Path
import random
import statistics
import sys
import warnings

import numpy as np
import pandas as pd

from .numpy_study import collect, equal

OUT = Path(__file__).resolve().parents[1] / "reports"
OPS = ("min", "max", "sum", "prod", "mean", "median", "std", "var",
       "count", "nunique", "any", "all")
SEED = 7219
LIMIT = 8
METHODS = ("repeat", "zero", "random", "structured")


def examples():
    """Extract one-line numeric Series literals from public Series method docs."""
    sources = {}
    stats = Counter()
    for method in sorted(dir(pd.Series)):
        if method.startswith("_"):
            continue
        fn = getattr(pd.Series, method)
        if not callable(fn):
            continue
        for number, line in enumerate((inspect.getdoc(fn) or "").splitlines(), 1):
            s = line.strip()
            if not s.startswith(">>> ") or "pd.Series(" not in s:
                continue
            stats["candidate_lines"] += 1
            try:
                tree = ast.parse(s[4:])
                if len(tree.body) != 1 or not isinstance(tree.body[0], (ast.Assign, ast.Expr)):
                    raise ValueError
                call = tree.body[0].value
                if (not isinstance(call, ast.Call) or ast.unparse(call.func) != "pd.Series"
                        or not call.args or not isinstance(call.args[0], (ast.Tuple, ast.List))):
                    raise ValueError
                values = ast.literal_eval(call.args[0])
                if not (1 <= len(values) <= LIMIT and all(
                        type(x) in (int, float) and math.isfinite(x) and abs(x) <= 1e6
                        for x in values)):
                    raise ValueError
                key = tuple(map(float, values))
                sources.setdefault(key, []).append(f"Series.{method}:{number}")
                stats["numeric_lines"] += 1
            except (SyntaxError, ValueError, TypeError, OverflowError):
                stats["unsupported_lines"] += 1
    stats["distinct_vectors"] = len(sources)
    return sources, dict(stats)


def candidates(vector, method, key, seed=SEED, *, zero_probs=None):
    """Preserve every input as the first row, padding a singleton with one zero."""
    if zero_probs is not None and (method != "random" or len(zero_probs) != 4
                                   or not all(0 <= p <= 1 for p in zero_probs)):
        raise ValueError("Expected four zero probabilities for random fills")
    x = np.asarray(vector)
    n = max(2, len(x))
    if n > LIMIT:
        raise ValueError("input outside the study budget")
    if len(x) == 1:
        x = np.append(x, np.zeros(1, dtype=x.dtype))
    base = np.tile(x, (n, 1))
    if method == "repeat":
        yield base
        return
    if method == "zero":
        base[1:] = 0
        yield base
        return
    finite = x[np.isfinite(x)]
    scale = min(1_000_001, int(np.max(np.abs(finite))) + 2) if finite.size else 2
    rng = random.Random(f"{seed}:{key}")
    for trial in range(4):
        matrix = base.copy()
        if method == "random":
            alphabet = [0, 1, 2, scale, -scale]
            weights = None
            if zero_probs is not None:
                p = zero_probs[trial]
                weights = [4 * p] + [1 - p] * 4
            cells = rng.choices(alphabet, weights=weights, k=n*(n-1))
            matrix[1:] = np.asarray(cells).reshape(n-1, n)
        elif method == "structured":
            if trial == 0:
                matrix[1:] = 0
            elif trial == 1:
                matrix[1:] = scale
            elif trial == 2:
                matrix[1:] = -scale
            else:
                matrix[1:] = 1
                matrix[1:, 0] = 2
        else:
            raise ValueError("unknown method")
        # Same missing-data budget in both four-candidate arms.
        if trial == 3 and x.dtype.kind == "f":
            matrix[-1, 0] = np.nan
        yield matrix


def reference(op, seq):
    """Scalar Python reference for pandas defaults, with missing values dropped."""
    vals = [float(v) for v in seq if not math.isnan(v)]
    if op in ("var", "std") and len(vals) < 2:
        return np.nan
    if op in ("min", "max", "mean", "median") and not vals:
        return np.nan
    return {"min": min, "max": max, "sum": sum, "prod": math.prod, "mean": statistics.mean,
            "median": statistics.median, "std": statistics.stdev, "var": statistics.variance,
            "count": len, "nunique": lambda v: len(set(v)), "all": all, "any": any}[op](vals)


def frames(op, matrix):
    df = pd.DataFrame(matrix)
    observed = []
    for axis, vectors in [(0, matrix.T), (1, matrix)]:
        actual = getattr(df, op)(axis=axis).to_numpy()
        expected = np.array([reference(op, v) for v in vectors])
        if not equal(actual, expected):
            raise AssertionError(f"reference mismatch for {op}, axis {axis}: {actual} vs {expected}")
        observed.append(actual)
    return observed


def classify(outputs):
    a, b = outputs
    if a.shape != b.shape:
        return "shape"
    if equal(a, b):
        return "hidden"
    shared = np.isfinite(a) & np.isfinite(b)
    return "values" if not equal(a[shared], b[shared]) else "nonfinite"


def score(key, x, execute, methods=METHODS, seed=SEED):
    result = {}
    for method in methods:
        attempts = []
        for m in candidates(x, method, key, seed):
            with warnings.catch_warnings():
                warnings.simplefilter("error", RuntimeWarning)
                try:
                    outputs = execute(m)
                    kind = classify(outputs)
                    attempts.append(dict(kind=kind, matrix=repr(m.tolist()),
                                         columns=repr(outputs[0].tolist()), rows=repr(outputs[1].tolist())))
                except (ValueError, FloatingPointError, RuntimeWarning) as exc:
                    attempts.append(dict(kind="invalid", reason=str(exc), matrix=repr(m.tolist())))
        result[method] = attempts
    return result


def summarize(rows):
    tally = {"cases": len(rows)}
    for method in METHODS:
        groups = [r["attempts"][method] for r in rows]
        successes = [any(x["kind"] == "values" for x in group) for group in groups]
        tally[method] = dict(success=sum(successes), trials=sum(map(len, groups)),
                             misses=[r["id"] for r, ok in zip(rows, successes) if not ok])
    pairs = Counter()
    for row in rows:
        control, proposed = [any(a["kind"] == "values" for a in row["attempts"][m])
                             for m in ("random", "structured")]
        pairs["both" if control and proposed else "random_only" if control else
              "structured_only" if proposed else "neither"] += 1
    tally["paired"] = dict(pairs)
    return tally


def run(methods=METHODS, seed=SEED):
    if pd.__version__ != "2.2.3":
        raise RuntimeError("Use the pinned requirements-transfer.txt")
    original = []
    collect(capture=original)
    numpy_rows = []
    for case_id, name, vector, tail, kw in original:
        def execute(m):
            return [np.asarray(getattr(np, name)(m.copy(), *tail, axis=i, **kw)) for i in (0, -1)]
        numpy_rows.append(dict(id=case_id, api=name, input=repr(vector.tolist()),
                               attempts=score(case_id, vector, execute, methods, seed)))
    inputs, stats = examples()
    frame_rows = []
    for vector, source in inputs.items():
        key = hashlib.sha256(repr(vector).encode()).hexdigest()[:12]
        for op in OPS:
            frame_rows.append(dict(id=f"{op}-{key}", api=op, input=repr(vector), source=source,
                                   attempts=score(key, vector, lambda m: frames(op, m), methods, seed)))
    return dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
                extraction=stats, seed=seed, original=numpy_rows, transfer=frame_rows)


def main():
    result = run()
    OUT.mkdir(exist_ok=True)
    for name in ("original", "transfer"):
        result[name+"_summary"] = summarize(result[name])
        summary = result[name+"_summary"]
        print(name, summary["cases"], {k:summary[k]["success"] for k in METHODS}, summary["paired"])
    print(result["extraction"])
    (OUT / "axis-transfer.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
