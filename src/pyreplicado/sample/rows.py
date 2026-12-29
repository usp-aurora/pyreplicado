"""Turns the files of the sample into rows of Replicado's tables, and loads them.

How each situation is stored was taken from counts over many students, never
from the record of one of them.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from importlib import resources
import json
from typing import TYPE_CHECKING, Any

from sqlalchemy import CHAR, delete, insert

from pyreplicado.sample.student import OUTCOMES, read_students
from pyreplicado.schema import Base

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy import Column, Connection, Engine

    from pyreplicado.sample.student import Student

Rows = dict[str, list[dict[str, Any]]]

BCC = 45052
NO_CLASS = "0"  # the class code of transfer credits, exchanges and requests
TEACHERS = ((99000101, "Dora Docente"), (99000102, "Pedro Professor"))
SCHEDULES = ((1, "seg", "08:00", "09:40"), (2, "qua", "10:00", "11:40"))


def _read_catalog() -> dict[str, Any]:
    text = resources.files(__package__).joinpath("catalog.json").read_text(encoding="utf-8")
    content: dict[str, Any] = json.loads(text)
    return content


def _as_stored(column: Column[Any], value: object) -> object:
    """The value as the SQL Server driver returns it, e.g. CHAR padded with spaces."""
    if value is None:
        return None
    if isinstance(column.type, CHAR):
        return str(value).ljust(column.type.length or 0)
    python_type = column.type.python_type
    if python_type is datetime:
        return datetime.fromisoformat(str(value))
    if python_type is Decimal:
        return Decimal(str(value))
    return value


def _start_of(term: str) -> str:
    year, semester = term.split(".")
    return f"{year}-{'03' if semester == '1' else '08'}-01"


def _link(number: int, name: str, kind: str, started: str, **more: object) -> dict[str, Any]:
    course = {"codcurgrd": None, "codhab": None, "codclg": None, "sglclg": None, "tiping": None}
    return course | {
        "codpes": number,
        "numseqpes": 1,
        "tipvin": kind,
        "dtainivin": started,
        "sitatl": "A",
        "dtainisitatl": started,
        "stabcocadvin": "F",
        "codund": 45,
        "nompes": name,
        **more,
    }


def _history_rows(
    student: Student, versions: dict[str, int]
) -> tuple[list[dict[str, Any]], dict[tuple[str, str], dict[str, Any]]]:
    """The student's lines of HISTESCOLARGR, and the classes they were in."""
    history = []
    classes: dict[tuple[str, str], dict[str, Any]] = {}
    used: set[tuple[int, str, str]] = set()
    for entry in student.history:
        if entry.subject not in versions:
            raise ValueError(
                f"{student.name}: {entry.subject} is not in catalog.json."
                " Run scripts/export_sample.py to add it."
            )
        version = versions[entry.subject]
        code, begins = NO_CLASS, student.started
        if entry.term is not None:
            begins = _start_of(entry.term)
            group = 45
            code = f"{entry.term.replace('.', '')}{group}"
            while (entry.program, entry.subject, code) in used:  # two classes in one term
                group += 1
                code = f"{entry.term.replace('.', '')}{group}"
            classes[entry.subject, code] = {
                "coddis": entry.subject,
                "verdis": version,
                "codtur": code,
                "tiptur": "Teórica",
                "numvagtur": 60,
                "dtainitur": begins,
                "statur": "C",
                "tipmtr": "N",
            }
        used.add((entry.program, entry.subject, code))
        stamtr, rstfim = OUTCOMES[entry.outcome]
        history.append(
            {
                "codpes": student.number,
                "codpgm": entry.program,
                "coddis": entry.subject,
                "verdis": version,
                "codtur": code,
                "dtacrihst": begins,
                "stamtr": stamtr,
                "rstfim": rstfim,
                "notfim": entry.grade,
            }
        )
    return history, classes


def people_rows(students: Iterable[Student], versions: dict[str, int]) -> Rows:
    links, history = [], []
    classes: dict[tuple[str, str], dict[str, Any]] = {}
    for student in students:
        bcc = {"codcurgrd": BCC, "codhab": 0, "codclg": 45, "sglclg": "CG", "tiping": "Vestibular"}
        links.append(_link(student.number, student.name, "ALUNOGR", student.started, **bcc))
        lines, attended = _history_rows(student, versions)
        history += lines
        classes |= attended
        if student.updates:  # the classes of the updates exist from the start
            classes |= _history_rows(student.after(len(student.updates)), versions)[1]
    links += [_link(number, name, "SERVIDOR", "2010-03-01") for number, name in TEACHERS]
    teaching = []
    for i, ((subject, code), row) in enumerate(sorted(classes.items())):
        schedule, day, _, _ = SCHEDULES[i % len(SCHEDULES)]
        teaching.append(
            {
                "codpes": TEACHERS[i % len(TEACHERS)][0],
                "coddis": subject,
                "verdis": row["verdis"],
                "codtur": code,
                "codperhor": schedule,
                "diasmnocp": day,
                "dtainiocp": row["dtainitur"],
                "dtainiaul": row["dtainitur"],
                "stamis": "N",
            }
        )
    return {
        "VINCULOPESSOAUSP": links,
        "TURMAGR": list(classes.values()),
        "HISTESCOLARGR": history,
        "PERIODOHORARIO": [
            {"codperhor": number, "horent": begin, "horsai": end}
            for number, _, begin, end in SCHEDULES
        ],
        "MINISTRANTE": teaching,
    }


def _versions(catalog: Rows) -> dict[str, int]:
    """The version in force of each subject, which classes point to."""
    versions: dict[str, int] = {}
    for subject in catalog["DISCIPLINAGR"]:
        if subject["dtaatvdis"]:
            code = subject["coddis"]
            versions[code] = max(versions.get(code, 0), subject["verdis"])
    return versions


def _catalog_rows() -> Rows:
    return {
        table: [dict(zip(content["columns"], row, strict=True)) for row in content["rows"]]
        for table, content in _read_catalog().items()
    }


def sample_rows() -> Rows:
    """Every row of the sample, by table, still in the readable form of the files."""
    catalog = _catalog_rows()
    return catalog | people_rows(read_students(), _versions(catalog))


def _load(connection: Connection, name: str, rows: list[dict[str, Any]]) -> None:
    table = Base.metadata.tables[name]
    stored = [{k: _as_stored(table.c[k], v) for k, v in row.items()} for row in rows]
    connection.execute(insert(table), stored)


def load_sample(engine: Engine) -> None:
    with engine.begin() as connection:
        for name, rows in sample_rows().items():
            _load(connection, name, rows)


def replace_history(engine: Engine, student: Student) -> None:
    """Make the sample's history of this student the one given."""
    lines, _ = _history_rows(student, _versions(_catalog_rows()))
    history = Base.metadata.tables["HISTESCOLARGR"]
    with engine.begin() as connection:
        connection.execute(delete(history).where(history.c.codpes == student.number))
        _load(connection, "HISTESCOLARGR", lines)
