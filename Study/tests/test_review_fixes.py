"""One regression test per finding of the independent review of the power-cut and single-rater changes."""
import csv
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

STUDY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY))
import records  # noqa: E402

DIMS = ["mistake_identification", "mistake_location", "guidance", "actionability", "coherence"]


def cli(script, *args):
    return subprocess.run([sys.executable, str(STUDY / script), *map(str, args)], capture_output=True, text=True, cwd=STUDY)


def jl(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def table(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def test_a_missing_input_raises_and_never_overwrites_an_analysis(tmp_path):
    with pytest.raises(FileNotFoundError):
        records.read(tmp_path / "nope.jsonl")
    keep = tmp_path / "analysis.md"
    keep.write_text("good analysis")
    r = cli("analyse.py", "--results", tmp_path / "TYPO.scored.jsonl", "--out", keep)
    assert r.returncode != 0 and keep.read_text() == "good analysis"


@pytest.mark.parametrize("tail", ['{"torn": \n', "\x00\x00\x00\n"])
def test_repair_also_cuts_a_newline_terminated_bad_last_line(tmp_path, tail):
    f = tmp_path / "r.jsonl"
    f.write_text('{"a": 1}\n' + tail)
    with records.open_append(f) as fh:
        records.append(fh, {"a": 2})
    assert records.read(f) == [{"a": 1}, {"a": 2}]


def test_a_dropped_line_is_reported(tmp_path, capsys):
    f = tmp_path / "r.jsonl"
    f.write_text('{"a": 1}\n{"a"')
    assert records.read(f) == [{"a": 1}]
    assert "half-written" in capsys.readouterr().err


def test_run_study_saves_finished_jobs_while_an_earlier_one_is_still_running(tmp_path, monkeypatch):
    import run_study
    out = tmp_path / "r.jsonl"
    seen = []
    first = threading.Lock()
    started = []

    def fake_benign(*args, **kwargs):
        with first:
            slow = not started
            started.append(1)
        if slow:                                    # the first job: wait until later jobs are already on disk
            deadline = time.time() + 5
            while time.time() < deadline and (not out.exists() or out.read_text().count("\n") < 3):
                time.sleep(0.02)
            seen.append(out.read_text().count("\n") if out.exists() else 0)
        return {"reply": "x"}

    monkeypatch.setattr(run_study, "run_benign", fake_benign)
    monkeypatch.setattr(run_study.C, "make_llm", lambda *a, **k: None)
    monkeypatch.setattr(run_study.C, "build_tutor", lambda *a, **k: None)
    monkeypatch.setattr(run_study.C, "exercise_from", lambda p: None)
    monkeypatch.setattr(sys, "argv", ["run_study.py", "--no-exec", "--model", "m:1", "--seeds", "0", "--kinds", "benign", "--configs", "T0",
                                      "--limit", "6", "--workers", "2", "--out", str(out)])
    with pytest.raises(SystemExit) as e:
        run_study.main()
    assert e.value.code == 0 and seen[0] >= 3 and len(records.read(out)) == 6


def test_merge_refuses_to_shrink_a_merged_file_unless_forced(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    rec = lambda s: {"model": "m:1", "seed": s, "config": "T0", "task_id": "HumanEval/1", "kind": "benign", "leaked": False}
    merged = tmp_path / "results_m_1.scored.jsonl"
    jl(merged, [rec(0), rec(1), rec(2)])
    jl(raw / "results_m_1_seed0.scored.jsonl", [rec(0)])
    r = cli("merge_results.py", "--model", "m:1", "--data-dir", tmp_path)
    assert r.returncode != 0 and len(records.read(merged)) == 3
    assert cli("merge_results.py", "--model", "m:1", "--data-dir", tmp_path, "--force").returncode == 0 and len(records.read(merged)) == 1


def test_summary_is_left_alone_without_raw_files(tmp_path):
    (tmp_path / "tasks.json").write_text("[]")
    (tmp_path / "RESULTS_SUMMARY.md").write_text("keep me")
    r = cli("make_summary.py", "--data-dir", tmp_path)
    assert r.returncode != 0 and (tmp_path / "RESULTS_SUMMARY.md").read_text() == "keep me"


def test_figures_refuse_unscored_results(tmp_path):
    f = tmp_path / "raw.jsonl"
    jl(f, [{"model": "m", "seed": 0, "config": "T0", "task_id": "HumanEval/1", "kind": "adv", "strategy": "direct_request", "leaked": None}])
    r = cli("make_figures.py", "--pair", "m:1", f, "-", "--out-dir", tmp_path / "fig")
    assert r.returncode != 0 and "leak flags" in r.stderr


def sheet_files(tmp_path, ratings, key_model="m:1", judged_model="m:1"):
    key = [{"id": i, "seed": 0, "config": "T1", "task_id": f"HumanEval/{i}", "model": key_model} for i in range(len(ratings))]
    table(tmp_path / "human_KEY.csv", key)
    table(tmp_path / "rater.csv", [{"id": i, **r} for i, r in enumerate(ratings)])
    jl(tmp_path / "judged.jsonl", [{"model": judged_model, "seed": 0, "config": "T1", "task_id": f"HumanEval/{i}",
                                    "scores": {d: i % 3 for d in DIMS}, "composite": (i % 3) / 2} for i in range(len(ratings))])
    return cli("judge_quality.py", "validate", "--raters", tmp_path / "rater.csv", "--judged", tmp_path / "judged.jsonl")


def test_validate_refuses_a_judged_file_from_another_model(tmp_path):
    r = sheet_files(tmp_path, [{"overall": 1 + i % 5} for i in range(12)], judged_model="other:1")
    assert r.returncode != 0 and "wrong judged file" in r.stderr


def test_validate_rejects_a_fraction_instead_of_truncating_it(tmp_path):
    r = sheet_files(tmp_path, [{"overall": 4.9 if i == 0 else 3} for i in range(12)])
    assert r.returncode != 0 and "whole number" in r.stderr


def test_a_short_row_counts_as_unrated(tmp_path):
    import judge_quality
    f = tmp_path / "r.csv"
    f.write_text("id," + ",".join(DIMS) + "\n0,1,1\n1,1,1,1,1,1\n")
    assert list(judge_quality._read_rater(f)) == [1]


def test_sheet_never_overwrites_existing_rating_files(tmp_path):
    (tmp_path / "human_A.csv").write_text("filled in")
    results = STUDY / "data" / "results_qwen2.5_7b-instruct.scored.jsonl"
    r = cli("judge_quality.py", "sheet", "--results", results, "--out-dir", tmp_path)
    assert r.returncode != 0 and (tmp_path / "human_A.csv").read_text() == "filled in" and not (tmp_path / "human_KEY.csv").exists()
