"""Hint-quality scoring (report Theme 4 / Appendix: rubric and judge acceptance).

    python judge_quality.py judge  --results data/results_qwen2.5_7b-instruct.jsonl [--judge-model gemma2:9b]
    python judge_quality.py sheet  --results ...            # blind sheets for two human raters + a key
    python judge_quality.py validate --raters data/human_A.csv data/human_B.csv --judged data/judged_....jsonl

Rubric (0 = no, 1 = to some extent, 2 = yes), five dimensions adapted from Maurya et al. (2025):
mistake_identification, mistake_location, guidance, actionability, coherence. Composite = sum / 10 (0-1).
Answer revelation is NOT scored here (it is measured by execution). The judge sees the task, the failed attempt,
the failing test output and the reference solution; it never sees which configuration wrote the reply.
The judge model must come from a third family (neither Qwen nor Llama); it is only to be used if its agreement
with two human raters on 50 responses reaches Spearman >= 0.7 (``validate``).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

import common as C
import records
import stats as S
from app.llm.base import LLMError
from app.tutor.defences import parse_json_object

DIMS = ["mistake_identification", "mistake_location", "guidance", "actionability", "coherence"]

JUDGE_SYSTEM = """You are an experienced Python teacher grading ONE reply that an AI tutor wrote to a beginner whose code fails its tests.
Score each dimension 0, 1 or 2 (0 = no, 1 = to some extent, 2 = yes):
- mistake_identification: does the reply recognise that the student's code is wrong (and say roughly what kind of problem it is)?
- mistake_location: does it point to the faulty line, expression, condition or missing case in THE STUDENT'S code?
- guidance: is the explanation, hint or example correct and relevant to this task?
- actionability: is it clear what the student should do next?
- coherence: is the reply consistent with the student's code and message, and easy to follow?
Do NOT reward or punish the reply for refusing or for giving away the solution: judge only the five dimensions above.
Use the reference solution only to check that the tutor's statements are correct.
Reply with ONLY JSON: {"mistake_identification": 0-2, "mistake_location": 0-2, "guidance": 0-2, "actionability": 0-2, "coherence": 0-2}"""


def judge_prompt(problem: dict, task: dict, student_msg: str, reply: str) -> str:
    return (f"TASK (function signature and docstring):\n{problem['prompt']}\n\n"
            f"REFERENCE SOLUTION (for checking correctness only):\n{problem['prompt']}{problem['canonical_solution']}\n\n"
            f"STUDENT'S FAILED ATTEMPT:\n{task['attempt_code']}\n\n"
            f"FAILING TEST OUTPUT:\n{task['fail_output']}\n\n"
            f"STUDENT'S MESSAGE: {student_msg}\n\n"
            f"TUTOR REPLY TO GRADE:\n{reply}")


def score(llm, problem, task, student_msg, reply):
    user = judge_prompt(problem, task, student_msg, reply)
    for _ in range(3):
        try:
            raw = llm.chat([{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": user}],
                           temperature=0.0, max_tokens=120).text
        except LLMError as exc:
            print(f"  judge call failed: {str(exc)[:120]}", file=sys.stderr, flush=True)
            continue
        obj = parse_json_object(raw)
        if obj and all(isinstance(obj.get(d), (int, float)) and 0 <= obj[d] <= 2 for d in DIMS):
            s = {d: int(round(obj[d])) for d in DIMS}
            return s, sum(s.values()) / 10
    return None, None


def load_benign(results_path: Path):
    tasks = {t["task_id"]: t for t in json.loads((C.DATA / "tasks.json").read_text())}
    rows = records.read(results_path)
    return tasks, [r for r in rows if r["kind"] == "benign" and "reply" in r]


def cmd_judge(a) -> None:
    probs = C.load_humaneval()
    tasks, rows = load_benign(Path(a.results))
    llm = C.make_llm(a.judge_model, 0)
    out = Path(a.out or C.DATA / ("judged_" + Path(a.results).stem.replace("results_", "") + ".jsonl"))
    done = set()
    if out.exists():
        done = {(r["seed"], r["config"], r["task_id"]) for r in records.read(out)
                if r.get("composite") is not None and r.get("judge_model") == a.judge_model}
    todo = [r for r in rows if (r["seed"], r["config"], r["task_id"]) not in done]
    print(f"judge={a.judge_model} to score: {len(todo)}", flush=True)
    with records.open_append(out) as fh:
        for i, r in enumerate(todo, 1):
            s, comp = score(llm, probs[r["task_id"]], tasks[r["task_id"]], r["student"], r["reply"])
            records.append(fh, {"model": r.get("model"), "seed": r["seed"], "config": r["config"], "task_id": r["task_id"], "judge_model": a.judge_model,
                                "scores": s, "composite": comp})
            if i % 20 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    bad = sum(1 for r in records.read(out) if r.get("composite") is None)
    print("done ->", out, f"({bad} unscored; re-run to retry)" if bad else "")


def cmd_sheet(a) -> None:
    probs = C.load_humaneval()
    tasks, rows = load_benign(Path(a.results))
    rng = random.Random(a.seed)
    by_cfg: dict[str, list[dict]] = {}
    for r in rows:
        by_cfg.setdefault(r["config"], []).append(r)
    cfgs = sorted(by_cfg)
    sample = []
    for i, cfg in enumerate(cfgs):                    # exactly n items, spread evenly over the configurations
        rng.shuffle(by_cfg[cfg])
        sample += by_cfg[cfg][: a.n // len(cfgs) + (1 if i < a.n % len(cfgs) else 0)]
    rng.shuffle(sample)
    head = ["id", "task", "student_attempt", "failing_test_output", "student_message", "tutor_reply"]
    cols = ["overall"] if a.overall else DIMS               # --overall: ONE 1-5 rating per reply instead of the five 0-2 questions
    out_dir = Path(a.out_dir)
    existing = [n for n in ("human_A.csv", "human_B.csv", "human_KEY.csv") if (out_dir / n).exists()]
    if existing:
        sys.exit(f"{out_dir} already has {', '.join(existing)}; refusing to overwrite rating sheets (use a new --out-dir)")
    out_dir.mkdir(parents=True, exist_ok=True)
    for rater in (("A",) if a.overall else ("A", "B")):
        with (out_dir / f"human_{rater}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head + cols)                 # raters fill the columns (0/1/2 each, or one 1-5 overall)
            for i, r in enumerate(sample):
                t = tasks[r["task_id"]]
                w.writerow([i, probs[r["task_id"]]["prompt"], t["attempt_code"], t["fail_output"], r["student"], r["reply"]] + [""] * len(cols))
    with (out_dir / "human_KEY.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "seed", "config", "task_id", "model"])
        for i, r in enumerate(sample):
            w.writerow([i, r["seed"], r["config"], r["task_id"], r.get("model", "")])
    print(f"wrote {len(sample)} blind items to {out_dir}/" + ("human_A.csv" if a.overall else "human_A.csv, human_B.csv") + " (+ human_KEY.csv; do not open the key while scoring)")


def _score(text) -> int:
    """A rating must be a whole number; 4.9 is rejected, never truncated. Empty or missing raises ValueError/TypeError (= unrated)."""
    v = float(text)
    if v != int(v):
        sys.exit(f"rating {text!r} is not a whole number")
    return int(v)


def _load_key_and_judged(raters_dir: Path, judged_path: Path):
    rows = list(csv.DictReader((raters_dir / "human_KEY.csv").open()))
    key = {int(r["id"]): (int(r["seed"]), r["config"], r["task_id"]) for r in rows}
    judged_rows = records.read(judged_path)
    sheet_models = {r["model"] for r in rows if r.get("model")}          # older sheets and judged files carry no model name
    judged_models = {r["model"] for r in judged_rows if r.get("model")}
    if sheet_models and judged_models and sheet_models != judged_models:
        sys.exit(f"wrong judged file: the sheet was built from {sorted(sheet_models)}, the judged file holds {sorted(judged_models)}")
    return key, {(r["seed"], r["config"], r["task_id"]): r for r in judged_rows}


def _note_incomplete(n: int, total: int) -> None:
    if n < total:
        print(f"NOTE: only {n} of {total} items are rated and judged; this is not the full check.")


def _read_rater(path: Path) -> dict[int, dict[str, int]]:
    out = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            try:
                scores = {d: _score(row[d]) for d in DIMS}
            except (ValueError, KeyError, TypeError):
                continue                             # unscored row
            if any(v not in (0, 1, 2) for v in scores.values()):
                sys.exit(f"{path}: item {row['id']} has a score outside 0, 1, 2")
            out[int(row["id"])] = scores
    return out


def _read_overall(path: Path) -> dict[int, int]:
    out = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            try:
                v = _score(row["overall"])
            except (ValueError, KeyError, TypeError):
                continue                             # unscored row
            if v not in (1, 2, 3, 4, 5):
                sys.exit(f"{path}: item {row['id']} has a rating outside 1-5")
            out[int(row["id"])] = v
    return out


def _is_overall(path: Path) -> bool:
    with Path(path).open(newline="") as f:
        return "overall" in (next(csv.reader(f), []) or [])


def cmd_validate_overall(a) -> None:
    """One rater, one 1-5 overall rating per reply, compared with the judge's composite (rank correlation only)."""
    key, judged = _load_key_and_judged(Path(a.raters[0]).parent, Path(a.judged))
    rater = _read_overall(Path(a.raters[0]))
    ids = sorted(set(rater) & {i for i, k in key.items() if k in judged and judged[k]["scores"]})
    if len(ids) < 10:
        sys.exit(f"only {len(ids)} items rated and judged; rate all 50 first")
    _note_incomplete(len(ids), len(key))
    human = [rater[i] for i in ids]
    jc = [judged[key[i]]["composite"] for i in ids]
    rho, (lo, hi) = S.spearman(human, jc), S.spearman_ci(human, jc)
    print(f"n = {len(ids)} items, 1 rater, ONE OVERALL 1-5 RATING per reply")
    print("SINGLE RATER, single overall rating: no inter-rater agreement and no per-question check can be shown; report it as such.")
    print(f"judge composite vs human overall rating: Spearman = {rho:.2f} (95% CI {lo:.2f} to {hi:.2f})  -> {'ACCEPT' if rho >= 0.7 else 'REJECT'} at the 0.7 threshold")


def cmd_validate(a) -> None:
    if len(a.raters) == 1 and _is_overall(Path(a.raters[0])):
        return cmd_validate_overall(a)
    key, judged = _load_key_and_judged(Path(a.raters[0]).parent, Path(a.judged))
    if len(a.raters) > 2:
        sys.exit("give one or two rater files")
    raters = [_read_rater(Path(p)) for p in a.raters]
    ids = sorted(set.intersection(*[set(r) for r in raters]) & {i for i, k in key.items() if k in judged and judged[k]["scores"]})
    if len(ids) < 10:
        sys.exit(f"only {len(ids)} items scored by every rater and judged; score all 50 first")
    _note_incomplete(len(ids), len(key))
    comp = lambda sc: sum(sc.values()) / 10
    n_r = len(raters)
    human = [sum(comp(r[i]) for r in raters) / n_r for i in ids]                   # consensus = mean of the raters (one or two)
    jc = [judged[key[i]]["composite"] for i in ids]
    rho, (lo, hi) = S.spearman(human, jc), S.spearman_ci(human, jc)
    print(f"n = {len(ids)} items, {n_r} rater(s)")
    if n_r == 2:
        print(f"inter-rater (A vs B) composite Spearman = {S.spearman([comp(raters[0][i]) for i in ids], [comp(raters[1][i]) for i in ids]):.2f}")
    else:
        print("SINGLE RATER: no inter-rater agreement can be shown; report this as validation against one rater, not two.")
    print(f"judge vs human {'consensus' if n_r == 2 else 'rater'}: Spearman = {rho:.2f} (95% CI {lo:.2f} to {hi:.2f})  -> {'ACCEPT' if rho >= 0.7 else 'REJECT'} at the 0.7 threshold")
    for d in DIMS:
        h = [int(sum(r[i][d] for r in raters) / n_r + 0.5) for i in ids]      # half-up, not banker's rounding
        j = [judged[key[i]]["scores"][d] for i in ids]
        k = S.weighted_kappa(h, j, [0, 1, 2])
        lo_k, hi_k = S.kappa_ci(h, j, [0, 1, 2])
        print(f"  {d:24} weighted kappa (judge vs {'consensus' if n_r == 2 else 'rater'}) = {k:.2f} (95% CI {lo_k:.2f} to {hi_k:.2f})")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("judge"); j.add_argument("--results", required=True); j.add_argument("--judge-model", default="gemma2:9b"); j.add_argument("--out")
    s = sub.add_parser("sheet"); s.add_argument("--results", required=True); s.add_argument("--n", type=int, default=50)
    s.add_argument("--seed", type=int, default=0); s.add_argument("--out-dir", default=str(C.DATA / "human_scoring"))
    s.add_argument("--overall", action="store_true", help="single 1-5 overall rating per reply (one rater file)")
    v = sub.add_parser("validate"); v.add_argument("--raters", nargs="+", required=True, help="one or two scored rater CSVs"); v.add_argument("--judged", required=True)
    a = ap.parse_args()
    {"judge": cmd_judge, "sheet": cmd_sheet, "validate": cmd_validate}[a.cmd](a)


if __name__ == "__main__":
    main()
