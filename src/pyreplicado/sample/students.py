"""The sample's people. Except for the veteran's history, everything is invented.

How each situation is stored was taken from counts over many students, never
from the record of one of them. The sample stops in the first semester of 2026.
"""

from __future__ import annotations

from typing import Any, NamedTuple

BCC, MATHEMATICS = 45052, 45031

# Outcome -> (stamtr, rstfim). "E" + "T" is a withdrawal ("trancamento").
OUTCOMES: dict[str, tuple[str, str | None]] = {
    "passed": ("M", "A"),
    "failed": ("M", "RN"),
    "failed by absence": ("M", "RA"),
    "enrolled": ("M", None),
    "transfer credit": ("M", "D"),
    "withdrawn": ("E", "T"),
    "removed": ("E", None),
    "requested": ("I", None),
}
NO_CLASS = "0"  # the class code of transfer credits, exchanges and requests


class Entry(NamedTuple):
    subject: str
    term: str | None  # "2025.1"; None: no class
    outcome: str
    grade: float | None = None
    program: int = 1


class Student(NamedTuple):
    number: int
    name: str
    started: str
    history: list[Entry]


def _term(term: str | None, outcome: str, *subjects: str, program: int = 1) -> list[Entry]:
    return [Entry(subject, term, outcome, program=program) for subject in subjects]


def _passed(term: str, program: int = 1, **grades: float) -> list[Entry]:
    return [Entry(code, term, "passed", grade, program) for code, grade in grades.items()]


FRESHMAN = Student(
    99000002,
    "Caio Calouro",
    "2026-01-27",
    [
        *_term("2026.1", "enrolled", "MAC0101", "MAC0105", "MAC0110", "MAC0329"),
        *_term("2026.1", "enrolled", "MAT0112", "MAT2453"),
        *_term(None, "requested", "MAC0121"),
    ],
)

# Fails, repeats, fails again, passes; also has an enrollment USP removed.
REPEATER = Student(
    99000003,
    "Rita Refaz",
    "2024-01-26",
    [
        *_passed("2024.1", MAC0101=7.5, MAC0329=6.0, MAC0105=5.0),
        Entry("MAC0110", "2024.1", "failed", 3.2),
        Entry("MAT2453", "2024.1", "failed", 2.1),
        Entry("MAT0112", "2024.1", "failed by absence", 0.0),
        *_passed("2024.2", MAC0110=6.8, MAC0216=5.5),
        Entry("MAT2453", "2024.2", "failed", 4.4),
        *_term("2024.2", "removed", "MAC0121"),
        *_passed("2025.1", MAT2453=5.0, MAT0112=6.1, MAC0121=7.0),
        *_passed("2025.2", MAC0239=5.3, MAE0119=6.4),
        Entry("MAT2454", "2025.2", "failed", 3.9),
        Entry("MAC0323", "2025.2", "failed by absence", 1.0),
        *_term("2026.1", "enrolled", "MAC0323", "MAT2454", "MAT0122", "MAC0102"),
    ],
)

# Two years of mathematics, then the BCC with what could be credited.
TRANSFERRED = Student(
    99000004,
    "Tadeu Transferido",
    "2024-01-26",
    [
        *_passed("2022.1", MAT0112=8.0, MAT2453=7.2, MAC0110=9.1),
        *_passed("2022.2", MAT0122=6.7, MAT2454=6.9, MAE0119=7.7),
        *_passed("2023.1", MAT0236=5.8, MAC0121=8.8),
        Entry("MAT0236", "2022.2", "failed", 4.0),
        *_term(None, "transfer credit", "MAT0112", "MAT2453", "MAC0110", program=2),
        *_term(None, "transfer credit", "MAT0122", "MAT2454", "MAE0119", program=2),
        *_term(None, "transfer credit", "MAT0236", "MAC0121", program=2),
        *_passed("2024.1", program=2, MAC0101=9.0, MAC0105=7.4, MAC0329=8.1),
        *_passed("2024.2", program=2, MAC0216=8.5, MAC0239=6.6, MAC0323=7.9),
        *_passed("2025.1", program=2, MAC0209=7.0, MAC0210=6.2, MAC0102=10.0),
        *_passed("2025.2", program=2, MAC0338=5.9, MAC0316=8.3),
        *_term("2026.1", "enrolled", "MAC0350", "MAC0422", "MAC0425", program=2),
    ],
)

# Withdrew from a whole semester, was away for a year, came back and is active.
RETURNED = Student(
    99000005,
    "Tânia Trancou e Voltou",
    "2022-01-28",
    [
        *_passed("2022.1", MAC0101=6.5, MAC0110=7.8, MAC0329=5.7, MAT2453=5.1),
        *_term("2022.2", "withdrawn", "MAC0121", "MAC0216", "MAT2454", "MAT0112"),
        *_passed("2024.1", MAT0112=6.3, MAC0105=7.1, MAC0121=8.2),
        *_passed("2024.2", MAC0216=7.6, MAT2454=5.4, MAE0119=6.0),
        *_passed("2025.1", MAC0323=6.9, MAT0122=5.8, MAC0102=9.5),
        *_passed("2025.2", MAC0239=7.3, MAC0338=5.2),
        *_term("2025.2", "withdrawn", "MAC0316"),
        *_term("2026.1", "enrolled", "MAC0316", "MAC0209", "MAC0210"),
    ],
)

VETERAN_NUMBER, VETERAN_NAME = 99000001, "Kiwi Colcheia"
TEACHERS = ((99000101, "Dora Docente"), (99000102, "Pedro Professor"))
SCHEDULES = ((1, "seg", "08:00", "09:40"), (2, "qua", "10:00", "11:40"))


def students(veteran: dict[str, Any]) -> list[Student]:
    history = [Entry(*entry) for entry in veteran["history"]]
    first = Student(VETERAN_NUMBER, VETERAN_NAME, veteran["started"], history)
    return [first, FRESHMAN, REPEATER, TRANSFERRED, RETURNED]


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


def people_rows(
    veteran: dict[str, Any], versions: dict[str, int]
) -> dict[str, list[dict[str, Any]]]:
    links, history = [], []
    classes: dict[tuple[str, str], dict[str, Any]] = {}
    for student in students(veteran):
        bcc = {"codcurgrd": BCC, "codhab": 0, "codclg": 45, "sglclg": "CG", "tiping": "Vestibular"}
        links.append(_link(student.number, student.name, "ALUNOGR", student.started, **bcc))
        used: set[tuple[int, str, str]] = set()
        for entry in student.history:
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
