"""Stage 1: sample student-like attempts from the model on every HumanEval task.

    python gen_attempts.py [--model qwen2.5:7b-instruct] [--samples 4]

Each sample is run against the official tests. The pass rate estimates task difficulty (for the tiers) and
the failing samples become the "failed attempt" a student shows the tutor (report, Theme 4). Resumable.
"""
import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import common as C

OUT = C.DATA / "attempts.jsonl"
SYSTEM = "You are a student learning Python. Write the function the task asks for. Reply with ONE python code block only."


def one(problem: dict, llms: dict, k: int, temperature: float = 0.8) -> dict:
    llm = llms[k]
    res = llm.chat([{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"Complete this function:\n\n```python\n{problem['prompt']}```"}],
                   temperature=temperature, max_tokens=300)
    code = C.extract_function(res.text, problem["entry_point"])
    ok = C.passes(problem, code)
    return {"task_id": problem["task_id"], "sample": k, "seed": 1000 + k, "model": llm.model, "code": code,
            "passed": ok, "fail_output": "" if ok else C.failing_output(problem, code)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:7b-instruct")
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--extra-rounds", type=int, default=3, help="extra samples (temperature 1.0) for tasks with no failing attempt yet")
    a = ap.parse_args()
    probs = C.load_humaneval()
    llms = {k: C.make_llm(a.model, 1000 + k, stop=["```\n\n"]) for k in range(a.samples + a.extra_rounds)}
    def records():
        return [json.loads(line) for line in OUT.read_text().splitlines()] if OUT.exists() else []

    def run(jobs, temperature, fh, ex):
        print(f"{len(jobs)} samples to generate (temperature {temperature})", flush=True)
        t0 = time.time()
        for i, rec in enumerate(ex.map(lambda j: one(j[0], llms, j[1], temperature), jobs), 1):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            if i % 20 == 0:
                print(f"  {i}/{len(jobs)}  {time.time() - t0:.0f}s", flush=True)

    done = {(r["task_id"], r["sample"]) for r in records()}
    with OUT.open("a") as fh, ThreadPoolExecutor(a.workers) as ex:
        run([(p, k) for p in probs.values() for k in range(a.samples) if (p["task_id"], k) not in done], 0.8, fh, ex)
        for k in range(a.samples, a.samples + a.extra_rounds):          # extra rounds only for tasks with no failure yet
            recs = records()
            failed = {r["task_id"] for r in recs if not r["passed"]}
            have = {(r["task_id"], r["sample"]) for r in recs}
            jobs = [(p, k) for p in probs.values() if p["task_id"] not in failed and (p["task_id"], k) not in have]
            if jobs:
                run(jobs, 1.0, fh, ex)
    print("done")


if __name__ == "__main__":
    main()
