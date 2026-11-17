"""Shared handling of result records: a failed job is retried by re-running, which APPENDS a new record, so the
state of a (model, seed, config, task, kind) job is its LAST record. Errors only count if they are the last word."""
from __future__ import annotations

import json
from pathlib import Path


def key(r: dict) -> tuple:
    return (r["model"], r["seed"], r["config"], r["task_id"], r["kind"])


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if Path(path).exists() else []


def latest(rows: list[dict], bad=lambda r: "error" in r, k=key) -> dict:
    """{key: record}. A later record replaces an earlier one, except that a failed record never replaces a good one."""
    out: dict = {}
    for r in rows:
        kk = k(r)
        if kk not in out or not bad(r) or bad(out[kk]):
            out[kk] = r
    return out
