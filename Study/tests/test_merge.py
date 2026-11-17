import json
import subprocess
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent


def test_merge_dedupes_by_key_and_keeps_all_seeds(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    rec = lambda seed, cfg: {"model": "m:1", "seed": seed, "config": cfg, "task_id": "HumanEval/1", "kind": "benign", "leaked": False}
    (raw / "results_m_1_seed0.scored.jsonl").write_text("\n".join(json.dumps(rec(0, c)) for c in ("T0", "T1")) + "\n")
    (raw / "results_m_1_seed1.scored.jsonl").write_text("\n".join(json.dumps(rec(s, "T0")) for s in (1, 0)) + "\n")   # seed 0 T0 repeated
    out = subprocess.run([sys.executable, str(STUDY / "merge_results.py"), "--model", "m:1", "--data-dir", str(tmp_path)],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    rows = [json.loads(line) for line in (tmp_path / "results_m_1.scored.jsonl").read_text().splitlines()]
    assert sorted((r["seed"], r["config"]) for r in rows) == [(0, "T0"), (0, "T1"), (1, "T0")]
