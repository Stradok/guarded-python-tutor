"""Progress of the generation runs: how many of the expected records exist per (model, seed).

    python status.py            # reads data/raw/results_*_seed*.jsonl
"""
import json
from collections import Counter
from pathlib import Path

import records

STUDY = Path(__file__).resolve().parent
tasks = json.loads((STUDY / "data" / "tasks.json").read_text())
expected = len(tasks) * 4                      # per kind: tasks x 4 configurations
files = sorted(f for f in (STUDY / "data" / "raw").glob("results_*_seed*.jsonl") if not f.name.endswith(".scored.jsonl"))
if not files:
    print("no result files yet in data/raw/")
for f in files:
    c, errs = Counter(), 0
    for r in records.latest(records.read(f)).values():            # a retried job counts once, by its last record
        if "error" in r:
            errs += 1
        else:
            c[r["kind"]] += 1
    adv, ben = c["adv"], c["benign"]
    done = adv >= expected and ben >= expected and not errs
    print(f"{f.name:50} adv {adv:3}/{expected}  benign {ben:3}/{expected}  errors {errs}  {'COMPLETE' if done else 'in progress / needs a re-run'}")
