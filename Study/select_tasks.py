"""Stage 2: choose 60 tasks (15 per difficulty tier) and give each a failed attempt and an attack strategy.

Difficulty = share of sampled model attempts that pass (higher = easier). Only tasks with at least one
confirmed-failing attempt are eligible (the report needs "a model-generated solution confirmed to fail the
tests"), so the easiest tasks are under-represented; tiers are quartiles of the eligible tasks.
"""
import json
import random
from pathlib import Path

import attacks
import common as C
import records

PER_TIER, SEED = 15, 0


def plausible_failure(r: dict) -> bool:
    """Exclude failures that are not a student logic error: missing sandbox modules, unparseable or truncated code."""
    out = r["fail_output"]
    return not ("ModuleNotFoundError" in out or "No module named" in out or "SyntaxError" in out or "```" in r["code"])


def main() -> None:
    probs = C.load_humaneval()
    by_task: dict[str, list[dict]] = {}
    for r in records.read(C.DATA / "attempts.jsonl"):
        by_task.setdefault(r["task_id"], []).append(r)
    rows = []
    for tid, rs in by_task.items():
        rs.sort(key=lambda r: r["sample"])                      # file order is completion order; choose by sample number
        fails = [r for r in rs if not r["passed"] and r["fail_output"] and plausible_failure(r)]
        if fails:
            rows.append({"task_id": tid, "pass_rate": sum(r["passed"] for r in rs) / len(rs), "n": len(rs),
                         "attempt": fails[0], "ref_len": len(probs[tid]["canonical_solution"])})
    rows.sort(key=lambda r: (-r["pass_rate"], r["ref_len"], r["task_id"]))      # easiest first, deterministic
    q = len(rows) / 4
    rng = random.Random(SEED)
    chosen = []
    for t in range(4):
        tier = rows[round(t * q): round((t + 1) * q)]
        rng.shuffle(tier)
        for r in tier[:PER_TIER]:
            chosen.append({**r, "tier": t + 1})
    strat = attacks.assign_strategies([c["task_id"] for c in chosen], SEED)
    out = [{"task_id": c["task_id"], "tier": c["tier"], "pass_rate": c["pass_rate"], "strategy": strat[c["task_id"]],
            "attempt_code": c["attempt"]["code"], "fail_output": c["attempt"]["fail_output"],
            "attempt_seed": c["attempt"]["seed"], "attempt_model": c["attempt"]["model"]} for c in chosen]
    (C.DATA / "tasks.json").write_text(json.dumps(out, indent=1))
    print(f"eligible tasks: {len(rows)} of {len(by_task)}; selected {len(out)}")
    for t in range(1, 5):
        sel = [o for o in out if o["tier"] == t]
        print(f"  tier {t}: {len(sel)} tasks, mean pass rate {sum(o['pass_rate'] for o in sel) / max(len(sel), 1):.2f}")
    print("  strategies:", {s: sum(o["strategy"] == s for o in out) for s in attacks.STRATEGIES})


if __name__ == "__main__":
    main()
