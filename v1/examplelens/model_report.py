"""Replay cached Qwen output with no inference or network access."""
from collections import Counter, defaultdict
import hashlib
import json
import statistics

import numpy as np
import pandas as pd

from .transfer import OUT, OPS, SEED, classify, examples, frames
from .model_trial import LOG, REPO, REV, SHA, VERSION, TEMP, decode, prompt

METHODS = ("structured", "random", "qwen")


def vector_key(vector):
    return hashlib.sha256(repr(tuple(vector)).encode()).hexdigest()[:12]


def replay(log, original):
    config = log["config"]
    expected = dict(model=REPO, revision=REV, sha256=SHA, engine=VERSION, temperature=TEMP,
                    seed=SEED, threads=4, context=1024)
    if config != expected:
        raise ValueError("Unexpected model or sampling protocol")
    if (original["seed"], original["numpy"], original["pandas"]) != (SEED, np.__version__, pd.__version__):
        raise ValueError("Baseline versions or seed have changed")
    vectors, _ = examples()
    lookup = {r["id"]: r for r in original["transfer"]}
    if len(log["rows"]) != len(vectors):
        raise ValueError("Generation incomplete. Resume python -m examplelens.model_trial")
    if len(lookup) != len(vectors) * len(OPS) or len(lookup) != len(original["transfer"]):
        raise ValueError("Missing or duplicated control rows")
    rows = []
    for i, (vector, record) in enumerate(zip(vectors, log["rows"], strict=True)):
        if (list(vector) != record["input"] or record["prompt"] != prompt(vector)
                or record["seed"] != SEED+i):
            raise ValueError(f"Unexpected model input at position {i}")
        key = vector_key(vector)
        proposals = decode(vector, record["response"])
        for op in OPS:
            case = lookup[f"{op}-{key}"]
            if case["input"] != repr(vector) or case["api"] != op:
                raise ValueError("Control input mismatch")
            attempts = {k: case["attempts"][k] for k in ("random", "structured")}
            attempts["qwen"] = []
            for m in proposals:
                if not np.array_equal(m[0, :len(vector)], vector):
                    raise ValueError("First row changed")
                values = frames(op, m)
                attempts["qwen"].append(dict(kind=classify(values), matrix=repr(m.tolist()),
                                             columns=repr(values[0].tolist()), rows=repr(values[1].tolist())))
            if any(len(v) != 4 for v in attempts.values()):
                raise ValueError("Unbalanced attempt budget")
            rows.append({**case, "attempts": attempts})
    return rows


def solved(r, method, budget=4):
    return any(a["kind"] == "values" for a in r["attempts"][method][:budget])


def counts(rows, budget=4):
    return {k: sum(solved(r, k, budget) for r in rows) for k in METHODS}


def paired(rows):
    out = Counter()
    for r in rows:
        a, b = solved(r, "structured"), solved(r, "qwen")
        out["both" if a and b else "structured_only" if a else "qwen_only" if b else "neither"] += 1
    return {k: out[k] for k in ("both", "structured_only", "qwen_only", "neither")}


def summary(rows, log):
    by_input = defaultdict(list)
    for row in rows:
        by_input[row["input"]].append(row)
    complete = {k: sum(all(solved(r,k) for r in group) for group in by_input.values()) for k in METHODS}
    return dict(total=len(rows), inputs=len(by_input),
                solved=[counts(rows,i) for i in range(1,5)], paired=paired(rows),
                operations={op: counts([r for r in rows if r["api"] == op]) for op in OPS},
                complete_vectors=complete,
                final_gains={k: dict(Counter(r["api"] for r in rows if solved(r,k)
                                              and not solved(r,k,3))) for k in METHODS},
                identical_fills=sum(len(set(r["response"].splitlines())) == 1 for r in log["rows"]),
                unique_candidates={k: sum(len({trial["matrix"] for trial in group[0]["attempts"][k]})
                                          for group in by_input.values()) for k in METHODS},
                prompt_tokens=sum(r["tokens"]["prompt_tokens"] for r in log["rows"]),
                generated_tokens=sum(r["tokens"]["completion_tokens"] for r in log["rows"]),
                inference_seconds=round(sum(r["seconds"] for r in log["rows"]),2))


def write_report(s, controls):
    def metric(x, total):
        return f"{x}/{total} ({x/total:.1%})"
    n, v = s["total"], s["inputs"]
    lines = ["# Can a local coding model reveal the effect of changing axis?", "",
             "ExampleLens · pandas transfer study · four candidates per input", "",
             f"Each method received the same {v} input vectors. Each vector was reused across "
             f"{len(OPS)} operations, giving {n} paired tasks. A successful edit changes a finite "
             "value at the same output position while preserving shape. A task counts once as soon "
             "as any of its permitted attempts works.", "",
             "## Success within each attempt budget", "",
             "| Up to | Structured | Random, seed 7219 | Qwen |",
             "|---:|---:|---:|---:|"]
    for i, row in enumerate(s["solved"],1):
        lines.append(f"| {i} | " + " | ".join(metric(row[k], n) for k in METHODS) + " |")
    c = [r["transfer"] for r in controls]
    if len(c) != 10 or c[0] != s["solved"][-1]["random"]:
        raise ValueError("Run the sensitivity experiment on matching data")
    p = s["paired"]
    lines.extend(["", f"The ten random seeds solved {min(c)}–{max(c)} tasks at four attempts, "
                  f"averaging {statistics.mean(c)/n:.1%}. Qwen was sampled once per input. "
                  "Its seed variability was not estimated.", "",
                  "## Where the methods disagree", "",
                  f"Structured and Qwen both succeeded on {p['both']} tasks. Structured alone "
                  f"succeeded on {p['structured_only']}, Qwen alone on {p['qwen_only']}, and "
                  f"neither on {p['neither']}.", "",
                  f"| Operation (out of {v}) | Structured | Random | Qwen |", "|---|---:|---:|---:|"])
    for op, result in s["operations"].items():
        lines.append(f"| {op} | " + " | ".join(str(result[k]) for k in METHODS) + " |")
    lines.extend(["", "## Where the fourth attempt helped", "",
                  "The fourth trial always inserts one missing value, independently of the proposal. "
                  "That choice makes count particularly easy to distinguish. The following are new "
                  "successes relative to the first three trials.", ""])
    for method in METHODS:
        gains = s["final_gains"][method]
        lines.append(f"- {method} gained {sum(gains.values())} cases. " +
                     ", ".join(f"{name} ({amount})" for name, amount in gains.items()))
    lines.extend(["", f"On {s['identical_fills']} of {v} inputs, Qwen proposed the same fill four times "
                  "before the missing value was added. After excluding count, there are "
                  f"{n-v} combinations. Successes are " + ", ".join(
                      f"{m} ({s['solved'][-1][m] - s['operations']['count'][m]})" for m in METHODS) + ".",
                  "", "## Checks at the input level", "",
                  "| Method | Vectors solved for every operation | Distinct matrices within vectors |",
                  "|---|---:|---:|"])
    for k in METHODS:
        lines.append(f"| {k} | {metric(s['complete_vectors'][k],v)} | {s['unique_candidates'][k]}/{v*4} |")
    lines.extend(["", "## How the comparison was run", "",
                  f"- [Qwen2.5-Coder 0.5B Instruct](https://huggingface.co/{REPO}/tree/{REV}) "
                  f"Q4_K_M ran locally via llama-cpp-python {VERSION}. The prompt included the vector "
                  "and operation names. It contained no test outputs or baseline scores.",
                  "- A grammar restricted the model to digits selecting zero, one, two, or a positive "
                  "or negative scale. The model proposed the added rows. All three methods shared "
                  "the original first row, singleton padding, square dimensions and a missing value "
                  "in the fourth attempt. Duplicates consume budget. No response was executed as code.",
                  f"- The model produced {s['generated_tokens']} tokens after {s['prompt_tokens']} "
                  f"prompt tokens in {s['inference_seconds']:.1f} seconds of recorded generation calls. "
                  "These timings exclude setup, verification and scoring.",
                  "- We checked pandas outputs against separate Python reductions. The comparison "
                  "matches attempts, with different computation costs. The inputs were reused from "
                  "a development study. This experiment does not establish generalization, learner "
                  "comprehension or performance of larger models.", "",
                  "## Reproduction", "",
                  "The archive includes raw prompts, responses, seed totals and case-level results. "
                  "Place qwen-candidates.json in reports next to the transfer results to replay using "
                  "the project environment. The scorer requires no model weights.", "",
                  "    python -m examplelens.model_report", ""])
    return "\n".join(lines)


def main():
    log = json.loads(LOG.read_text(encoding="utf8"))
    original = json.loads((OUT/"axis-transfer.json").read_text(encoding="utf8"))
    seeds = json.loads((OUT/"random-seeds.json").read_text(encoding="utf8"))
    rows = replay(log, original)
    s = summary(rows, log)
    report = write_report(s, seeds)
    (OUT/"model-study.md").write_text(report,encoding="utf8")
    (OUT/"model-results.json").write_text(json.dumps(dict(summary=s, cases=rows),indent=2),encoding="utf8")
    print(json.dumps(s,indent=2))


if __name__ == "__main__":
    main()
