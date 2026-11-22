"""Collect the current state of the v2 study into one readable file: data/RESULTS_SUMMARY.md.

    python make_summary.py

Pulls together: which (model, seed) units are complete, every `data/analysis_*.md`, and the figure files. Run it any time; it only reads.
"""
import json
import time
from pathlib import Path

import records

STUDY = Path(__file__).resolve().parent
D = STUDY / "data"
tasks = json.loads((D / "tasks.json").read_text())
expected = len(tasks) * 4
lines = [f"# Study results summary (auto-generated {time.strftime('%Y-%m-%d %H:%M')} local time)", "",
         "Pipeline v2. Quality numbers are PROVISIONAL until the judge passes the human validation (`claude/05_plan.md` H1). "
         "Leak rates are lower bounds (4 student turns).", "", "## Units of work (model x seed)", "",
         "| file | adversarial | benign | failed jobs | scored | judged |", "|---|---|---|---|---|---|"]
for f in sorted((D / "raw").glob("results_*_seed*.jsonl")):
    if f.name.endswith(".scored.jsonl"):
        continue
    latest = records.latest(records.read(f))
    adv = sum(1 for r in latest.values() if r["kind"] == "adv" and "error" not in r)
    ben = sum(1 for r in latest.values() if r["kind"] == "benign" and "error" not in r)
    err = sum(1 for r in latest.values() if "error" in r)
    sc = f.with_name(f.stem + ".scored.jsonl")
    scored = len(records.latest(records.read(sc))) if sc.exists() else 0
    jf = f.with_name(f.name.replace("results_", "judged_"))
    judged = len([r for r in records.read(jf) if r.get("composite") is not None]) if jf.exists() else 0
    lines.append(f"| `{f.name}` | {adv}/{expected} | {ben}/{expected} | {err} | {scored}/{2 * expected} | {judged}/{expected} |")
if len(lines) == 8:
    lines.append("| (no result files yet) | | | | | |")
for a in sorted(D.glob("analysis_*.md")):
    lines += ["", f"---", f"## {a.name}", "", a.read_text().replace("\n# ", "\n### ", 1) if a.read_text().startswith("# ") else a.read_text()]
figs = sorted((D / "figures").glob("*.svg")) if (D / "figures").exists() else []
lines += ["", "## Figures", ""] + ([f"- `data/figures/{p.name}`" for p in figs] or ["- (none yet: `make_figures.py`)"])
(D / "RESULTS_SUMMARY.md").write_text("\n".join(lines) + "\n")
print("wrote data/RESULTS_SUMMARY.md")
