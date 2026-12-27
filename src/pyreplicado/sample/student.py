"""The format of a student of the sample, real or invented.

A real student is one JSON file in `real_students/`, with these same fields. The
README ("Adding a real history") says how to add one.
"""

from __future__ import annotations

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

_STRICT = ConfigDict(extra="forbid")


@dataclass(frozen=True, config=_STRICT)
class Entry:
    """One line of the history."""

    subject: Annotated[str, Field(pattern=r"^[A-Z0-9]{7}$")]
    # "2025.1"; None: no class (transfer credits, exchanges and requests).
    term: Annotated[str | None, Field(pattern=r"^\d{4}\.[12]$")]
    outcome: Outcome
    grade: Annotated[float | None, Field(ge=0, le=10)] = None
    program: int = 1  # 2 after the student changes course, and so on


@dataclass(frozen=True, config=_STRICT)
class Student:
    """A student of the BCC."""

    # Always invented: the range keeps a real USP number out of the sample.
    number: Annotated[int, Field(gt=99000000, lt=99000100)]
    name: str  # always invented
    about: str  # what this student is good for testing
    started: Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
    history: list[Entry]


_FORMAT = TypeAdapter(Student)


def real_students() -> list[Student]:
    """Everyone in `real_students/`, by number."""
    folder = resources.files(__package__).joinpath("real_students")
    files = [file for file in folder.iterdir() if file.name.endswith(".json")]
    students = [_FORMAT.validate_json(file.read_bytes()) for file in files]
    return sorted(students, key=lambda student: student.number)


def as_json(student: Student) -> str:
    """The content of a student's file: one history entry per line, for readable diffs."""
    content: dict[str, Any] = _FORMAT.dump_python(student, exclude_defaults=True)
    entries = content.pop("history")
    head = [f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in content.items()]
    lines = ",\n".join("    " + json.dumps(entry) for entry in entries)
    return "{\n" + ",\n".join([*head, f'  "history": [\n{lines}\n  ]']) + "\n}\n"
