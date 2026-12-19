"""Summarize the saved transfer trial and ten random comparator runs."""
from collections import Counter
import json
from statistics import mean
from .transfer import OUT, OPS, SEED


def successes(rows, method):
    return sum(any(a["kind"] == "values" for a in r["attempts"][method]) for r in rows)


def rate(s, n):
    return f"{s}/{n} ({s/n:.1%})"


def main():
    data = json.loads((OUT / "axis-transfer.json").read_text())
    seeds = json.loads((OUT / "random-seeds.json").read_text())
    if [s["seed"] for s in seeds] != list(range(SEED, SEED + 10)):
        raise ValueError("Re-run the sensitivity study")
    lines = ["# Teaching row and column operations with equal-sized outputs", "",
             f"ExampleLens · Python {data['python']} · NumPy {data['numpy']} · pandas {data['pandas']}", "",
             "A case succeeds when at least one of four candidate matrices gives two equally shaped outputs with a different finite value at the same position. A change of length or of missing values alone earns no credit.", "",
             "| Cases | Structured | Random, first seed | Random, ten-seed mean | Random range |",
             "|---|---:|---:|---:|---:|"]
    detail = []
    for group, label in [("original", "NumPy pilot"), ("transfer", "pandas combinations")]:
        rows = data[group]
        n = len(rows)
        scores = [s[group] for s in seeds]
        if scores[0] != successes(rows,"random"):
            raise ValueError("Seed mismatch")
        lines.append(f"| {label} | {rate(successes(rows,'structured'),n)} | {rate(scores[0],n)} | "
                     f"{mean(scores)/n:.1%} | {min(scores)}–{max(scores)} of {n} |")
        for m in ("structured", "random"):
            kinds = Counter(a["kind"] for r in rows for a in r["attempts"][m])
            detail.append(f"| {label} | {m} | {rate(kinds['values'], 4*n)} | {kinds['invalid']} |")
    lines.extend(["", "## What the budget changes", "",
                  "Individual attempts at seed 7219 give a different ranking. Structured candidates cover more distinct cases, even though fewer attempts succeed overall. Attempts from the same input are related.", "",
                  "| Cases | Method | Successful attempts | Invalid attempts |", "|---|---|---:|---:|",
                  *detail, "", "## pandas results by operation", "",
                  "| Operation | Structured | Random at seed 7219 |", "|---|---:|---:|"])
    for op in OPS:
        rows = [r for r in data["transfer"] if r["api"] == op]
        lines.append(f"| {op} | {rate(successes(rows,'structured'),len(rows))} | "
                     f"{rate(successes(rows,'random'),len(rows))} |")
    lines.extend(["", "### Every structured miss", "", "| Method | Original input | Source in pandas docstring |",
                  "|---|---|---|"])
    for row in data["transfer"]:
        if not successes([row], "structured"):
            lines.append(f"| {row['api']} | {row['input']} | {row['source'][0]} |")
    s = data["extraction"]
    lines.extend(["", "## Scope and protocol", "",
        f"- From {s['candidate_lines']} one-line prompts mentioning pd.Series in the public Series method documentation, the parser accepted {s['numeric_lines']} finite numeric list or tuple literals with 1–8 elements. The {s['unsupported_lines']} others are outside this experiment. After deduplication, {s['distinct_vectors']} vectors were reused across 12 DataFrame operations. These are constructed tasks, not independent documentation examples.",
        "- The NumPy set reuses all 30 one-dimensional pilot inputs. This is an exploratory reanalysis. A singleton gets a trailing zero. Both methods preserve the input as the first row of a square matrix, adding up to seven rows. Larger edits may cost readers more effort.",
        "- Structured edits fill added rows with zeros, a positive constant, a negative constant or a stripe. Random edits sample cells from a bounded alphabet. Both add one missing value on trial four for floating inputs. We use axis 0 vs −1 in NumPy and 0 vs 1 in pandas.",
        "- The first seed yields 393 successes in common on pandas, 34 structured-only, 3 random-only and 2 neither. Random seeds range from 7219 to 7228. This range measures seed variability, not sampling uncertainty.",
        "- A separate scalar Python calculation checks pandas outputs. The study does not test developer comprehension, software quality or how often a documentation author intended to teach axis behavior.",
        "", "## Reproduce", "", "Install requirements-transfer.txt and run these modules in order in the project environment.",
        "", "    python -m examplelens.transfer", "    python -m examplelens.sensitivity",
        "    python -m examplelens.transfer_report", "    python -m unittest discover -s tests", ""])
    (OUT / "transfer-study.md").write_text("\n".join(lines), encoding="utf8")
    print(OUT / "transfer-study.md")


if __name__ == "__main__":
    main()
