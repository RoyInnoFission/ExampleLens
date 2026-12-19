"""Reproducible evaluation. Reference labels are never supplied to the detector."""
import json
import random
import string
import sys
from itertools import combinations, product
from pathlib import Path

from .engine import APIS, analyze, parse

ROOT = Path(__file__).resolve().parents[1]


def synthetic(seed=42177, n=100):
    """Reference decisions use input properties, independently of the API calls."""
    rng = random.Random(seed)

    def word():
        return "".join(rng.choices(string.ascii_lowercase, k=rng.randint(3, 10)))

    for i in range(n):
        value = dict.fromkeys(rng.sample(list("abcdefgh"), rng.randint(1, 4)), i)
        if rng.random() < .35:
            value = dict(sorted(value.items()))
        for api, target in [("json.dumps", "sort_keys"), ("pprint.pformat", "sort_dicts")]:
            yield f"{api}({value!r})", target, list(value) != sorted(value)
        s = word() + rng.choice(["", "", "Ł", "Ω", "क", ""])
        yield f"json.dumps({s!r})", "ensure_ascii", not s.isascii()
        s = word()
        width = rng.randint(3, 9)
        yield f"textwrap.wrap({s!r}, width={width})", "break_long_words", len(s) > width
        fields = [rng.choice(["", "", "", " "]) + word() for _ in range(3)]
        row = ",".join(fields)
        yield f"csv.reader([{row!r}])", "skipinitialspace", any(f.startswith(" ") for f in fields)
        s = ",".join(word() for _ in range(rng.randint(1, 4)))
        yield f"re.split(',', {s!r})", "maxsplit", s.count(",") >= 2
        url = "/" + word() + rng.choice(["#part", "", "", "#"])
        yield f"urlparse({url!r})", "allow_fragments", "#" in url


def metrics(rows):
    tp = fp = tn = fn = corrected = 0
    for r in rows:
        y, p = r["expected_visible"], r["visible"]
        tp += int(y and p)
        fp += int(not y and p)
        tn += int(not y and not p)
        fn += int(y and not p)
        corrected += int(not y and bool(r["suggestion"]))
    total = len(rows)
    return dict(total=total, tp=tp, fp=fp, tn=tn, fn=fn,
                accuracy=(tp + tn) / total if total else None,
                precision=tp / (tp + fp) if tp + fp else None,
                recall=tp / (tp + fn) if tp + fn else None,
                always_visible=(tp + fn) / total if total else None,
                hidden=tn + fp, revealed=corrected,
                reveal_rate=corrected / (tn + fp) if tn + fp else None)


def select_examples(calls, targets, budget):
    """Maximize distinguished pairs for a fixed API and explicit Boolean grid."""
    if not 1 <= len(calls) <= 24 or not 0 <= budget <= 3:
        raise ValueError("Support 1–24 calls and 0–3 extra inputs")
    if not 1 <= len(targets) <= 4 or len(set(targets)) != len(targets):
        raise ValueError("Provide one to four different Boolean options")
    parsed = [parse(s) for s in calls]
    name, _, fixed = parsed[0]
    fn, options = APIS[name]
    if any(t not in options or type(options[t][0]) is not bool for t in targets):
        raise ValueError("Boolean options only")
    if any(n != name or kw != fixed for n, _, kw in parsed) or set(targets) & fixed.keys():
        raise ValueError("Keep all fixed keywords constant and omit the grid options")
    settings = list(product([False, True], repeat=len(targets)))
    pairs = list(combinations(range(len(settings)), 2))
    matrix, evidence = [], []
    for _, args, _ in parsed:
        values = [fn(*args, **fixed, **dict(zip(targets, s))) for s in settings]
        matrix.append(values)
        evidence.append({p for p in pairs if values[p[0]] != values[p[1]]})

    def score(ids):
        return (len(evidence[0].union(*(evidence[i] for i in ids))), -len(ids),
                -sum(len(repr(matrix[i])) for i in ids))

    chosen = max((ids for k in range(budget + 1)
                  for ids in combinations(range(1, len(calls)), k)), key=score)
    return dict(settings=settings, outputs=matrix, selected=[0, *chosen],
                before=len(evidence[0]), after=score(chosen)[0], pairs=len(pairs))


def evaluate():
    cases = json.loads((ROOT / "data/documentation.json").read_text(encoding="utf8"))
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs")
    docs = [{**case, **analyze(case["call"], case["target"])} for case in cases]
    generated = [{**analyze(call, target), "expected_visible": expected}
                 for call, target, expected in synthetic()]
    summary = {"python": sys.version.split()[0], "seed": 42177,
               "documentation": metrics(docs), "generated": metrics(generated),
               "by_target": {t: metrics([r for r in generated if r["target"] == t])
                             for t in sorted({r["target"] for r in generated})}}
    return docs, generated, summary
