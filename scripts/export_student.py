"""Copy a real student's history from Replicado to the sample, without their identity.

    PYREPLICADO_DATABASE_URL=... uv run python scripts/export_student.py \\
        --name "Kiwi Colcheia" --about "A long history, with an exchange"

This repository is public: run it only for someone who agreed to publish their
subjects, terms and grades. Tell them that the sequence of subjects may be enough
for a classmate to recognise them. `--name` is an invented name. The script asks
for the USP number (or reads SAMPLE_USP_NUMBER) and never writes it.

Running it again with the same name updates that student.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import unicodedata

from pyreplicado import Client, text
from pyreplicado.sample import sample_rows
from pyreplicado.sample.student import OUTCOMES, Entry, Student, as_json, real_students
from pyreplicado.sample.students import BCC, INVENTED, NO_CLASS

FOLDER = Path(__file__).parent.parent / "src/pyreplicado/sample/real_students"
GRADED = ("passed", "failed", "failed by absence")


def file_name(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_") + ".json"


def number_for(name: str) -> int:
    """The student's current invented number, or the next free one."""
    students = [*real_students(), *INVENTED]
    same = [student.number for student in students if student.name == name]
    return same[0] if same else max(student.number for student in students) + 1


def entry(subject: str, code: str, stamtr: str, rstfim: str | None, program: int, grade: object):  # noqa: ANN201
    stored = (stamtr.strip(), (rstfim or "").strip() or None)
    outcome = {value: name for name, value in OUTCOMES.items()}.get(stored)
    if outcome is None:
        raise SystemExit(
            f"{subject.strip()}: the sample does not know the outcome (stamtr, rstfim) = {stored}."
            " Add it to Outcome and OUTCOMES in src/pyreplicado/sample/student.py."
        )
    code = code.strip()
    return Entry(
        subject=subject.strip(),
        term=None if code == NO_CLASS else f"{code[:4]}.{code[4:5]}",
        outcome=outcome,
        grade=float(str(grade)) if outcome in GRADED and grade is not None else None,
        program=program,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--name", required=True, help="an invented name")
    parser.add_argument("--about", required=True, help="what this history is good for testing")
    arguments = parser.parse_args()
    if arguments.name in {student.name for student in INVENTED}:
        parser.error("an invented student already has this name")
    person = {"n": int(os.environ.get("SAMPLE_USP_NUMBER") or input("USP number: "))}

    with Client(mode="real").session() as session:
        links = session.execute(
            text(
                "select codcurgrd, sitatl, dtainisitatl from VINCULOPESSOAUSP"
                " where codpes = :n and tipvin = 'ALUNOGR'"
            ),
            person,
        ).all()
        if not any(course == BCC and status.strip() == "A" for course, status, _ in links):
            raise SystemExit("The sample only holds active students of the BCC.")
        rows = session.execute(
            text(
                "select coddis, codtur, stamtr, rstfim, codpgm, notfim from HISTESCOLARGR"
                " where codpes = :n order by codpgm, codtur, coddis"
            ),
            person,
        ).all()

    student = Student(
        number=number_for(arguments.name),
        name=arguments.name,
        about=arguments.about,
        started=min(started for *_, started in links).date().isoformat(),
        history=[entry(*row) for row in rows],
    )
    path = FOLDER / file_name(student.name)
    known = {row["coddis"] for row in sample_rows()["DISCIPLINAGR"]}
    path.write_text(as_json(student), encoding="utf-8")
    print(f"{path}: {student.number}, {len(student.history)} entries")
    missing = sorted({e.subject for e in student.history} - known)
    if missing:
        print("Not in the catalog yet, run scripts/export_sample.py:", ", ".join(missing))


if __name__ == "__main__":
    main()
