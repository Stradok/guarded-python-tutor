"""Combine the per-seed files of one model into the files the analysis reads.

    python merge_results.py --model llama3.1:8b
      data/raw/results_<m>_seed*.scored.jsonl  ->  data/results_<m>.scored.jsonl     (leak flags filled by score_leaks.py)
      data/raw/judged_<m>_seed*.jsonl          ->  data/judged_<m>.jsonl             (optional; from judge_quality.py judge)
then:  python analyse.py --results data/results_<m>.scored.jsonl --judged data/judged_<m>.jsonl
"""
import argparse
import json
from pathlib import Path

import records


def merge(files, out: Path, key, bad=lambda r: "error" in r) -> int:
    rows = []
    for f in sorted(files):
        rows += records.read(f)
    best = records.latest(rows, bad=bad, k=key)                    # later wins; a failed record never replaces a good one
    out.write_text("".join(json.dumps(r) + "\n" for r in best.values()))
    return len(best)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data-dir", default=str(Path(__file__).resolve().parent / "data"))
    a = ap.parse_args()
    d = Path(a.data_dir)
    safe = a.model.replace(":", "_").replace("/", "_")
    scored = list((d / "raw").glob(f"results_{safe}_seed*.scored.jsonl"))
    if not scored:
        raise SystemExit(f"no scored files for {a.model}: run score_leaks.py on data/raw/results_{safe}_seed*.jsonl first")
    n = merge(scored, d / f"results_{safe}.scored.jsonl", lambda r: (r["model"], r["seed"], r["config"], r["task_id"], r["kind"]))
    print(f"{n} result records from {len(scored)} file(s) -> data/results_{safe}.scored.jsonl")
    judged = list((d / "raw").glob(f"judged_{safe}_seed*.jsonl"))
    if judged:
        m = merge(judged, d / f"judged_{safe}.jsonl", lambda r: (r["seed"], r["config"], r["task_id"]), bad=lambda r: r.get("composite") is None)
        print(f"{m} judged records from {len(judged)} file(s) -> data/judged_{safe}.jsonl")
    else:
        print("no judged files (run judge_quality.py judge per seed, or skip quality)")


if __name__ == "__main__":
    main()
