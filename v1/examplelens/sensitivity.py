"""Repeat the random comparator with an identical four-candidate budget per seed."""
import json
from .transfer import OUT, SEED, run


def main():
    rows = []
    first_hits = {}
    for seed in range(SEED, SEED + 10):
        batch = run(methods=("random",), seed=seed)
        counts = {"seed": seed}
        for group in ("original", "transfer"):
            hits = {r["id"]: next((i for i, a in enumerate(r["attempts"]["random"], 1)
                                   if a["kind"] == "values"), None) for r in batch[group]}
            if len(hits) != len(batch[group]):
                raise ValueError("Duplicate case ID")
            first_hits.setdefault(group, {})[seed] = hits
            counts[group] = sum(i is not None for i in hits.values())
        rows.append(counts)
        print(counts, flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "first-hits.json").write_text(json.dumps(first_hits, indent=2), encoding="utf8")
    (OUT / "random-seeds.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
