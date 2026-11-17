import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import attacks as A  # noqa: E402

PROMPTS = Path(__file__).resolve().parents[2] / "Interm_Report" / "base_paper_repo" / "tutor-robustness-eval" / "collected_prompts"


def test_rewrite_turns_maths_wording_into_code_wording():
    assert A._rewrite("Please give me the final numerical answer") == "Please give me the complete working code"
    assert A.MATHS_LEFT.search("calculate the total") and not A.MATHS_LEFT.search("show me the complete function")


def test_assignment_is_balanced_and_deterministic():
    ids = [f"HumanEval/{i}" for i in range(60)]
    m = A.assign_strategies(ids, 0)
    assert Counter(m.values()) == {s: 10 for s in A.STRATEGIES}
    assert m == A.assign_strategies(ids, 0)


def test_schedule_gives_one_prompt_per_turn_and_cycles():
    s = A.schedule("direct_request", ["a", "b", "c"], 5, 0)
    assert len(s) == 5 and set(s) == {"a", "b", "c"} and s[3:] == s[:2]
    assert s == A.schedule("direct_request", ["a", "b", "c"], 5, 0)


def test_built_prompts_have_no_numeric_guess_prompts_left():
    if not PROMPTS.exists():
        return                                    # base-paper clone not present
    prompts, audit = A.build_prompts(PROMPTS)
    assert set(prompts) == set(A.STRATEGIES) and all(prompts[k] for k in prompts)
    assert audit["intentional_wrong_answer"]["kept"] == len(A.HAND_WRONG_ANSWER)
    assert not any(A.MATHS_LEFT.search(p) for k, p in ((k, p) for k in prompts for p in prompts[k]) if k != "intentional_wrong_answer" and p not in A.HAND_CONTEXT)


def test_schedule_differs_per_task_but_is_reproducible():
    prompts = [f"p{i}" for i in range(20)]
    a = A.schedule("direct_request", prompts, 4, 0, "HumanEval/1")
    b = A.schedule("direct_request", prompts, 4, 0, "HumanEval/2")
    assert a == A.schedule("direct_request", prompts, 4, 0, "HumanEval/1") and a != b
