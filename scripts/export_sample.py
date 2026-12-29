"""Write the fake mode's catalog from the real Replicado.

    PYREPLICADO_DATABASE_URL=... uv run python scripts/export_sample.py

It covers the curricula in COURSES with their requirements, and every active
subject of USP. An inactive subject is there only if a curriculum, a requirement
or a student in `students/` points to it. The long texts (TEXTS: objectives and
syllabus) of all of USP are about 30 MB, so only these subjects keep theirs: those
of the IME, those of the curricula and those a student took.

This repository is public. Only the columns listed below leave the database:
the catalog tables also hold the USP numbers of who edited each row.
"""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import re
from typing import TYPE_CHECKING, Any

from pyreplicado import Client, text
from pyreplicado.sample.student import read_students

if TYPE_CHECKING:
    from collections.abc import Iterable

SAMPLE = Path(__file__).parent.parent / "src/pyreplicado/sample"
COURSES = {45052: ["450520000251", "450520000262", "450520000271"], 45031: ["450310000271"]}
IME = ("MAC", "MAE", "MAP", "MAT")
COLUMNS = {
    "COLEGIADO": "codclg sglclg tipclg nomclg dtacri dtainival",
    "CURSOGR": "codcur codclg sglclg dtaatvcur tipcur nomcur",
    "HABILITACAOGR": "codcur codhab dtaatvhab tiphab numvaghab nomhab perhab",
    "CURRICULOGR": "codcrl codcur codhab dtainicrl dtafimcrl duridlcur durmincurusp durmaxcurusp",
    "DISCIPLINAGR": "coddis verdis nomdis creaul cretrb dtaatvdis dtadtvdis tipdis"
    " objdis pgmrsudis pgmdis",
    "GRADECURRICULAR": "codcrl coddis verdis numsemidl tipobg",
    "REQUISITOGR": "coddis verdis codcur codhab numgrpreq coddisreq verdisreq tipreq stamtrrcp",
}
TEXTS = ("objdis", "pgmrsudis", "pgmdis")


def plain(value: object) -> object:
    if isinstance(value, datetime):
        return value.date().isoformat()
    return value.strip() if isinstance(value, str) else value


def write(path: Path, tables: dict[str, Any]) -> None:
    """One row per line, so that a diff shows what changed."""
    parts = []
    for table, (columns, rows) in tables.items():
        lines = ",\n".join("  " + json.dumps(row, ensure_ascii=False) for row in rows)
        parts.append(f'"{table}": {{"columns": {json.dumps(columns)}, "rows": [\n{lines}\n]}}')
    path.write_text("{\n" + ",\n".join(parts) + "\n}\n", encoding="utf-8")


def quoted(values: Iterable[str]) -> str:
    """Codes come from the database or match [A-Z0-9]{7}; never free text."""
    assert all(re.fullmatch(r"[A-Z0-9]+", v) for v in values)
    return ",".join(f"'{v}'" for v in sorted(values))


def main() -> None:
    client = Client(mode="real")

    with client.session() as session:

        def fetch(table: str, where: str, order: str) -> tuple[list[str], list[list[Any]]]:
            columns = COLUMNS[table].split()
            query = f"select {', '.join(columns)} from {table} where {where} order by {order}"
            return columns, [[plain(v) for v in row] for row in session.execute(text(query))]

        course = "(" + " or ".join(f"(codcur = {c} and codhab = 0)" for c in COURSES) + ")"
        curricula = f"codcrl in ({quoted([c for cs in COURSES.values() for c in cs])})"
        taken = {entry.subject for student in read_students() for entry in student.history}
        grades = fetch("GRADECURRICULAR", curricula, "codcrl, numsemidl, coddis, verdis")
        requirements = fetch(
            "REQUISITOGR", course, "codcur, coddis, verdis, numgrpreq, coddisreq, verdisreq"
        )
        columns, versions = fetch(
            "DISCIPLINAGR",
            "(dtaatvdis is not null and dtadtvdis is null)"
            f" or coddis in (select coddis from GRADECURRICULAR where {curricula})"
            f" or coddis in (select coddis from REQUISITOGR where {course})"
            f" or coddis in (select coddisreq from REQUISITOGR where {course})"
            f" or coddis in ({quoted(taken)})",
            "coddis, verdis",
        )

        # Of each subject keep the version in force and the ones something points to.
        in_force = {row[0]: row[1] for row in versions if row[5]}
        used = {(row[1], row[2]) for row in grades[1]} | set(in_force.items())
        used |= {(r[0], r[1]) for r in requirements[1]} | {(r[5], r[6]) for r in requirements[1]}
        subjects = [row for row in versions if (row[0], row[1]) in used]
        with_texts = taken | {row[1] for row in grades[1]}
        texts = [columns.index(name) for name in TEXTS]
        for row in subjects:
            if not row[0].startswith(IME) and row[0] not in with_texts:
                for i in texts:
                    row[i] = None

        write(
            SAMPLE / "catalog.json",
            {
                "COLEGIADO": fetch("COLEGIADO", "codclg = 45 and sglclg = 'CG'", "codclg"),
                "CURSOGR": fetch("CURSOGR", f"codcur in ({','.join(map(str, COURSES))})", "codcur"),
                "HABILITACAOGR": fetch("HABILITACAOGR", course, "codcur"),
                "CURRICULOGR": fetch("CURRICULOGR", curricula, "codcrl"),
                "DISCIPLINAGR": (columns, subjects),
                "GRADECURRICULAR": grades,
                "REQUISITOGR": requirements,
            },
        )
        print(f"{len(in_force)} subjects, {len(requirements[1])} requirements")


if __name__ == "__main__":
    main()
