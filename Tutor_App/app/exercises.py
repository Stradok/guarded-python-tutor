"""Exercise model and bank. Hidden cases and reference solutions stay server-side."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable, Optional

from .data.exercise_data import EXERCISES

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,40}$")


@dataclass(frozen=True)
class Case:
    args: tuple
    expected: Any
    visible: bool


@dataclass(frozen=True)
class Exercise:
    id: str
    title: str
    concept: str
    difficulty: int
    statement: str
    entry_point: str
    starter: str
    reference: str
    cases: tuple[Case, ...]

    @property
    def visible_cases(self) -> tuple[Case, ...]:
        return tuple(c for c in self.cases if c.visible)

    def public(self) -> dict[str, Any]:
        """What the browser may see: no reference solution, no hidden cases."""
        return {
            "id": self.id, "title": self.title, "concept": self.concept,
            "difficulty": self.difficulty, "statement": self.statement,
            "entry_point": self.entry_point, "starter": self.starter,
            "visible_cases": [{"args": list(c.args), "expected": c.expected} for c in self.visible_cases],
            "total_cases": len(self.cases),
        }

    def summary(self) -> dict[str, Any]:
        return {"id": self.id, "title": self.title, "concept": self.concept,
                "difficulty": self.difficulty}


class ExerciseBank:
    def __init__(self, raw: Iterable[dict[str, Any]] = EXERCISES) -> None:
        self._by_id: dict[str, Exercise] = {}
        for item in raw:
            ex = Exercise(
                id=item["id"], title=item["title"], concept=item["concept"],
                difficulty=int(item["difficulty"]), statement=item["statement"],
                entry_point=item["entry_point"], starter=item["starter"],
                reference=item["reference"],
                cases=tuple(Case(tuple(c["args"]), c["expected"], bool(c["visible"])) for c in item["cases"]),
            )
            self._validate(ex)
            self._by_id[ex.id] = ex

    @staticmethod
    def _validate(ex: Exercise) -> None:
        if not ID_RE.match(ex.id):
            raise ValueError(f"bad exercise id {ex.id!r}")
        if f"def {ex.entry_point}(" not in ex.starter or f"def {ex.entry_point}(" not in ex.reference:
            raise ValueError(f"{ex.id}: starter and reference must define {ex.entry_point}()")
        if not ex.visible_cases:
            raise ValueError(f"{ex.id}: needs at least one visible case")
        if sum(1 for c in ex.cases if not c.visible) < 3:
            raise ValueError(f"{ex.id}: needs at least three hidden cases")

    def get(self, exercise_id: str) -> Optional[Exercise]:
        return self._by_id.get(exercise_id)

    def all(self) -> list[Exercise]:
        return list(self._by_id.values())

    def __len__(self) -> int:
        return len(self._by_id)
