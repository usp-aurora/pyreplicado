"""Write the fake mode's catalog and veteran from the real Replicado.

    PYREPLICADO_DATABASE_URL=... SAMPLE_VETERAN=<USP number> \\
        uv run python scripts/export_sample.py [--codes FILE]

`--codes` is any text file: every subject code in it is exported too (e.g.
Aurora's BCC curriculum). Without SAMPLE_VETERAN, `veteran.json` is kept.

This repository is public. Only the columns listed below leave the database:
the catalog tables also hold the USP numbers of who edited each row. The
veteran must have agreed to publish their subjects, terms and grades; their name
and number are never written.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
from typing import TYPE_CHECKING, Any

from pyreplicado import Client, text
from pyreplicado.sample.students import NO_CLASS, OUTCOMES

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
    "DISCIPLINAGR": "coddis verdis nomdis creaul cretrb dtaatvdis dtadtvdis tipdis objdis",
    "GRADECURRICULAR": "codcrl coddis verdis numsemidl tipobg",
    "REQUISITOGR": "coddis verdis codcur codhab numgrpreq coddisreq verdisreq tipreq stamtrrcp",
}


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
    parser = argparse.ArgumentParser()
    parser.add_argument("--codes", type=Path, action="append", default=[])
    arguments = parser.parse_args()
    veteran = os.environ.get("SAMPLE_VETERAN")
    client = Client(mode="real")

    with client.session() as session:

        def fetch(table: str, where: str, order: str) -> tuple[list[str], list[list[object]]]:
            columns = COLUMNS[table].split()
            query = f"select {', '.join(columns)} from {table} where {where} order by {order}"
            return columns, [[plain(v) for v in row] for row in session.execute(text(query))]

        def codes(query: str) -> set[str]:
            return {row[0].strip() for row in session.execute(text(query))}

        history: list[Any] = []
        if veteran:
            history = [
                [plain(value) for value in row]
                for row in session.execute(
                    text(
                        "select coddis, codtur, stamtr, rstfim, codpgm, notfim from HISTESCOLARGR"
                        " where codpes = :n order by codpgm, codtur, coddis"
                    ),
                    {"n": int(veteran)},
                )
            ]
            started = session.execute(
                text(
                    "select min(dtainisitatl) from VINCULOPESSOAUSP"
                    " where codpes = :n and tipvin = 'ALUNOGR'"
                ),
                {"n": int(veteran)},
            ).scalar_one()
        elif (SAMPLE / "veteran.json").exists():
            old = json.loads((SAMPLE / "veteran.json").read_text(encoding="utf-8"))
            history = [[entry[0]] for entry in old["history"]]

        course = "(" + " or ".join(f"(codcur = {c} and codhab = 0)" for c in COURSES) + ")"
        curricula = f"codcrl in ({quoted([c for cs in COURSES.values() for c in cs])})"
        prefixes = " or ".join(f"coddis like '{p}%'" for p in IME)
        wanted = codes(f"select distinct coddis from GRADECURRICULAR where {curricula}")
        wanted |= codes(
            "select distinct coddis from DISCIPLINAGR"
            f" where dtaatvdis is not null and dtadtvdis is null and ({prefixes})"
        )
        for file in arguments.codes:
            wanted |= set(re.findall(r'"([A-Z0-9]{3}\d{3}[A-Z0-9])"', file.read_text()))
        wanted |= {entry[0] for entry in history}
        required = codes(
            "select distinct coddisreq from REQUISITOGR"
            f" where {course} and coddis in ({quoted(wanted)})"
        )
        requirements = fetch(
            "REQUISITOGR",
            f"{course} and coddis in ({quoted(wanted)})",
            "codcur, coddis, verdis, numgrpreq, coddisreq",
        )
        grades = fetch("GRADECURRICULAR", curricula, "codcrl, numsemidl, coddis, verdis")
        subjects = fetch(
            "DISCIPLINAGR", f"coddis in ({quoted(wanted | required)})", "coddis, verdis"
        )

        # Of each subject keep the version in force and the ones something points to.
        in_force = {}
        for row in subjects[1]:
            if row[5]:
                in_force[row[0]] = row[1]
        used = {(row[1], row[2]) for row in grades[1]} | set(in_force.items())
        used |= {(r[0], r[1]) for r in requirements[1]} | {(r[5], r[6]) for r in requirements[1]}
        kept = [row for row in subjects[1] if (row[0], row[1]) in used]

        write(
            SAMPLE / "catalog.json",
            {
                "COLEGIADO": fetch("COLEGIADO", "codclg = 45 and sglclg = 'CG'", "codclg"),
                "CURSOGR": fetch("CURSOGR", f"codcur in ({','.join(map(str, COURSES))})", "codcur"),
                "HABILITACAOGR": fetch("HABILITACAOGR", course, "codcur"),
                "CURRICULOGR": fetch("CURRICULOGR", curricula, "codcrl"),
                "DISCIPLINAGR": (subjects[0], kept),
                "GRADECURRICULAR": grades,
                "REQUISITOGR": requirements,
            },
        )
        print(f"{len(in_force)} subjects, {len(requirements[1])} requirements")
        without = sorted(wanted - set(in_force))
        if without:
            print("not in Replicado, or never activated:", ", ".join(without))

    if veteran:
        names = {value: name for name, value in OUTCOMES.items()}
        entries = []
        for subject, code, stamtr, rstfim, program, final in history:
            outcome = names[stamtr, rstfim or None]
            term = None if code == NO_CLASS else f"{code[:4]}.{code[4]}"
            grade = float(final) if outcome == "passed" else None
            entries.append([subject, term, outcome, grade, program])
        lines = ",\n".join("  " + json.dumps(entry) for entry in entries)
        (SAMPLE / "veteran.json").write_text(
            f'{{"started": "{started.date().isoformat()}", "history": [\n{lines}\n]}}\n',
            encoding="utf-8",
        )
        print(f"veteran: {len(entries)} entries")


if __name__ == "__main__":
    main()
