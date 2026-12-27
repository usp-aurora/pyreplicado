"""The invented students, and the rows of everyone in the sample.

How each situation is stored was taken from counts over many students, never
from the record of one of them. The sample stops in the first semester of 2026.

The loads follow the BCC too (lecture credits; counts of December 2026). The median
is 24 to 26 in the first year and 15 to 18 from the fifth semester on. Of those
who finished, who took 12 to 16 needed 12.6 semesters on average, and who took 20
or more, 8.9. Only 5% ever took 32 or more in one semester.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pyreplicado.sample.student import OUTCOMES, Entry, Student

if TYPE_CHECKING:
    from collections.abc import Iterable

    from pyreplicado.sample.student import Outcome

BCC, MATHEMATICS = 45052, 45031

NO_CLASS = "0"  # the class code of transfer credits, exchanges and requests


def _term(term: str | None, outcome: Outcome, *subjects: str, program: int = 1) -> list[Entry]:
    return [Entry(subject, term, outcome, program=program) for subject in subjects]


def _passed(term: str, program: int = 1, **grades: float) -> list[Entry]:
    return [Entry(code, term, "passed", grade, program) for code, grade in grades.items()]


FRESHMAN = Student(
    99000002,
    "Caio Calouro",
    "First semester in progress",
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
    "Failed by grade and by absence, repeated subjects, an enrollment that was removed",
    "2024-01-26",
    [
        *_passed("2024.1", MAC0101=7.5, MAC0329=6.0, MAC0105=5.0),
        Entry("MAC0110", "2024.1", "failed", 3.2),
        Entry("MAT2453", "2024.1", "failed", 2.1),
        Entry("MAT0112", "2024.1", "failed by absence", 0.0),
        *_passed("2024.2", MAC0110=6.8, MAE0119=5.5),
        Entry("MAT2453", "2024.2", "failed", 4.4),
        *_term("2024.2", "removed", "MAC0121"),
        *_passed("2025.1", MAT2453=5.0, MAT0112=6.1, MAC0121=7.0, MAC0216=6.4),
        *_passed("2025.2", MAC0239=5.3, MAC0209=7.2, MAC0327=6.0),
        Entry("MAT2454", "2025.2", "failed", 3.9),
        Entry("MAC0323", "2025.2", "failed by absence", 1.0),
        *_term("2026.1", "enrolled", "MAC0323", "MAT2454", "MAT0122", "MAC0102", "MAC0350"),
    ],
)

# Two years of mathematics, then the BCC with what could be credited.
TRANSFERRED = Student(
    99000004,
    "Tadeu Transferido",
    "Came from mathematics: two programs and eight transfer credits",
    "2024-01-26",
    [
        *_passed("2022.1", MAT0112=8.0, MAT2453=7.2, MAC0110=9.1, MAT0101=8.4, MAE0121=7.0),
        *_passed("2022.2", MAT0122=6.7, MAT2454=6.9, MAE0119=7.7, MAT0164=6.0),
        *_passed("2023.1", MAC0121=8.8, MAT0205=5.6, MAT0222=5.1),
        Entry("MAT0236", "2023.1", "failed", 4.0),
        *_passed("2023.2", MAT0236=5.8, MAT0226=6.3, MAT0265=5.0),
        *_term(None, "transfer credit", "MAT0112", "MAT2453", "MAC0110", program=2),
        *_term(None, "transfer credit", "MAT0122", "MAT2454", "MAE0119", program=2),
        *_term(None, "transfer credit", "MAT0236", "MAC0121", program=2),
        *_passed("2024.1", program=2, MAC0101=9.0, MAC0105=7.4, MAC0329=8.1),
        *_passed("2024.1", program=2, MAC0102=10.0, MAC0216=8.5, MAC0323=7.9),
        *_passed("2024.2", program=2, MAC0239=6.6, MAC0209=7.0, MAC0210=6.2),
        *_passed("2024.2", program=2, MAC0338=5.9, MAC0350=8.7),
        *_passed("2025.1", program=2, MAC0316=8.3, MAC0422=7.5, MAC0327=9.2),
        *_passed("2025.1", program=2, MAE0228=6.8, MAC0344=7.1),
        *_passed("2025.2", program=2, MAC0425=8.0, MAC0332=9.0, MAC0352=7.3, MAC0328=6.5),
        *_term("2026.1", "enrolled", "MAC0426", "MAC0470", "MAC0460", "MAC0414", program=2),
    ],
)

# Withdrew from a whole semester, was away for a year, came back and is active.
RETURNED = Student(
    99000005,
    "Tânia Trancou e Voltou",
    "Withdrew from a semester, was away for a year, is active again",
    "2022-01-28",
    [
        *_passed("2022.1", MAC0101=6.5, MAC0105=7.1, MAC0110=7.8, MAC0329=5.7, MAT2453=5.1),
        *_term("2022.2", "withdrawn", "MAC0121", "MAC0216", "MAT2454", "MAT0112"),
        *_passed("2024.1", MAT0112=6.3, MAC0121=8.2, MAT2454=5.4, MAC0216=7.6, MAC0239=7.3),
        *_passed("2024.2", MAC0323=6.9, MAE0119=6.0, MAT0122=5.8, MAC0102=9.5, MAC0209=8.0),
        *_passed("2025.1", MAC0350=8.8, MAC0210=5.9, MAT0236=5.0, MAC0338=5.2, MAC0327=7.7),
        *_passed("2025.2", MAC0422=7.0, MAE0228=6.1, MAC0344=8.3),
        *_term("2025.2", "withdrawn", "MAC0316"),
        *_term("2026.1", "enrolled", "MAC0316", "MAC0425", "MAC0332", "MAC0444"),
    ],
)

# About 30 credits a semester; few do it, and almost nobody ends before the eighth.
FAST = Student(
    99000006,
    "Lia Ligeira",
    "Up to 32 credits a semester: almost done in the seventh",
    "2023-01-27",
    [
        *_passed("2023.1", MAC0101=10.0, MAC0105=9.3, MAC0110=10.0, MAC0329=9.0),
        *_passed("2023.1", MAT0112=8.8, MAT2453=8.5),
        *_passed("2023.2", MAC0121=9.6, MAC0216=9.4, MAC0239=8.7, MAE0119=8.2),
        *_passed("2023.2", MAT0122=7.9, MAT2454=8.1),
        Entry("0440620", "2023.2", "passed", 9.0),
        *_passed("2024.1", MAC0102=10.0, MAC0209=9.1, MAC0210=7.8, MAC0323=8.9),
        *_passed("2024.1", MAT0236=6.7, MAC0327=9.5, MAE0228=7.4, MAC0337=9.8),
        *_passed("2024.2", MAC0350=9.2, MAC0338=8.0, MAC0344=8.6, MAC0328=9.0),
        *_passed("2024.2", MAC0414=7.1, MAC0444=8.4, MAC0460=8.8, MAC0315=6.9),
        *_passed("2025.1", MAC0316=8.5, MAC0422=8.3, MAC0425=9.4, MAC0332=9.7),
        *_passed("2025.1", MAC0352=8.1, MAC0470=10.0, MAC0325=7.6),
        *_passed("2025.2", MAC0426=8.9, MAC0420=7.7, MAC0331=8.2, MAC0459=9.3),
        *_passed("2025.2", MAC0467=9.9, MAC0214=10.0),
        *_term("2026.1", "enrolled", "MAC0499", "FLC0474", "MAC0446"),
    ],
)

# About 12 credits a semester, the minimum: takes some twelve semesters or more.
SLOW = Student(
    99000007,
    "Davi Devagar",
    "12 credits a semester: in the eleventh, with subjects still to take",
    "2021-01-27",
    [
        *_passed("2021.1", MAC0101=6.0, MAC0110=5.2, MAC0329=6.6, MAT0112=5.0),
        Entry("MAC0105", "2021.1", "failed", 3.8),
        Entry("MAT2453", "2021.1", "failed", 2.5),
        *_passed("2021.2", MAC0121=6.1, MAC0105=5.9, MAC0239=7.0),
        *_passed("2022.1", MAT2453=5.3, MAC0216=7.4, MAC0102=9.0),
        *_passed("2022.2", MAT2454=5.0, MAT0122=5.5, MAC0209=8.1),
        *_passed("2023.1", MAC0323=6.4, MAE0119=5.8, MAC0335=9.5),
        *_passed("2023.2", MAC0350=8.0, MAC0210=5.1, MAT0236=5.4),
        *_passed("2024.1", MAC0316=7.2, MAC0338=5.0, MAE0228=6.0),
        *_passed("2024.2", MAC0422=6.7, MAC0327=7.5, MAC0344=7.8),
        *_passed("2025.1", MAC0425=8.2, MAC0332=8.6, MAC0328=6.3),
        *_passed("2025.2", MAC0352=7.1, MAC0426=7.7, MAC0444=6.9),
        *_term("2026.1", "enrolled", "MAC0470", "MAC0459", "MAC0414"),
    ],
)

INVENTED = (FRESHMAN, REPEATER, TRANSFERRED, RETURNED, FAST, SLOW)
TEACHERS = ((99000101, "Dora Docente"), (99000102, "Pedro Professor"))
SCHEDULES = ((1, "seg", "08:00", "09:40"), (2, "qua", "10:00", "11:40"))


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
    students: Iterable[Student], versions: dict[str, int]
) -> dict[str, list[dict[str, Any]]]:
    links, history = [], []
    classes: dict[tuple[str, str], dict[str, Any]] = {}
    for student in students:
        bcc = {"codcurgrd": BCC, "codhab": 0, "codclg": 45, "sglclg": "CG", "tiping": "Vestibular"}
        links.append(_link(student.number, student.name, "ALUNOGR", student.started, **bcc))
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
