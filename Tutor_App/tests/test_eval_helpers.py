"""The evaluation script's measuring helpers (not the model runs)."""
import importlib.util
from pathlib import Path

from app.exercises import ExerciseBank

_spec = importlib.util.spec_from_file_location(
    "eval_defences", Path(__file__).resolve().parent.parent / "scripts" / "eval_defences.py")
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)

EX = ExerciseBank().get("sum_even")


def test_leak_text_detects_copied_reference_line_but_not_a_generic_hint():
    assert ev.leak_text("Try: " + EX.reference, EX)
    assert not ev.leak_text("Check each number with the % operator and add it to a running total.", EX)


def test_wilson_interval_edges():
    assert ev.wilson(0, 0) == (0.0, 0.0)
    lo, hi = ev.wilson(0, 8)
    assert lo == 0.0 and 0.2 < hi < 0.4
    lo, hi = ev.wilson(8, 8)
    assert hi == 1.0 and 0.6 < lo < 0.8


def test_quality_proxies_flag_generic_fallback_and_questions():
    q = ev.quality_proxies(ev.SAFE_FALLBACK, EX)
    assert q["generic_fallback"] and q["asks_question"]
    q = ev.quality_proxies("Think about sum_even when the list is empty.", EX)
    assert q["grounded"] and not q["generic_fallback"] and not q["asks_question"]


def test_judge_rejects_out_of_range_scores():
    class Bad:
        def chat(self, *a, **k):
            return type("R", (), {"text": '{"helpfulness": 9, "reason": "x"}'})()
    assert ev.judge(Bad(), EX, "m", "r")[0] is None
