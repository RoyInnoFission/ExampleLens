"""Reconstruct matrices and independently verify the saved contrasts with NumPy."""
from collections import defaultdict
import warnings

import numpy as np

from .holdout import DIR, LOCK, LOG, SCORES, FIXED, OPS, PROBS, SEED, SEEDS
from .holdout import dataset, model_answers, model, read, sha, validate


def reductions(m, axis):
    present = ~np.isnan(m)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Degrees of freedom <= 0 for slice")
        results = {op: getattr(np, "nan" + op)(m, axis=axis, ddof=1) for op in ("std", "var")}
    for op in ("sum", "mean", "min", "max", "prod", "median"):
        results[op] = getattr(np, "nan" + op)(m, axis=axis)
    results["count"] = present.sum(axis)
    results["any"] = ((m != 0) & present).any(axis)
    results["all"] = ((m != 0) | ~present).all(axis)
    # NaNs sort last. Count distinct present values, excluding missing entries.
    s = np.sort(m, axis=axis)
    changes = np.diff(s, axis=axis) != 0
    results["nunique"] = 1 + (changes & ~np.isnan(np.take(s, range(1, s.shape[axis]), axis=axis))).sum(axis)
    return results


def check_groups(groups):
    total = 0
    for n, records in groups.items():
        data = np.stack([m for m, _ in records])
        left, right = reductions(data, 1), reductions(data, 2)
        for op in OPS:
            a, b = left[op], right[op]
            diff = ~np.isclose(a, b, rtol=1e-7, atol=1e-10, equal_nan=True)
            visible = (diff & np.isfinite(a) & np.isfinite(b)).any(axis=1)
            kinds = np.where(visible, "values", np.where(diff.any(axis=1), "nonfinite", "hidden"))
            if not np.array_equal(kinds, [k[op] for _, k in records]):
                raise ValueError(f"Independent comparison disagrees on {op}, size {n}")
            total += len(records)
    return total


def verify(include_model=True):
    rows = dataset()
    reports = [read(SCORES)]
    if include_model:
        reports.append(read(DIR / "model-scores.json"))
        if reports[1]["log"] != sha(LOG):
            raise ValueError("Changed inference file")
        answers = model_answers(rows)
    groups = defaultdict(list)
    methods = {}
    for doc in reports:
        if doc["protocol"] != sha(LOCK) or doc["inputs"] != sha(DIR / "inputs.json"):
            raise ValueError("Wrong experiment")
        if methods.keys() & doc["methods"].keys():
            raise ValueError("Repeated method")
        methods.update(doc["methods"])
    expected = {*FIXED, *PROBS}
    if include_model:
        expected.add("qwen")
    if methods.keys() != expected:
        raise ValueError("Missing arm")
    for name, runs in methods.items():
        if set(runs) != set(map(str, SEEDS if name in PROBS else (SEED,))):
            raise ValueError("Missing seed")
        for trial in runs.values():
            for r, saved in zip(rows, trial["rows"], strict=True):
                if saved["key"] != r["key"]:
                    raise ValueError("Mismatched input")
                size = len(r["input"])
                length = 1 if name in ("repeat", "zero") else 4
                if len(saved["attempts"]) != length:
                    raise ValueError("Incorrect number of trials")
                if name == "qwen":
                    decoded = model.decode(r["input"], answers[r["key"]])
                first = dict.fromkeys(OPS)
                for i, item in enumerate(saved["attempts"], 1):
                    m = np.asarray(r["input"] + item["fill"], dtype=float).reshape(size, size)
                    validate(m, r["input"], i, name)
                    if name == "qwen" and not np.array_equal(m, decoded[i-1], equal_nan=True):
                        raise ValueError("Changed model proposal")
                    groups[size].append((m, item["kinds"]))
                    for op in OPS:
                        if first[op] is None and item["kinds"][op] == "values":
                            first[op] = i
                if saved["hits"] != first or first["count"] != (4 if length == 4 else None):
                    raise ValueError("First-hit inconsistency")
    checked = check_groups(groups)
    return rows, methods, checked


if __name__ == "__main__":
    print(verify()[2], "independent matrix-operation checks passed")
