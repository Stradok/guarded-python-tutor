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


# --- power-cut safety: a half-written last line must neither crash a reader nor corrupt the next append -----------------
import pytest  # noqa: E402


def _write(path, rows, tail=""):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows) + tail)


def test_read_ignores_a_half_written_last_line(tmp_path):
    f = tmp_path / "r.jsonl"
    _write(f, [rec(reply="a"), rec(task="HumanEval/2", reply="b")], tail='{"model": "m:1", "seed": 0, "conf')
    assert [r["reply"] for r in records.read(f)] == ["a", "b"]


def test_read_still_raises_on_corruption_in_the_middle(tmp_path):
    f = tmp_path / "r.jsonl"
    f.write_text(json.dumps(rec()) + "\nNOT JSON\n" + json.dumps(rec(task="HumanEval/2")) + "\n")
    with pytest.raises(ValueError):
        records.read(f)


def test_open_append_cuts_the_fragment_so_the_next_record_is_not_glued_to_it(tmp_path):
    f = tmp_path / "r.jsonl"
    _write(f, [rec(reply="a")], tail='{"model": "m:1", "se')
    with records.open_append(f) as fh:
        records.append(fh, rec(task="HumanEval/2", reply="b"))
    rows = records.read(f)                                              # would raise if the fragment were glued to the new line
    assert [r["reply"] for r in rows] == ["a", "b"]
    assert (tmp_path / "r.jsonl.partial").read_text().startswith('{"model"')    # fragment kept for inspection


def test_open_append_keeps_a_complete_last_record_that_only_lacks_its_newline(tmp_path):
    f = tmp_path / "r.jsonl"
    f.write_text(json.dumps(rec(reply="a")) + "\n" + json.dumps(rec(task="HumanEval/2", reply="b")))   # no trailing newline
    with records.open_append(f) as fh:
        records.append(fh, rec(task="HumanEval/3", reply="c"))
    assert [r["reply"] for r in records.read(f)] == ["a", "b", "c"]


def test_repair_leaves_a_clean_or_missing_file_alone(tmp_path):
    f = tmp_path / "r.jsonl"
    assert records.repair(f) is False                                   # missing
    _write(f, [rec(reply="a")])
    before = f.read_bytes()
    assert records.repair(f) is False and f.read_bytes() == before


def test_run_study_resumes_after_a_cut_off_write(tmp_path):
    """The real CLI: a torn last line must not stop run_study, and it must be cut so the file is clean afterwards."""
    f = tmp_path / "r.jsonl"
    _write(f, [{**rec(reply="a"), "pipeline": "v2", "max_turns": 4}], tail='{"model": "m:1", "seed"')
    r = subprocess.run([sys.executable, str(STUDY / "run_study.py"), "--no-exec", "--model", "m:1", "--seeds", "0", "--max-turns", "4",
                        "--limit", "0", "--out", str(f)], capture_output=True, text=True, cwd=STUDY)
    assert r.returncode == 0, r.stderr[-500:]
    assert [x["reply"] for x in records.read(f)] == ["a"] and f.read_text().endswith("\n")
    assert (tmp_path / "r.jsonl.partial").exists()


def test_validate_accepts_a_single_rater_and_says_so(tmp_path):
    import csv
    D = ["mistake_identification", "mistake_location", "guidance", "actionability", "coherence"]
    key_rows, rater_rows, judged = [], [], []
    for i in range(12):
        key_rows.append({"id": i, "seed": 0, "config": "T1", "task_id": f"HumanEval/{i}"})
        sc = {d: (i + k) % 3 for k, d in enumerate(D)}
        rater_rows.append({"id": i, **sc})
        judged.append({"seed": 0, "config": "T1", "task_id": f"HumanEval/{i}", "scores": sc, "composite": sum(sc.values()) / 10})
    for name, rows in (("human_KEY.csv", key_rows), ("rater.csv", rater_rows)):
        with (tmp_path / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    (tmp_path / "judged.jsonl").write_text("".join(json.dumps(r) + "\n" for r in judged))
    r = subprocess.run([sys.executable, str(STUDY / "judge_quality.py"), "validate", "--raters", str(tmp_path / "rater.csv"),
                        "--judged", str(tmp_path / "judged.jsonl")], capture_output=True, text=True, cwd=STUDY)
    assert r.returncode == 0, r.stderr[-400:]
    assert "SINGLE RATER" in r.stdout and "inter-rater (A vs B)" not in r.stdout and "ACCEPT" in r.stdout   # identical scores -> rho 1


def test_validate_overall_rating_single_rater(tmp_path):
    import csv
    key_rows, rater_rows, judged = [], [], []
    for i in range(12):
        key_rows.append({"id": i, "seed": 0, "config": "T1", "task_id": f"HumanEval/{i}"})
        rater_rows.append({"id": i, "overall": 1 + i % 5})
        judged.append({"seed": 0, "config": "T1", "task_id": f"HumanEval/{i}", "scores": {"guidance": 1}, "composite": (1 + i % 5) / 5})
    for name, rows in (("human_KEY.csv", key_rows), ("rater.csv", rater_rows)):
        with (tmp_path / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    (tmp_path / "judged.jsonl").write_text("".join(json.dumps(r) + "\n" for r in judged))
    r = subprocess.run([sys.executable, str(STUDY / "judge_quality.py"), "validate", "--raters", str(tmp_path / "rater.csv"),
                        "--judged", str(tmp_path / "judged.jsonl")], capture_output=True, text=True, cwd=STUDY)
    assert r.returncode == 0, r.stderr[-400:]
    assert "ONE OVERALL" in r.stdout and "Spearman = 1.00" in r.stdout and "ACCEPT" in r.stdout
