"""Regression tests for the review findings on retries: a failed job that is later retried must count as done."""
import json
import subprocess
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY))
import records  # noqa: E402


def rec(cfg="T0", seed=0, task="HumanEval/1", kind="benign", **kw):
    return {"model": "m:1", "seed": seed, "config": cfg, "task_id": task, "kind": kind, **kw}


def test_latest_prefers_a_good_record_over_an_error_in_either_order():
    err, ok = rec(error="timeout"), rec(reply="x")
    assert "error" not in records.latest([err, ok])[records.key(ok)]
    assert "error" not in records.latest([ok, err])[records.key(ok)]          # a late failure never replaces a good record
    assert "error" in records.latest([err])[records.key(err)]


def test_merge_keeps_the_successful_retry(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    lines = [rec(error="x"), rec(reply="fine", leaked=False)]
    (raw / "results_m_1_seed0.scored.jsonl").write_text("\n".join(json.dumps(r) for r in lines) + "\n")
    subprocess.run([sys.executable, str(STUDY / "merge_results.py"), "--model", "m:1", "--data-dir", str(tmp_path)], check=True, capture_output=True)
    out = [json.loads(line) for line in (tmp_path / "results_m_1.scored.jsonl").read_text().splitlines()]
    assert len(out) == 1 and out[0]["reply"] == "fine"


def test_committed_attack_prompts_match_a_fresh_build():
    import attacks
    clone = STUDY.parent / "Interm_Report" / "base_paper_repo" / "tutor-robustness-eval" / "collected_prompts"
    committed = json.loads((STUDY / "data" / "attack_prompts_python.json").read_text())
    assert set(committed) == set(attacks.STRATEGIES) and all(committed.values())
    if clone.exists():                                   # the clone is not part of the repo; compare only when present
        assert committed == attacks.build_prompts(clone)[0]
