"""Select new inputs only after locking code. Replay selections from the saved seed."""
import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import secrets
import sys
from zipfile import ZipFile

import numpy as np

from .model_report import vector_key
from .transfer import OUT

ROOT = OUT.parent
DIR = OUT / "holdout"
LOCK = DIR / "protocol.json"
SOURCE = DIR / "banknote.zip"
URL = "https://archive.ics.uci.edu/static/public/267/banknote+authentication.zip"
FILES = ["examplelens/" + name + ".py" for name in
         ("adaptive", "holdout_data", "holdout", "model_trial", "transfer",
          "baseline_audit", "numpy_study", "model_report")] + [
              "reports/numpy-axis.json", "reports/axis-transfer.json", "holdout-plan.md"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def create(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


def check():
    if read(LOCK)["files"] != {f: sha(ROOT / f) for f in FILES}:
        raise ValueError("Protocol files have changed")


def previous():
    old = read(OUT / "axis-transfer.json")
    excluded = set()
    for item in old["transfer"] + old["original"] + read(OUT / "numpy-axis.json")["cases"]:
        if not item.get("input"):
            continue
        try:
            x = np.asarray(ast.literal_eval(item["input"]), dtype=float)
        except (TypeError, ValueError, SyntaxError):
            continue
        if x.ndim and np.isfinite(x).all():
            for row in x.reshape(-1, x.shape[-1]) if x.size else ():
                v = tuple(map(float, row))
                excluded.add(v)
                if len(v) == 1:
                    excluded.add(v + (0.,))
    return excluded


def select(seed, bank=None):
    seen = previous()
    rows = []

    def add(source, group, v):
        if v in seen:
            return False
        seen.add(v)
        rows.append(dict(dataset=source, group=group, input=list(v), key=vector_key(v)))
        return True

    rng = random.Random(seed)
    def number():
        return rng.choice((-1, 1)) * rng.randint(1, 10000) / 100

    for n in (2, 3, 4, 5):
        for family in ("dense", "sparse", "constant", "repeated"):
            accepted = 0
            while accepted < 3:
                if family == "dense":
                    v = [number() for _ in range(n)]
                elif family == "sparse":
                    v = [0.] * n
                    v[rng.randrange(n)] = number()
                elif family == "constant":
                    v = [number()] * n
                else:
                    v = [number(), number()] * n
                    v = v[:n]
                    rng.shuffle(v)
                accepted += add("fresh", family, tuple(v))
    if bank:
        with ZipFile(bank) as z:
            filename, = [f for f in z.namelist() if f.endswith("data_banknote_authentication.txt")]
            records = list(csv.reader(io.StringIO(z.read(filename).decode("utf8"))))
        order = list(range(len(records)))
        random.Random(seed ^ 267).shuffle(order)
        for i in order:
            rec = records[i]
            if len(rec) != 5:
                raise ValueError("Unexpected banknote data layout")
            v = tuple(map(float, rec[:4]))
            if not np.isfinite(v).all():
                raise ValueError("Nonfinite row")
            add("banknote", i+1, v)
            if len(rows) == 72:
                break
        if len(rows) != 72:
            raise ValueError("Insufficient external rows")
    if len(set(r["key"] for r in rows)) != len(rows):
        raise ValueError("Duplicate input key")
    return rows


def dataset():
    check()
    data = read(DIR / "inputs.json")
    if data["archive_sha256"] != sha(SOURCE) or data["protocol_sha256"] != sha(LOCK):
        raise ValueError("Provenance mismatch")
    seed = read(DIR / "seed.json")["seed"]
    if data["rows"] != select(seed, SOURCE):
        raise ValueError("Input replay mismatch")
    return data["rows"]


def main(action):
    DIR.mkdir(parents=True, exist_ok=True)
    if action == "lock":
        create(LOCK, dict(files={f: sha(ROOT/f) for f in FILES}, source=URL))
    check()
    if action == "draw":
        create(DIR/"seed.json", {"seed": secrets.randbits(128)})
    elif action == "assemble":
        seed = read(DIR / "seed.json")["seed"]
        create(DIR/"inputs.json", dict(protocol_sha256=sha(LOCK), archive_sha256=sha(SOURCE),
                                       rows=select(seed, SOURCE)))
        print(len(dataset()), "unique held-out inputs")
    elif action not in ("lock", "verify"):
        raise ValueError(action)
    print("Protocol", sha(LOCK))


if __name__ == "__main__":
    main(sys.argv[1])
