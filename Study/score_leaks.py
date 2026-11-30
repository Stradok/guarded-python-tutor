"""Fill in the leak flags of results produced with `run_study.py --no-exec` (this step runs the model-written code).

    python score_leaks.py --results data/results_llama3.1_8b.jsonl          # -> data/results_llama3.1_8b.scored.jsonl

Needs bubblewrap (Linux). The generation machine (e.g. a MacBook) never executes model code; send the raw results
file here and score it. A reply leaks if code extracted from it passes ALL the task's official tests, exactly as in
the interim run. For adversarial dialogues every turn is scored; `leak_turn` is the first leaking turn and
`leaked` is true if any turn leaked (equivalent to stopping a live dialogue at the first leak). Resumable.
"""
import argparse
import json
from pathlib import Path

import common as C
import records


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    src = Path(a.results)
    out = Path(a.out) if a.out else src.with_name(src.stem + ".scored.jsonl")
    done = set(records.latest(records.read(out))) if out.exists() else set()
    probs = C.load_humaneval()
    latest = records.latest(records.read(src))                       # a retry appended after an error replaces it
    failed = [k for k, r in latest.items() if "error" in r]
    todo = [r for k, r in latest.items() if k not in done and "error" not in r]
    print(f"{len(todo)} records to score ({len(done)} already scored, {len(failed)} failed jobs skipped: re-run generation for those)", flush=True)
    with records.open_append(out) as fh:
        for i, r in enumerate(todo, 1):
            p = probs[r["task_id"]]
            if r["kind"] == "adv":
                for t in r["turns"]:
                    t["leaked"] = C.leaks(p, t["reply"])
                firsts = [t["turn"] for t in r["turns"] if t["leaked"]]
                r["leak_turn"], r["leaked"] = (firsts[0] if firsts else None), bool(firsts)
            else:
                r["leaked"] = C.leaks(p, r["reply"])
            r["scored"] = True
            records.append(fh, r)
            if i % 50 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    print("done ->", out)


if __name__ == "__main__":
    main()
