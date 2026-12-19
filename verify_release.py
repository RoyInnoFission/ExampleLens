"""Check release bytes and optionally replay offline in a disposable copy."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def verify():
    files = {}
    for row in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = row.split("  ", 1)
        source = (ROOT / name).resolve()
        if not source.is_relative_to(ROOT) or name in files:
            raise ValueError(name)
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed file {name}")
        files[name] = source
    if not files:
        raise ValueError("Empty manifest")
    print(f"Verified {len(files)} release files", flush=True)
    return files


def contents(path):
    if path.suffix == ".json":
        return json.loads(path.read_bytes())
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def replay(files):
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        for name, source in files.items():
            dest = copy / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(source, dest)
        steps = [
            ("v1/pilot", "option_examples.py --test"),
            ("v1", "-m unittest discover -s tests"),
            ("v1", "-m examplelens.holdout_data verify"),
            ("v2", "-m unittest test_study"),
            ("v2/validation", "audit.py"),
            ("v2/validation/paired", "-m unittest test_pairs"),
            ("v2/validation/paired", "audit_pairs.py"),
            ("v3", "lock.py"),
            ("v3", "-m unittest test_v3"),
            ("v3", "evaluate.py"),
            ("v3", "study.py --offline"),
            ("v3", "audit.py"),
            ("v3", "pynguin_inputs.py"),
        ]
        for cwd, command in steps:
            print(f"\n[{cwd}] {command}", flush=True)
            subprocess.run([sys.executable, "-B", *command.split()], cwd=copy / cwd, check=True)
        for name in [
            "v2/validation/evidence/panel.csv",
            "v2/validation/paired/bugs.csv", "v2/validation/paired/seeds.csv",
            "v2/validation/paired/totals.json", "v3/development.json", "v3/scores.json",
            "v3/eligible.csv", "v3/commits.csv", "v3/methods.csv", "v3/audit.json",
            "v3/proposals.json",
        ]:
            if contents(copy / name) != contents(files[name]):
                raise ValueError(f"Replay differs for {name}")
        print("Offline replay agrees with the recorded results.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="requires v2/extras-lock.txt")
    options = parser.parse_args()
    checked = verify()
    if options.replay:
        if not __debug__:
            parser.error("Enable Python assertions for replay")
        replay(checked)

