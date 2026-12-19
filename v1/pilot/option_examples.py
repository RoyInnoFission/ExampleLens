"""Contrast API options using real Python calls. Python 3.10+, no dependencies.

Run: python option_examples.py
     python option_examples.py --test
     python option_examples.py --budget 1 --allow-combined

Illustrative fixtures only. No downloaded code, repository access or model calls.
"""
import argparse
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys
import textwrap
from typing import Callable


@dataclass(frozen=True)
class Task:
    label: str
    options: tuple[str, str]
    invoke: Callable
    seed: object
    edits: tuple
    combined: object


def wrap(text, **options):
    return textwrap.wrap(text, width=6, **options)


TASKS = (
    Task("json.dumps", ("sort_keys", "ensure_ascii"), json.dumps,
         {"a": "tea", "b": "milk"},
         ({"b": "milk", "a": "tea"}, {"a": "thé", "b": "milk"}),
         {"b": "milk", "a": "thé"}),
    Task("textwrap.wrap(width=6)", ("break_long_words", "break_on_hyphens"),
         wrap, "tea", ("teapots", "tea-cup"), "tea-cup teapots"),
)
CONFIGS = tuple(product((False, True), repeat=2))
PAIRS = tuple(combinations(range(len(CONFIGS)), 2))


def observe(task, item):
    """Compare literal serialized text or lists of lines, preserving order."""
    def run():
        return tuple(task.invoke(item, **dict(zip(task.options, cfg))) for cfg in CONFIGS)
    values = run()
    if values != run():
        raise ValueError("Unstable observation, exclude this input")
    return values


def distinct_pairs(values):
    return {(a, b) for a, b in PAIRS if values[a] != values[b]}


def select(rows, budget):
    """Exact search over a small candidate pool. Always retain row zero."""
    coverage = [distinct_pairs(row) for row in rows]
    def score(ids):
        separated = coverage[0].union(*(coverage[i] for i in ids))
        return len(separated), -len(ids), -sum(len(repr(rows[i])) for i in ids)
    choices = (ids for n in range(min(budget, len(rows)-1)+1)
               for ids in combinations(range(1, len(rows)), n))
    best = max(choices, key=score)
    return best, score(best)[0]


def demo(task, budget, combined):
    inputs = (task.seed,) + task.edits + ((task.combined,) if combined else ())
    rows = [observe(task, x) for x in inputs]
    chosen, count = select(rows, budget)
    print("\n" + task.label + "  " + ", ".join(task.options))
    print("0 means False and 1 means True, in the option order above.")
    for i in (0,) + chosen:
        print("Original" if i == 0 else "Added", repr(inputs[i]))
        for cfg, value in zip(CONFIGS, rows[i]):
            print(f"  {int(cfg[0])}{int(cfg[1])}  {value!r}")
    print(f"Pairs distinguished: {len(distinct_pairs(rows[0]))}/{len(PAIRS)}"
          f" -> {count}/{len(PAIRS)} with {len(chosen)} extra input(s)")


def check():
    for task in TASKS:
        rows = [observe(task, x) for x in (task.seed,) + task.edits + (task.combined,)]
        assert select(rows, 0) == ((), 0)
        assert select(rows[:3], 1)[1] in (4, 5)
        assert select(rows[:3], 2) == ((1, 2), 6)
        assert select(rows, 2) == ((3,), 6)
        assert select([rows[3], rows[3]], 1) == ((), 6)
    assert observe(TASKS[1], "tea-cup")[1] == ["tea-", "cup"]
    assert observe(TASKS[1], "tea-cup")[2] == ["tea-cu", "p"]
    assert observe(TASKS[0], TASKS[0].edits[0])[0].startswith('{"b"')
    print("All checks passed for both illustrative tasks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--budget", type=int, choices=(0, 1, 2, 3), default=2)
    parser.add_argument("--allow-combined", action="store_true")
    args = parser.parse_args()
    print("Python", sys.version.split()[0])
    if args.test:
        check()
    else:
        for item in TASKS:
            demo(item, args.budget, args.allow_combined)
