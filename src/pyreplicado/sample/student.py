"""The format of a student of the sample: one JSON file in `students/`.

The README ("Adding a student") says how to add one.
"""

from __future__ import annotations

from dataclasses import replace
from importlib import resources
import json
from typing import Annotated, Any, Literal

from pydantic import ConfigDict, Field, TypeAdapter
from pydantic.dataclasses import dataclass

Outcome = Literal[
    "passed",
    "failed",
    "failed by absence",
    "enrolled",
    "transfer credit",
    "withdrawn",
    "removed",
    "requested",
]
# Outcome -> (stamtr, rstfim). "E" + "T" is a withdrawal ("trancamento").
OUTCOMES: dict[Outcome, tuple[str, str | None]] = {
    "passed": ("M", "A"),
    "failed": ("M", "RN"),
    "failed by absence": ("M", "RA"),
    "enrolled": ("M", None),
    "transfer credit": ("M", "D"),
    "withdrawn": ("E", "T"),
    "removed": ("E", None),
    "requested": ("I", None),
}


@dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class Entry:
    """One line of the history."""

    subject: Annotated[str, Field(pattern=r"^[A-Z0-9]{7}$")]
    # "2025.1"; None: no class (transfer credits, exchanges and requests).
    term: Annotated[str | None, Field(pattern=r"^\d{4}\.[12]$")]
    outcome: Outcome
    grade: Annotated[float | None, Field(ge=0, le=10)] = None
    program: int = 1  # 2 after the student changes course, and so on


@dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class Update:
    """What USP changes in a history at once, for testing what comes after."""

    about: str  # in Portuguese: applications show it to who is testing
    # A line replaces the one with the same subject, term and program; others are new.
    entries: Annotated[list[Entry], Field(min_length=1)]


@dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class Student:
    """A student of the BCC."""

    # Always invented: the range keeps a real USP number out of the sample.
    number: Annotated[int, Field(gt=99000000, lt=99000100)]
    name: str  # always invented
    about: str  # what this student is good for testing
    started: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
    history: list[Entry]
    # In order. The sample starts before the first (`Client.show_sample_updates`).
    updates: list[Update] = Field(default_factory=list)

    def after(self, updates: int) -> Student:
        """The student once the first `updates` updates have happened."""
        if not 0 <= updates <= len(self.updates):
            raise ValueError(f"{self.name} has {len(self.updates)} updates, not {updates}")
        lines = {(e.program, e.subject, e.term): e for e in self.history}
        if updates and len(lines) < len(self.history):
            raise ValueError(f"{self.name}: two lines for one subject, term and program")
        for update in self.updates[:updates]:
            lines |= {(e.program, e.subject, e.term): e for e in update.entries}
        return replace(self, history=list(lines.values())) if updates else self


_FORMAT = TypeAdapter(Student)


def read_students() -> list[Student]:
    """Everyone in `students/`, by number."""
    folder = resources.files(__package__).joinpath("students")
    files = [file for file in folder.iterdir() if file.name.endswith(".json")]
    students = [_FORMAT.validate_json(file.read_bytes()) for file in files]
    return sorted(students, key=lambda student: student.number)


def as_json(student: Student) -> str:
    """The content of a student's file: one history entry per line, for readable diffs."""
    content: dict[str, Any] = _FORMAT.dump_python(student, exclude_defaults=True)
    history, updates = content.pop("history"), content.pop("updates", [])

    def entries(name: str, lines: list[dict[str, Any]], indent: str) -> str:
        body = ",\n".join(f"{indent}  {json.dumps(line)}" for line in lines)
        return f'{indent}"{name}": [\n{body}\n{indent}]'

    parts = [f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in content.items()]
    parts.append(entries("history", history, "  "))
    if updates:
        blocks = [
            f'    {{\n      "about": {json.dumps(update["about"], ensure_ascii=False)},\n'
            f"{entries('entries', update['entries'], '      ')}\n    }}"
            for update in updates
        ]
        parts.append('  "updates": [\n' + ",\n".join(blocks) + "\n  ]")
    return "{\n" + ",\n".join(parts) + "\n}\n"
