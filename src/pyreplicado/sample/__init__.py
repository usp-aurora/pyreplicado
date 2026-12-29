"""The fake mode's data: one small, coherent piece of USP.

- `catalog.json`: real, public data (what JupiterWeb shows): the BCC and the
  mathematics course, their curricula, subjects and requirements, and every
  active subject of USP (with objectives and syllabus only for those of the IME,
  of the curricula and of the students).
  Written by `scripts/export_sample.py`; do not edit it.
- `students/`: one file per student, with their subjects, terms and grades. The
  names and the numbers are always invented; a real history needs consent.
- `student.py`: the format of those files.
- `rows.py`: turns all of it into rows of Replicado's tables.
"""
