"""A deliberately narrow adapter layer for deterministic standard-library calls."""
import ast
import csv
import difflib
import json
import pprint
import re
import textwrap
from urllib.parse import parse_qs, parse_qsl, urlparse


def read_rows(rows, **kwargs):
    return list(csv.reader(rows, **kwargs))


# For each switch the first entry is the normal default.
APIS = {
    "json.dumps": (json.dumps, {"sort_keys": (False, True), "ensure_ascii": (True, False),
                               "indent": (None, 2), "separators": (None, (",", ":"))}),
    "textwrap.shorten": (textwrap.shorten, {"placeholder": (" [...]", "...")}),
    "textwrap.wrap": (textwrap.wrap, {"break_long_words": (True, False),
                                     "break_on_hyphens": (True, False)}),
    "re.split": (re.split, {"maxsplit": (0, 1), "flags": (0, re.I)}),
    "re.findall": (re.findall, {"flags": (0, re.I)}),
    "re.sub": (re.sub, {"flags": (0, re.I)}),
    "csv.reader": (read_rows, {"skipinitialspace": (False, True)}),
    "pprint.pformat": (pprint.pformat, {"indent": (1, 4), "depth": (None, 2),
                                       "compact": (False, True), "sort_dicts": (True, False)}),
    "urllib.parse.urlparse": (urlparse, {"allow_fragments": (True, False)}),
    "urllib.parse.parse_qsl": (parse_qsl, {"keep_blank_values": (False, True)}),
    "urllib.parse.parse_qs": (parse_qs, {"keep_blank_values": (False, True)}),
    "difflib.get_close_matches": (difflib.get_close_matches, {"cutoff": (0.6, 0.99)}),
}
ALIASES = {"urlparse": "urllib.parse.urlparse", "get_close_matches": "difflib.get_close_matches"}
PATTERNS = {r"\W+", r"(\W+)", "[a-f]+", r"\b", r"\W*", r"(\W*)", r"\bf[a-z]*",
            r"(\w+)=(\d+)", r"\sAND\s", ",", ":", " "}


def literal(node):
    if ast.unparse(node) in {"re.I", "re.IGNORECASE"}:
        return re.I
    return ast.literal_eval(node)


def parse(source):
    if len(source) > 4096:
        raise ValueError("Snippet too long")
    node = ast.parse(source.strip(), mode="eval").body
    if (isinstance(node, ast.Call) and ast.unparse(node.func) == "print"
            and len(node.args) == 1 and not node.keywords):
        node = node.args[0]
    if not isinstance(node, ast.Call):
        raise ValueError("Expected a single literal API call")
    name = ast.unparse(node.func)
    name = ALIASES.get(name, name)
    if name not in APIS:
        raise ValueError("Unsupported API")
    args = [literal(a) for a in node.args]
    kw = {k.arg: literal(k.value) for k in node.keywords}
    if not args or len(kw) != len(node.keywords) or None in kw:
        raise ValueError("Require explicit arguments")
    if name == "re.split" and len(args) == 3 and "maxsplit" not in kw:
        kw["maxsplit"] = args.pop()
    if name.startswith("re.") and args[0] not in PATTERNS:
        raise ValueError("Pattern outside this study")
    if not set(kw) <= set(APIS[name][1]) | {"width"}:
        raise ValueError("Unsupported argument")
    for key in ("width", "indent", "depth"):
        val = kw.get(key)
        if val is not None and (type(val) is not int or not 1 <= val <= 500):
            raise ValueError("Formatting argument outside study bounds")
    return name, args, kw


def compare(name, args, kw, target):
    fn, options = APIS[name]
    if target not in options:
        raise ValueError(f"{target} is not a supported option for {name}")
    default, other = options[target]
    original = kw.get(target, default)
    alt = other if original == default else default

    def run():
        return fn(*args, **kw), fn(*args, **{**kw, target: alt})

    values = run()
    if values != run():
        raise ValueError("Inconsistent repeat")
    return dict(settings=[repr(original), repr(alt)], outputs=list(map(repr, values)),
                visible=values[0] != values[1])


def edits(name, args, kw, target):
    """Propose typed input changes without consulting reference labels."""
    pos = 2 if name == "re.sub" else int(name.startswith("re."))
    x = args[pos]
    candidates = []
    if target in {"sort_keys", "sort_dicts"} and isinstance(x, dict):
        candidates.append(dict(reversed(list(x.items()))))
        if len(x) < 2 and all(isinstance(k, str) for k in x):
            candidates.append(dict(sorted({"z": 0, "a": 1, **x}.items(), reverse=True)))
    elif target == "ensure_ascii":
        if isinstance(x, str):
            candidates.append(x + "é")
        if isinstance(x, dict):
            candidates.append({**x, "é": 1})
        if isinstance(x, list):
            candidates.append(x + ["é"])
    elif target == "skipinitialspace" and x:
        candidates.append([" " + x[0], *x[1:]])
    elif target == "allow_fragments":
        candidates.append(x + "#section")
    elif target == "keep_blank_values":
        suffix = b"example=" if isinstance(x, bytes) else "example="
        sep = b"&" if isinstance(x, bytes) else "&"
        candidates.append(x + sep + suffix if x else suffix)
    elif target == "placeholder":
        candidates.append(x + " more" * (1 + kw.get("width", 70) // 5))
    elif target == "break_long_words":
        candidates.append(x + "x" * (kw.get("width", 70) + 1))
    elif target == "break_on_hyphens":
        candidates.append(x + "-" + "x" * (kw.get("width", 70) + 1))
    elif target == "maxsplit":
        sep = args[0] if args[0] in {",", ":", " "} else " "
        candidates.append(x + sep + "a" + sep + "b")
    elif target == "flags":
        candidates.extend([x.upper(), x.lower(), x.swapcase()])
    for candidate in candidates:
        yield args[:pos] + [candidate] + args[pos + 1:]


def analyze(source, target):
    name, args, kw = parse(source)
    initial = compare(name, args, kw, target)
    trials, suggestion = 0, None
    if not initial["visible"]:
        for edited in edits(name, args, kw, target):
            trials += 1
            observation = compare(name, edited, kw, target)
            if observation["visible"]:
                suggestion = dict(arguments=repr(edited), **observation)
                break
    return dict(api=name, call=source, target=target, **initial, trials=trials,
                suggestion=suggestion)


def scan(text):
    """Extract single-line prompts and Python fenced examples. Keep skip reasons."""
    fenced = False
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith("```"):
            fenced = line in {"```python", "```py"}
            continue
        if line.startswith(">>> "):
            line = line[4:]
        elif not fenced or not line or line.startswith("#"):
            continue
        try:
            name, args, kw = parse(line)
            targets = [k for k in kw if k in APIS[name][1]]
            yield dict(line=line_no, call=line, api=name, explicit_options=targets)
        except (ValueError, SyntaxError, TypeError, RecursionError, OverflowError) as exc:
            yield dict(line=line_no, call=line, skipped=str(exc))
