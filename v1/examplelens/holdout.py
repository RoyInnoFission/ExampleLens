"""Run fixed-budget comparisons on the locked input sets."""
import sys
import time

import numpy as np
import pandas as pd

from . import model_trial as model
from .adaptive import propose
from .baseline_audit import PROBS, SEEDS
from .holdout_data import DIR, LOCK, check, create, dataset, read, select, sha
from .transfer import OPS, SEED, candidates, classify, frames

LOG = DIR / "qwen.json"
FIXED = ("repeat", "zero", "structured", "open_loop", "adaptive")
SCORES = DIR / "scores.json"


def model_answers(rows):
    log = read(LOG)
    config = dict(model=model.REPO, revision=model.REV, sha256=model.SHA,
                  engine=model.VERSION, temperature=model.TEMP, seed=SEED, threads=4, context=1024)
    if log["config"] != config:
        raise ValueError("Wrong model configuration")
    answers = {}
    for i, (r, out) in enumerate(zip(rows, log["rows"], strict=True)):
        if (r["input"] != out["input"] or model.prompt(r["input"]) != out["prompt"]
                or out["seed"] != SEED + i):
            raise ValueError("Qwen input, prompt or seed changed")
        model.decode(r["input"], out["response"])
        answers[r["key"]] = out["response"]
    return answers


def validate(m, v, trial, method):
    row, alphabet = model.task(v)
    n = len(row)
    if m.shape != (n, n) or not np.array_equal(row, m[0]):
        raise ValueError("Input changed")
    missing = np.zeros_like(m, dtype=bool)
    missing[-1, 0] = trial == 4
    if not np.array_equal(np.isnan(m), missing) or not np.isfinite(m[~missing]).all():
        raise ValueError("Invalid missing-value schedule")
    allowed = row if method == "repeat" else alphabet
    if not np.isin(m[1:][~missing[1:]], allowed).all():
        raise ValueError("Fill outside allowed values")


def score(r, method, seed=SEED, answer=None):
    vector = tuple(r["input"])
    budget = 1 if method in ("zero", "repeat") else 4
    history = []
    hits = dict.fromkeys(OPS)
    trace = []
    if method == "qwen":
        source = iter(model.decode(vector, answer))
    elif method in PROBS:
        source = candidates(vector, "random", r["key"], seed, zero_probs=PROBS[method])
    elif method in ("zero", "repeat", "structured"):
        source = candidates(vector, method, r["key"])
    elif method not in ("open_loop", "adaptive"):
        raise ValueError(method)
    for i in range(1, budget+1):
        if method in ("open_loop", "adaptive"):
            matrix, label = propose(vector, history, feedback=method == "adaptive")
        else:
            matrix, label = next(source), method
        validate(matrix, vector, i, method)
        kinds = {op: classify(frames(op, matrix)) for op in OPS}
        solved = [op for op in OPS if kinds[op] == "values"]
        history.append(solved)
        for op in solved:
            if hits[op] is None:
                hits[op] = i
        trace.append(dict(action=label, fill=[None if np.isnan(x) else float(x)
                                              for x in matrix[1:].flat], kinds=kinds))
    return dict(key=r["key"], hits=hits, attempts=trace)


def run(which):
    if (np.__version__, pd.__version__) != ("2.2.6", "2.2.3"):
        raise RuntimeError("Install requirements-transfer.txt")
    rows = dataset()
    answers = model_answers(rows) if which == "qwen" else {}
    methods = ["qwen"] if which == "qwen" else [*FIXED, *PROBS]
    result = dict(protocol=sha(LOCK), inputs=sha(DIR/"inputs.json"),
                  python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
                  methods={})
    if answers:
        result["log"] = sha(LOG)
    for name in methods:
        trials = {}
        for seed in SEEDS if name in PROBS else [SEED]:
            start = time.perf_counter()
            scores = [score(r, name, seed, answers.get(r["key"])) for r in rows]
            trials[str(seed)] = dict(seconds=time.perf_counter()-start, rows=scores)
            print("Checked", name, seed, len(scores), flush=True)
        result["methods"][name] = trials
    return result


def main(action):
    check()
    if action in ("infer", "infer-fresh"):
        rows = (dataset() if action == "infer" else select(read(DIR/"seed.json")["seed"]))
        model.generate([tuple(r["input"]) for r in rows], LOG)
    elif action in ("controls", "qwen"):
        path = SCORES if action == "controls" else DIR / "model-scores.json"
        result = run(action)
        if path.exists():
            saved = read(path)
            for compare in (saved, result):
                for runs in compare["methods"].values():
                    for trial in runs.values():
                        trial.pop("seconds")
            if saved != result:
                raise ValueError("Replay differs from saved evidence")
            print("Exact replay", path)
        else:
            create(path, result)
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main(sys.argv[1])
