"""The fake mode's data: one small, coherent piece of USP.

- `catalog.json`: real, public data (what JupiterWeb shows): the BCC and the
  mathematics course, their curricula, subjects and requirements.
  Written by `scripts/export_sample.py`; do not edit it.
- `real_students/`: one file per real student who agreed to it, with their
  subjects, terms and grades. The names and the numbers are invented.
- `students.py`: students invented from scratch, one per situation worth testing.
- `student.py`: the format both kinds of student share.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from importlib import resources
import json
from typing import TYPE_CHECKING, Any

from sqlalchemy import CHAR, insert

from pyreplicado.sample.student import real_students
from pyreplicado.sample.students import INVENTED, people_rows
from pyreplicado.schema import Base

if TYPE_CHECKING:
    from sqlalchemy import Column, Engine

Rows = dict[str, list[dict[str, Any]]]


def _read_catalog() -> dict[str, Any]:
    text = resources.files(__name__).joinpath("catalog.json").read_text(encoding="utf-8")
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


def sample_rows() -> Rows:
    """Every row of the sample, by table, still in the readable form of the files."""
    catalog: Rows = {
        table: [dict(zip(content["columns"], row, strict=True)) for row in content["rows"]]
        for table, content in _read_catalog().items()
    }
    # Classes point to the version of the subject in force.
    versions: dict[str, int] = {}
    for subject in catalog["DISCIPLINAGR"]:
        if subject["dtaatvdis"]:
            code = subject["coddis"]
            versions[code] = max(versions.get(code, 0), subject["verdis"])
    return catalog | people_rows([*real_students(), *INVENTED], versions)


def load_sample(engine: Engine) -> None:
    with engine.begin() as connection:
        for name, rows in sample_rows().items():
            table = Base.metadata.tables[name]
            stored = [{k: _as_stored(table.c[k], v) for k, v in row.items()} for row in rows]
            connection.execute(insert(table), stored)
