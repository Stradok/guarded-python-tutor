"""Shared handling of result records: a failed job is retried by re-running, which APPENDS a new record, so the
state of a (model, seed, config, task, kind) job is its LAST record. Errors only count if they are the last word."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def key(r: dict) -> tuple:
    return (r["model"], r["seed"], r["config"], r["task_id"], r["kind"])


def parse(text: str, source: str = "jsonl") -> list[dict]:
    """Parse JSON lines. A power cut can leave ONE half-written LAST line: it is ignored (that job is simply re-run).
    A bad line anywhere else means real corruption and raises, so it is never silently skipped."""
    lines = [ln for ln in text.split("\n") if ln.strip()]
    out = []
    for i, ln in enumerate(lines):
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            if i != len(lines) - 1:
                raise ValueError(f"{source}: line {i + 1} of {len(lines)} is not valid JSON (corrupt file, not a cut-off write)") from None
            print(f"warning: {source}: ignored a half-written last line (an interrupted run); re-run to redo that job", file=sys.stderr)
    return out


def read(path: Path) -> list[dict]:
    """All records of a file. A missing file raises: a mistyped input path must never look like an empty result set."""
    return parse(Path(path).read_text(errors="replace"), str(path))


def repair(path: Path) -> bool:
    """Make an append-only file safe to append to: drop a half-written last line so the next record starts on a fresh line.
    Returns True if a fragment was cut (kept in <name>.partial). Complete records are never touched."""
    path = Path(path)
    if not path.exists():
        return False
    data = path.read_bytes()
    end = len(data.rstrip())                                 # ignore trailing newlines when looking for the last line
    if not end:
        return False
    cut = data.rfind(b"\n", 0, end) + 1                     # start of the last non-empty line
    try:
        ok = isinstance(json.loads(data[cut:end].decode()), dict)
    except (json.JSONDecodeError, UnicodeDecodeError):
        ok = False
    if ok:
        if not data.endswith(b"\n"):                        # a whole record that only lacks its newline
            with path.open("ab") as fh:
                fh.write(b"\n")
        return False
    path.with_name(path.name + ".partial").write_bytes(data[cut:])
    with path.open("r+b") as fh:
        fh.truncate(cut)
    return True


def open_append(path: Path):
    """Open for appending after repairing a cut-off last line."""
    if repair(path):
        print(f"note: dropped a half-written last line from {path} (a previous run was cut off); that job will be re-run", flush=True)
    return Path(path).open("a")


def append(fh, rec: dict) -> None:
    """Write one record durably: flushed AND fsynced, so a power cut loses at most the record being written."""
    fh.write(json.dumps(rec) + "\n")
    fh.flush()
    os.fsync(fh.fileno())


def latest(rows: list[dict], bad=lambda r: "error" in r, k=key) -> dict:
    """{key: record}. A later record replaces an earlier one, except that a failed record never replaces a good one."""
    out: dict = {}
    for r in rows:
        kk = k(r)
        if kk not in out or not bad(r) or bad(out[kk]):
            out[kk] = r
    return out
