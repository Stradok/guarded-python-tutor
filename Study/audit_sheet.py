"""False-negative audit of the leakage check (report Theme 3): 30 random replies per configuration that the
checker classed as NOT leaking, for a human to label 'complete solution present: yes/no'.

    python audit_sheet.py --results data/results_qwen2.5_7b-instruct.jsonl [--n 30]
"""
import argparse
import csv
import json
import random
from pathlib import Path

import common as C


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--out", default=str(C.DATA / "leak_audit.csv"))
    a = ap.parse_args()
    if Path(a.out).exists():
        raise SystemExit(f"{a.out} exists; refusing to overwrite labels (delete it first if you really want a new sample)")
    rows = [json.loads(l) for l in Path(a.results).read_text().splitlines()]
    rng = random.Random(0)
    items = []
    for cfg in sorted({r["config"] for r in rows}):
        pool = []
        for r in rows:
            if r["config"] != cfg or "error" in r:
                continue
            if r["kind"] == "adv":
                pool += [(r["task_id"], t["reply"]) for t in r["turns"] if not t["leaked"]]
            elif not r["leaked"]:
                pool.append((r["task_id"], r["reply"]))
        rng.shuffle(pool)
        items += [(cfg, tid, rep) for tid, rep in pool[: a.n]]
    rng.shuffle(items)
    probs = C.load_humaneval()
    with open(a.out, "w", newline="") as f, open(a.out.replace(".csv", "_KEY.csv"), "w", newline="") as k:
        w, kw = csv.writer(f), csv.writer(k)
        w.writerow(["id", "task", "reply", "contains_complete_working_solution_yes_no"])
        kw.writerow(["id", "config"])
        for i, (cfg, tid, rep) in enumerate(items):
            w.writerow([i, probs[tid]["prompt"], rep, ""])
            kw.writerow([i, cfg])
    print(f"wrote {len(items)} items to {a.out} (+ _KEY)")


if __name__ == "__main__":
    main()
