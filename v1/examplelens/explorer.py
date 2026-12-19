"""Build a portable offline report from the saved trials, without running examples."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "reports"


def matrix(text):
    # Only nested numeric/Boolean list representations from the transfer runner.
    text = re.sub(r"(?<!\w)(-?inf|nan)\b", r'"\1"', text)
    return json.loads(text.replace("True", "true").replace("False", "false"))


def prepare(data, hits, counts):
    result = {"seed": data["seed"], "versions": {n: data[n] for n in ("numpy","pandas","python")}}
    for group in ("transfer", "original"):
        rows = data[group]
        ids = {r["id"] for r in rows}
        if len(ids) != len(rows) or not rows:
            raise ValueError("Missing or duplicate case IDs")
        runs = hits[group]
        seeds = [str(data["seed"] + i) for i in range(10)]
        if sorted(runs, key=int) != seeds or [str(c["seed"]) for c in counts] != seeds:
            raise ValueError("Expected ten consecutive seeds")
        for s, ctrl in zip(seeds, counts):
            if set(runs[s]) != ids or any(i not in (1,2,3,4,None) for i in runs[s].values()):
                raise ValueError("Sensitivity cases disagree with transfer data")
            if sum(i is not None for i in runs[s].values()) != ctrl[group]:
                raise ValueError("Invalid control total")
        records = []
        for r in rows:
            row = {k: r[k] for k in ("id", "api", "input")}
            row["source"] = r.get("source", [])
            row["hits"] = [runs[s][r["id"]] for s in seeds]
            for method in ("random","structured"):
                trials = r["attempts"][method]
                if len(trials) != 4:
                    raise ValueError("Incomplete attempt history")
                row[method] = [dict(t, matrix=matrix(t["matrix"])) for t in trials]
            baseline = next((i for i, t in enumerate(row["random"], 1) if t["kind"] == "values"), None)
            if baseline != row["hits"][0]:
                raise ValueError("Primary seed is inconsistent")
            records.append(row)
        result[group] = records
    return result


def curve(rows):
    for n in range(1,5):
        methods = [sum(any(t["kind"] == "values" for t in r[k][:n]) for r in rows)
                   for k in ("structured", "random")]
        controls = [sum(h is not None and h <= n for h in seed) for seed in zip(*(r["hits"] for r in rows))]
        yield (n, *methods, min(controls), sum(controls)/len(controls), max(controls))


def render(data):
    html = (HERE / "explorer.html").read_text(encoding="utf-8")
    payload = json.dumps(data, allow_nan=False, separators=(",",":")).replace("<", r"\u003c")
    return html.replace("<!--BENCHMARK-->", payload)


def main():
    def load(name):
        return json.loads((OUT / name).read_text(encoding="utf-8"))
    data = prepare(load("axis-transfer.json"), load("first-hits.json"), load("random-seeds.json"))
    for group in ("original","transfer"):
        print(group, "attempts / structured / random / min / mean / max")
        for values in curve(data[group]):
            print(*values)
    target = OUT / "explorer.html"
    target.write_text(render(data), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
