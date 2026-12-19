"""Produce a standalone comparison, a compact Markdown report and tidy CSV."""
import csv
import json
import numpy as np

from .holdout import DIR, LOCK, LOG, OPS, PROBS, read, sha
from .holdout_verify import verify

LABELS = {"adaptive": "Adaptive", "open_loop": "Same start, no feedback",
          "structured": "Structured", "varied": "Random, variable zero rate",
          "balanced": "Random, 50% zeros", "uniform": "Random, 20% zeros",
          "qwen": "Qwen 0.5B", "repeat": "Repeat once", "zero": "Zero once"}
GROUPS = {"fresh": "Fresh synthetic inputs", "banknote": "UCI banknote measurements"}


def summary(rows, methods, group):
    idx = [i for i, r in enumerate(rows) if r["dataset"] == group]
    n = len(idx)
    arms, values = {}, {}
    for name, trials in methods.items():
        first = np.array([[[run["rows"][i]["hits"][op] or 5 for op in OPS] for i in idx]
                          for run in trials.values()])
        solved = first <= 4
        by_seed = solved.sum(axis=(1, 2))
        values[name] = solved.mean(axis=0)
        arms[name] = dict(curve=[float((first <= t).sum(axis=(1, 2)).mean()) for t in range(1, 5)],
                          span=[int(by_seed.min()), int(by_seed.max())],
                          by_seed=dict(zip(trials, by_seed.tolist())),
                          full=float(solved.all(axis=2).sum(axis=1).mean()),
                          ops=dict(zip(OPS, values[name].sum(axis=0).round(6).tolist())),
                          noncount=float(np.delete(values[name], OPS.index("count"), axis=1).sum()))
    diff = 100 * (values["adaptive"] - values["varied"]).mean(axis=1)
    rng = np.random.default_rng(8021)
    boot = rng.choice(diff, size=(10000, n), replace=True).mean(axis=1)
    fixed = next(iter(methods["open_loop"].values()))["rows"]
    adapt = next(iter(methods["adaptive"].values()))["rows"]
    changed = [rows[i]["key"] for i in idx if any(
        a["fill"] != b["fill"] for a, b in zip(adapt[i]["attempts"], fixed[i]["attempts"]))]
    different_hits = sum(adapt[i]["hits"][op] != fixed[i]["hits"][op] for i in idx for op in OPS)
    return dict(n=n, cases=n*len(OPS), arms=arms, pp=float(diff.mean()),
                interval=np.percentile(boot, [2.5, 97.5]).tolist(),
                changed=changed, different_hits=different_hits)


def markdown(result):
    lines = ["# ExampleLens | Held-out pandas axis comparison", "",
             "A success means that the two axis settings give at least one different finite value "
             "with identical output shapes. Every matrix serves all twelve operations. "
             "The experiment tests example generation. It does not measure classification accuracy or comprehension.", ""]
    for key, title in GROUPS.items():
        g = result["groups"][key]
        n, total = g["n"], g["cases"]
        lines.extend([f"## {title}", "", f"{n} vectors, {total} related operation cases. "
                      "Counts are cumulative. Random rows give ten-seed means. Full inputs have all twelve successes.", "",
                      "| Method | 1 try | 2 tries | 3 tries | 4 tries | Final rate | Full inputs | Seed range |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|"])
        for name, label in LABELS.items():
            a = g["arms"][name]
            cells = [f"{x:g}" for x in a["curve"]]
            if name in ("repeat", "zero"):
                cells[1:] = ["-"] * 3
            span = "{} to {}".format(*a["span"]) if name in PROBS else "Fixed"
            lines.append(f"| {label} | " + " | ".join(cells) +
                         f" | {a['curve'][-1]/total:.2%} | {a['full']:g}/{n} | {span} |")
        lines.extend(["", f"Adaptive minus variable-density random at four attempts was **{g['pp']:+.2f} "
                      f"percentage points**. The descriptive 95% paired bootstrap interval was "
                      f"{g['interval'][0]:+.2f} to {g['interval'][1]:+.2f} points.", "",
                      f"Feedback changed the proposed fills on {len(g['changed'])} of {n} inputs. "
                      f"The first successful attempt differed from the no-feedback version on "
                      f"{g['different_hits']} of {total} cases.", "",
                      f"### Final successes by operation out of {n}", "",
                      "| Operation | Adaptive | No feedback | Rules | Variable | 50% | 20% | Qwen | Repeat | Zero |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for op in OPS:
            cells = [f"{g['arms'][k]['ops'][op]:g}" for k in LABELS]
            lines.append(f"| {op} | " + " | ".join(cells) + " |")
        lines.extend([f"| Without count (of {11*n}) | " +
                      " | ".join(f"{g['arms'][k]['noncount']:g}" for k in LABELS) + " |", ""])
    lines.extend(["## What did feedback add?", ""])
    if all(g["different_hits"] == 0 for g in result["groups"].values()):
        lines.extend(["The same opening edit followed by fixed fills matched adaptive search on "
                      "every case at every budget. The data support the value of the opening edit. "
                      "They provide no evidence that the extra feedback logic improved coverage.", ""])
    lines.extend(["## What the opening edit does", "",
                  "For three or more entries the second row is a constant above every original value "
                  "and the remaining rows are zero. The high row has zero variance and one distinct value, "
                  "while its corresponding column contains both a high value and zero. The zero row makes "
                  "any false while its column contains a nonzero value. For two entries the new row flips "
                  "the truth of the two original entries in reverse order. Later edits can target any remaining "
                  "minimum, maximum or other failure. The ablation keeps the same opening and uses fixed "
                  "positive and negative rows at attempts two and three.", "",
                  "The fixed second edit explains why feedback can be redundant here. For a two-entry "
                  "input [a, b] it appends [s, s] where s exceeds both absolute values. The new row has "
                  "minimum s, while the second column has minimum b. The first column has maximum s, "
                  "while the first row has maximum below s. This single edit already covers both extrema.", "",
                  "For all four-attempt methods, the shared missing value guarantees a count contrast on "
                  "attempt four. With no missing values, the first three attempts can solve at most 11 of 12 "
                  "operations. Repeat and zero are one-shot controls. Their reported rate is for one try.", "",
                  "## Validation and scope", "",
                  f"The locked scorer used pandas 2.2.3 with Python scalar references. Independent NumPy "
                  f"reconstruction verified {result['checks']:,} matrix-operation comparisons. Floating "
                  "comparisons use rtol 1e-7 and atol 1e-10. The budget limits proposals, not runtime or "
                  "feedback access. Random seeds 7219 through 7228 use paired streams. "
                  f"One local Qwen2.5-Coder 0.5B Instruct Q4_K_M run generated 72 constrained responses "
                  f"in {result['generation_seconds']:.1f} seconds of recorded inference.", "",
                  "The primary contrast uses the fresh synthetic set and the variable-density baseline. "
                  "Intervals resample whole vectors 10,000 times after averaging seeds. They describe input "
                  "variability conditional on these seeds. Each vector contributes twelve related cases. "
                  "All inputs were selected after a local code lock. This is a local audit trail without "
                  "independent time certification. The pandas operations were known during development. "
                  "Prior exposure of Qwen to the public dataset is unknown.", "",
                  "The external sample contains 24 shuffled rows with class labels omitted from "
                  "[Lohweg, V. (2012), Banknote Authentication, UCI Machine Learning Repository]"
                  "(https://doi.org/10.24432/C55P57), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
                  "The replay archive includes the original UCI zip, selection seed and selected row numbers.", "",
                  "Protocol SHA-256 \x60" + result["protocol"] + "\x60", ""])
    return "\n".join(lines)


def main():
    rows, methods, checked = verify()
    result = dict(protocol=sha(LOCK), checks=checked,
                  generation_seconds=sum(r["seconds"] for r in read(LOG)["rows"]),
                  groups={key: summary(rows, methods, key) for key in GROUPS})
    (DIR / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    (DIR / "comparison.md").write_text(markdown(result), encoding="utf8")
    with (DIR / "first-hits.csv").open("w", newline="", encoding="utf8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["dataset", "input_id", "method", "run", *OPS])
        for method, runs in methods.items():
            for seed, run in runs.items():
                for row, item in zip(rows, run["rows"], strict=True):
                    writer.writerow([row["dataset"], row["key"], method, seed if method in PROBS else "fixed",
                                     *[item["hits"][op] for op in OPS]])
    template = (DIR.parents[1]/"examplelens"/"holdout_view.html").read_text(encoding="utf8")
    adaptive_rows = next(iter(methods["adaptive"].values()))["rows"]
    payload = dict(**result, labels=LABELS, ops=OPS, rows=rows, adaptive=adaptive_rows)
    (DIR / "comparison.html").write_text(
        template.replace("/*DATA*/", json.dumps(payload).replace("<", "\\u003c")), encoding="utf8")
    print(markdown(result).split("###")[0])


if __name__ == "__main__":
    main()
