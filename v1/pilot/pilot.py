"""A one-option pilot. The only API called from the input data is json.dumps."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def compare(case):
    value = case["input"]
    if not isinstance(value, dict) or not value or not all(
        type(x) in (str, int, bool) for x in value.values()
    ):
        raise ValueError("Use a nonempty, flat JSON object with strings, integers or booleans.")
    if case["target"] not in ("sort_keys", "indent"):
        raise ValueError("Supported targets are sort_keys and indent")
    indent = case["indent"]
    if indent not in (None, 2, 4) or (case["target"] == "indent" and indent is None):
        raise ValueError("Use indent 2 or 4, or null when targeting sort_keys")

    def run_pair(obj):
        options = dict(sort_keys=True, indent=indent)
        original = json.dumps(obj, **options)
        options[case["target"]] = False if case["target"] == "sort_keys" else None
        alternative = json.dumps(obj, **options)
        return {"original": original, "alternative": alternative,
                "visible": original != alternative}

    baseline = run_pair(value)
    suggestion = None
    if not baseline["visible"] and case["target"] == "sort_keys":
        edited = dict(reversed(list(value.items())))
        after = run_pair(edited)
        if after["visible"]:
            suggestion = {"input": edited, **after}
    return {**case, "baseline": baseline, "suggestion": suggestion}


def main():
    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Use a unique id for each case")
    results = [compare(case) for case in cases]
    for row in results:
        state = "visible" if row["baseline"]["visible"] else "hidden on this input"
        print(f'{row["id"]}  |  {row["target"]}  |  {state}')
        if row["suggestion"]:
            print("  Try this input instead:", row["suggestion"]["input"])
    report = ROOT / "results.json"
    report.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(results)} comparisons to {report.name}")


if __name__ == "__main__":
    main()
