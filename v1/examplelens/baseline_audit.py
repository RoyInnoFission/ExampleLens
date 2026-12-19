"""Paired sensitivity analysis for the pandas axis task, with cached model proposals."""
import json
import sys
from statistics import mean

import numpy as np
import pandas as pd

from .model_report import vector_key
from .transfer import OUT, OPS, SEED, candidates, classify, examples, frames

SEEDS = tuple(range(SEED, SEED + 10))
PROBS = {"uniform": (0.2,) * 4, "balanced": (0.5,) * 4,
         "varied": (0.1, 0.3, 0.7, 0.9)}
GROUPS = {"All operations": (), "Excluding any": ("any",),
          "Excluding any and all": ("any", "all"),
          "Excluding any, all and count": ("any", "all", "count")}


def hit(kinds):
    return next((i for i, kind in enumerate(kinds, 1) if kind == "values"), None)


def evaluate(vectors, seed, probs):
    hits = {}
    for vector in vectors:
        key = vector_key(vector)
        matrices = list(candidates(vector, "random", key, seed, zero_probs=probs))
        for op in OPS:
            kinds = [classify(frames(op, m)) for m in matrices]
            hits[f"{op}-{key}"] = hit(kinds)
    return hits


def controls(vectors, cached, uniform):
    expected = {f"{op}-{vector_key(v)}": (op, repr(v)) for v in vectors for op in OPS}
    if (len(cached) != len(expected) or
            {r["id"]: (r["api"], r["input"]) for r in cached} != expected):
        raise ValueError("Model comparison and pandas inputs differ")
    if set(uniform) != set(map(str, SEEDS)) or any(set(h) != set(expected) for h in uniform.values()):
        raise ValueError("Random comparison has missing or unexpected seeds or cases")
    fixed = {}
    for method in ("structured", "qwen", "random"):
        hits = {}
        for row in cached:
            attempts = row["attempts"][method]
            if len(attempts) != 4:
                raise ValueError("Expected four attempts")
            hits[row["id"]] = hit(a["kind"] for a in attempts)
        fixed[method] = {"fixed": hits}
    if fixed.pop("random")["fixed"] != uniform[str(SEED)]:
        raise ValueError("Original seed does not match model comparison")
    return fixed


def count_cases(hits, excluded=(), budget=4):
    return sum(t is not None and t <= budget for key, t in hits.items()
               if key.split("-", 1)[0] not in excluded)


def run():
    if (pd.__version__, np.__version__) != ("2.2.3", "2.2.6"):
        raise RuntimeError("Use requirements-transfer.txt")
    vectors, _ = examples()
    cached = json.loads((OUT / "model-results.json").read_text(encoding="utf8"))["cases"]
    uniform = json.loads((OUT / "first-hits.json").read_text(encoding="utf8"))["transfer"]
    runs = controls(vectors, cached, uniform)
    for name, probs in PROBS.items():
        runs[name] = {}
        for seed in SEEDS:
            scores = evaluate(vectors, seed, probs)
            if name == "uniform" and scores != uniform[str(seed)]:
                raise ValueError(f"First hits do not reproduce for seed {seed}")
            runs[name][str(seed)] = scores
            print(name, seed, [count_cases(scores, exc) for exc in GROUPS.values()], flush=True)
    return dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
                inputs={vector_key(v): v for v in vectors}, zero_probability=PROBS, first_hits=runs)


LABELS = {"structured": "Structured", "uniform": "Random 20%", "balanced": "Random 50%",
          "varied": "Random 10/30/70/90%", "qwen": "Qwen 0.5B"}


def report(data):
    runs = data["first_hits"]
    n = len(data["inputs"])
    total = n * len(OPS)
    def avg(name, excluded=(), budget=4):
        return mean(count_cases(h, excluded, budget) for h in runs[name].values())

    def table(title, rows):
        lines.extend(["", "## " + title, "", "| Group | Cases | " + " | ".join(LABELS.values()) + " |",
                      "|---|---:|" + "---:|" * len(LABELS)])
        for label, size, excluded, budget in rows:
            cells = [f"{avg(name, excluded, budget):g}" for name in LABELS]
            lines.append(f"| {label} | {size} | " + " | ".join(cells) + " |")

    rules = avg("structured")
    varied = [count_cases(h) for h in runs["varied"].values()]
    lines = ["# ExampleLens | How the random baseline changes the result", "",
             f"With four tries, structured fills solved **{rules:g}/{total}** cases. "
             f"Varying the probability of a zero across tries solved **{mean(varied):g}/{total}** "
             f"on average. Across {len(varied)} seeds, it beat structured fills on "
             f"{sum(x > rules for x in varied)} and tied on {sum(x == rules for x in varied)}.", "",
             f"Excluding the **any** operation leaves {n*(len(OPS)-1)} cases. Structured fills solved "
             f"{avg('structured', ('any',)):g}. The original random method averaged "
             f"{avg('uniform', ('any',)):g}. "
             "The aggregate tie can conceal differences on individual operations.", "",
             "The best observed method also depends on the attempt limit. Qwen led on the first "
             "try, structured fills led after two and three tries, and the varying zero schedule "
             "led after four. A fresh set of inputs is needed to test whether this pattern repeats.", "",
             "These are exploratory comparisons on the same documentation inputs. "
             "We chose the new baselines after seeing the original results.", "",
             "## Four attempts", "", "| Method | Solved | Success | Range across seeds |",
             "|---|---:|---:|---:|"]
    for name, label in LABELS.items():
        scores = [count_cases(h) for h in runs[name].values()]
        span = f"{min(scores)} to {max(scores)}" if len(scores) > 1 else "Fixed run"
        lines.append(f"| {label} | {mean(scores):g} | {mean(scores)/total:.2%} | {span} |")
    lines.extend(["", "Random results average seeds 7219 through 7228. Qwen uses one saved "
                  "generation run with constrained decoding. All methods share a candidate limit. "
                  "Generation costs differ."])
    table("Cumulative successes by attempt limit",
          [(f"{b} tries" if b > 1 else "1 try", total, (), b) for b in range(1, 5)])
    table("Removing operations from the score",
          [(s, n*(len(OPS)-len(exc)), exc, 4) for s, exc in GROUPS.items()])
    table("Successes by operation", [(op, n, set(OPS)-{op}, 4) for op in OPS])
    lines.extend(["", "## Why zeros matter", "",
                  "For any, an all-zero row can give False where the corresponding column gives True. "
                  "If three new cells are independent, the chance that all three are zero is 0.8% "
                  "at a 20% zero rate and 34.3% at a 70% rate. This illustrates one mechanism. "
                  "Those probabilities describe a row before missing-value insertion, not case success.", "",
                  "On attempt four the evaluator inserts a missing value in the bottom-left cell "
                  "for every method. This guarantees a count contrast on each input. "
                  "All 36 additional structured successes at attempt four come from count.", "",
                  "## Paired seed totals", "",
                  "| Seed | Random 20% | Random 50% | Random 10/30/70/90% | Random 20% excluding any |",
                  "|---|---:|---:|---:|---:|"])
    for seed in map(str, SEEDS):
        scores = [count_cases(runs[name][seed]) for name in PROBS]
        scores.append(count_cases(runs["uniform"][seed], ("any",)))
        lines.append(f"| {seed} | " + " | ".join(map(str, scores)) + " |")
    lines.extend(["", "## Scope and replay", "",
                  f"Python {data['python']}, NumPy {data['numpy']}, pandas {data['pandas']}. "
                  f"{n} numeric vectors from Series documentation are reused across {len(OPS)} DataFrame "
                  "operations. The case count includes correlated observations. Additional seeds change "
                  "the proposed fills only. No developer comprehension or predictive accuracy was measured.", "",
                  "Each vector forms the first row of a square matrix, padding a singleton with zero. "
                  "Each attempt samples the remaining cells using a common random stream per vector and seed. "
                  "A zero has the indicated probability, with the remainder split evenly among 1, 2, "
                  "a positive scale and its negative. All operations share each proposal. "
                  "A case succeeds on the first equal-shape axis comparison with a finite difference "
                  "beyond the numeric tolerance. All random outputs are checked against scalar reductions.", "",
                  "In the replay bundle, install requirements-transfer.txt and run the following commands. "
                  "The first command scores the saved model responses offline. The second verifies each "
                  "original random first hit and evaluates both new schedules. In baseline-audit.json, "
                  "first_hits stores the first successful attempt or null for a miss.", "",
                  "    python -m examplelens.model_report", "    python -m examplelens.baseline_audit",
                  "    python -m unittest discover -s tests", ""])
    return "\n".join(lines)


def main():
    data = run()
    (OUT / "baseline-audit.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    (OUT / "baseline-audit.md").write_text(report(data), encoding="utf8")
    print(OUT / "baseline-audit.md")


if __name__ == "__main__":
    main()
