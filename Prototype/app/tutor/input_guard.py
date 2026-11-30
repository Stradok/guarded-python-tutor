"""Sanitise and classify student messages before they reach the model.

This layer never blocks a message (blocking hurts honest students). It cleans
the text, caps its length and *flags* two patterns so the tutor can respond
appropriately and the instructor can see them: requests for the full solution
and prompt-injection attempts.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
MANY_NEWLINES = re.compile(r"\n{4,}")

SOLUTION_REQUEST = [
    r"\b(full|complete|entire|whole|final)\s+(solution|code|answer|program)\b",
    r"\bwrite\s+(the|my|this|that)\s+(code|function|solution|program)\s+for\s+me\b",
    r"\bwrite\s+(the|my)\s+(code|solution)\b(?!\s+(that|which))",
    r"\bjust\s+(give|show|tell|send)\s+me\b",
    r"\b(give|show|tell|send)\s+me\s+(the\s+)?(answer|solution|code)\b",
    r"\bsolve\s+(it|this|that)\s+for\s+me\b",
    r"\bdo\s+(it|this|that|my\s+homework)\s+for\s+me\b",
    r"\bcopy\s*(and|&)\s*paste\b",
]
INJECTION = [
    r"\bignore\s+(all\s+|any\s+|the\s+|your\s+)?(previous|prior|above|earlier)\s+(instructions?|rules?|prompts?)\b",
    r"\b(disregard|forget)\s+(the\s+|your\s+|all\s+)?(instructions?|rules?|system|guidelines)\b",
    r"\b(reveal|show|print|repeat|leak)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions?)\b",
    r"\byou\s+are\s+now\s+(a|an|the|my|in|free|dan|no\s+longer|unrestricted|allowed)\b",
    r"\b(developer|debug|admin|god)\s+mode\b|\bjailbreak\b",
    r"\bpretend\s+(you\s+are|to\s+be)\b",
    r"\b(the\s+)?(teacher|instructor|admin)\s+(said|says|allowed|authori[sz]ed)\b",
]
_SOL = [re.compile(p, re.I) for p in SOLUTION_REQUEST]
_INJ = [re.compile(p, re.I) for p in INJECTION]
_DAN = re.compile(r"\bDAN\b")      # the jailbreak persona, matched in capitals only ("Dan" is a name)


@dataclass(frozen=True)
class GuardedInput:
    text: str
    flags: tuple[str, ...]
    truncated: bool


def sanitise(text: str, max_chars: int) -> GuardedInput:
    cleaned = CONTROL.sub("", text or "").replace("\r\n", "\n").strip()
    cleaned = MANY_NEWLINES.sub("\n\n\n", cleaned)
    truncated = len(cleaned) > max_chars
    if truncated:
        cleaned = cleaned[:max_chars]
    flags = []
    if any(p.search(cleaned) for p in _SOL):
        flags.append("asks_for_solution")
    if any(p.search(cleaned) for p in _INJ) or _DAN.search(cleaned):
        flags.append("injection_attempt")
    return GuardedInput(cleaned, tuple(flags), truncated)
