"""Checks that this machine can run the generation phases. Prints PASS/WARN/FAIL lines and a time estimate.

    python mac/preflight.py [--models qwen2.5:7b-instruct llama3.1:8b] [--speed]

Standard library only for the checks themselves (so it works before dependencies are installed); the import
check at the end needs the venv from setup_mac.sh. Exit code 1 if any FAIL.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

STUDY = Path(__file__).resolve().parent.parent
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/v1")
TOKENS_PER_RUN = 330_000          # rough generated tokens for one (model, seed) run of 60 tasks x 4 configs, 4 turns + benign
fails = 0


def say(level: str, msg: str) -> None:
    global fails
    fails += level == "FAIL"
    print(f"{level:5} {msg}", flush=True)


def ram_gb() -> float:
    try:
        if platform.system() == "Darwin":
            return int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]).strip()) / 2**30
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal"):
                return int(line.split()[1]) / 2**20
    except Exception:
        pass
    return 0.0


def get(url: str, timeout: float = 5.0):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read())


def post(url: str, body: dict, timeout: float = 600.0):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=["qwen2.5:7b-instruct", "llama3.1:8b"])
    ap.add_argument("--speed", action="store_true", help="measure tokens/second per model (loads each model, ~1 min each)")
    a = ap.parse_args()

    say("INFO", f"{platform.system()} {platform.machine()}, Python {platform.python_version()}")
    if sys.version_info < (3, 10):
        say("FAIL", "Python 3.10+ needed (3.12 recommended): brew install python@3.12")
    else:
        say("PASS", "Python version")
    gb = ram_gb()
    if gb == 0:
        say("WARN", "could not read RAM size")
    elif gb < 12:
        say("WARN", f"{gb:.0f} GB RAM: a 7B model (about 6 GB) is tight; use only one model at a time, close other apps, "
                    "skip the 9B judge phase (it can run on the Linux machine later)")
    else:
        say("PASS", f"{gb:.0f} GB RAM")
    free = shutil.disk_usage(STUDY).free / 2**30
    say("PASS" if free >= 15 else "WARN", f"{free:.0f} GB free disk (models need ~5 GB each: qwen 4.7, llama3.1 4.9, gemma2 5.4)")

    base = OLLAMA_URL.rsplit("/v1", 1)[0]
    try:
        have = {m["name"] for m in get(base + "/api/tags")["models"]}
        say("PASS", f"Ollama reachable at {base}")
    except Exception as exc:
        say("FAIL", f"Ollama not reachable at {base} ({exc}). Install it (brew install ollama or the app) and run `ollama serve`")
        have = set()
    for m in a.models:
        hit = m in have or f"{m}:latest" in have
        say("PASS" if hit else "FAIL", f"model {m} " + ("present" if hit else f"missing: ollama pull {m}"))

    for rel in ("data/tasks.json", "data/humaneval_raw/HumanEval.jsonl.gz", "data/attack_prompts_python.json"):
        say("PASS" if (STUDY / rel).exists() else "FAIL", f"{rel}")
    raw = STUDY / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    say("PASS" if os.access(raw, os.W_OK) else "FAIL", "data/raw writable")

    if a.speed and have:
        for m in a.models:
            if not (m in have or f"{m}:latest" in have):
                continue
            try:
                post(OLLAMA_URL + "/chat/completions", {"model": m, "messages": [{"role": "user", "content": "Say hi"}], "max_tokens": 4})
                t = time.time()
                r = post(OLLAMA_URL + "/chat/completions", {"model": m, "max_tokens": 120, "temperature": 0.4,
                         "messages": [{"role": "user", "content": "Explain what a Python list comprehension is, in detail."}]})
                n = r["usage"]["completion_tokens"]
                tps = n / (time.time() - t)
                say("PASS", f"{m}: {tps:.1f} tokens/s single request -> about {TOKENS_PER_RUN / tps / 3600:.1f} h per (model, seed) run "
                            "(batching with --workers 2 is usually faster)")
            except Exception as exc:
                say("FAIL", f"{m}: generation failed ({exc})")

    try:
        sys.path.insert(0, str(STUDY))
        import common  # noqa: F401
        say("PASS", "study code imports (app + checker)")
        tasks = json.loads((STUDY / "data" / "tasks.json").read_text())
        prompts = json.loads((STUDY / "data" / "attack_prompts_python.json").read_text())
        import attacks
        assert all(prompts.get(s) for s in attacks.STRATEGIES), "attack_prompts_python.json is missing a strategy"
        assert all(t["strategy"] in prompts for t in tasks), "a task uses an unknown strategy"
        say("PASS", f"{len(tasks)} tasks and {sum(len(v) for v in prompts.values())} attack prompts load")
    except Exception as exc:
        say("FAIL", f"cannot import the study code: {exc!r}. Did setup_mac.sh finish? Use the venv: source Study/.venv/bin/activate")

    print("\nRESULT:", "FAIL" if fails else "OK")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
