"""Run a separate compatibility check against pinned CPython examples."""
import ast
import json
import re
import sys

from .engine import analyze
from .study import ROOT


def check_queries():
    data = json.loads((ROOT / "data/url_fixtures.json").read_text(encoding="utf-8"))
    rows = []
    seen = set()
    for case in data["cases"]:
        query, keep = ast.literal_eval(case["pair"])
        seen.add(query)
        if case["api"] == "parse_qsl":
            drop = [(key, val) for key, val in keep if val]
        else:
            drop = {key: [v for v in values if v] for key, values in keep.items()
                    if any(values)}
        call = f"urllib.parse.{case['api']}({query!r})"
        run = analyze(call, "keep_blank_values")
        matches = [ast.literal_eval(x) == y for x, y in zip(run["outputs"], [drop, keep], strict=True)]
        suggestion = run["suggestion"]
        edit_ok = None
        if drop == keep:
            edit_ok = False
            if suggestion:
                a, b = map(ast.literal_eval, suggestion["outputs"])
                key, blank = (b"example", b"") if isinstance(query, bytes) else ("example", "")
                if isinstance(keep, list):
                    revised = keep + [(key, blank)]
                else:
                    revised = {**keep, key: keep.get(key, []) + [blank]}
                edit_ok = a == drop and b == revised
        rows.append({**run, "source": f"{data['source']}#L{case['line']}",
                     "expected": [repr(drop), repr(keep)], "matches": matches,
                     "visibility_correct": run["visible"] == (keep != drop),
                     "edit_verified": edit_ok})
    summary = dict(python=sys.version.split()[0], calls=len(rows), distinct_inputs=len(seen),
                   outputs=2 * len(rows), matched=sum(sum(r["matches"]) for r in rows),
                   correct_visibility=sum(r["visibility_correct"] for r in rows),
                   hidden=sum(r["edit_verified"] is not None for r in rows),
                   verified_edits=sum(r["edit_verified"] is True for r in rows))
    return summary, rows


def check_regex_classes():
    """Audit only the consuming atoms of documentation case re-1020."""
    result = {}
    for atom in (r"\w", "=", r"\d"):
        first = re.compile(atom).fullmatch
        second = re.compile(atom, re.IGNORECASE).fullmatch
        result[atom] = sum(bool(first(c)) != bool(second(c))
                           for c in map(chr, range(sys.maxunicode + 1)))
    return {"code_points_per_atom": sys.maxunicode + 1, "membership_differences": result}


def main():
    summary, cases = check_queries()
    summary["re-1020"] = check_regex_classes()
    folder = ROOT / "reports"
    folder.mkdir(exist_ok=True)
    (folder / "upstream.json").write_text(json.dumps({"summary": summary, "cases": cases}, indent=2),
                                          encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if (any(summary["re-1020"]["membership_differences"].values())
            or summary["matched"] != summary["outputs"]
            or summary["correct_visibility"] != summary["calls"]
            or summary["verified_edits"] != summary["hidden"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
