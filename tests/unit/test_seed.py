"""The sample fills every table, its references hold, and nobody real is in it."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path

from pydantic import ValidationError
import pytest

from pyreplicado import (
    COLEGIADO,
    CURRICULOGR,
    CURSOGR,
    DISCIPLINAGR,
    GRADECURRICULAR,
    HABILITACAOGR,
    HISTESCOLARGR,
    MINISTRANTE,
    PERIODOHORARIO,
    REQUISITOGR,
    TURMAGR,
    VINCULOPESSOAUSP,
    Client,
    all_models,
    select,
)
from pyreplicado.sample import sample_rows
from pyreplicado.sample.student import OUTCOMES, Entry, Student, as_json, real_students
from pyreplicado.sample.students import BCC, INVENTED, MATHEMATICS, NO_CLASS, people_rows


class TestAllTablesSeeded:
    @pytest.mark.parametrize("model", all_models, ids=lambda m: m.__tablename__)
    def test_table_has_rows(self, client: Client, model: type) -> None:
        with client.session() as s:
            rows = s.scalars(select(model)).all()
        assert len(rows) > 0


class TestFKConsistency:
    def test_curriculogr_hab_in_habilitacaogr(self, client: Client) -> None:
        with client.session() as s:
            hab_keys = {(r.codcur, r.codhab) for r in s.scalars(select(HABILITACAOGR)).all()}
            for c in s.scalars(select(CURRICULOGR)).all():
                assert (c.codcur, c.codhab) in hab_keys, (
                    f"CURRICULOGR.codcrl={c.codcrl!r} references unknown"
                    f" hab ({c.codcur},{c.codhab})"
                )

    def test_cursogr_codclg_in_colegiado(self, client: Client) -> None:
        with client.session() as s:
            clg_keys = {(r.codclg, r.sglclg) for r in s.scalars(select(COLEGIADO)).all()}
            for c in s.scalars(select(CURSOGR)).all():
                assert (c.codclg, c.sglclg) in clg_keys, (
                    f"CURSOGR.codcur={c.codcur} has unknown colegiado ({c.codclg}, {c.sglclg!r})"
                )

    def test_gradecurricular_codcrl_in_curriculogr(self, client: Client) -> None:
        with client.session() as s:
            crl_ids = {r.codcrl for r in s.scalars(select(CURRICULOGR)).all()}
            for g in s.scalars(select(GRADECURRICULAR)).all():
                assert g.codcrl in crl_ids, (
                    f"GRADECURRICULAR references unknown codcrl={g.codcrl!r}"
                )

    def test_gradecurricular_discipline_in_disciplinagr(self, client: Client) -> None:
        with client.session() as s:
            dis_keys = {(r.coddis, r.verdis) for r in s.scalars(select(DISCIPLINAGR)).all()}
            for g in s.scalars(select(GRADECURRICULAR)).all():
                assert (
                    g.coddis,
                    g.verdis,
                ) in dis_keys, (
                    f"GRADECURRICULAR references unknown discipline ({g.coddis!r}, {g.verdis})"
                )

    def test_habilitacaogr_codcur_in_cursogr(self, client: Client) -> None:
        with client.session() as s:
            cur_ids = {r.codcur for r in s.scalars(select(CURSOGR)).all()}
            for h in s.scalars(select(HABILITACAOGR)).all():
                assert h.codcur in cur_ids, (
                    f"HABILITACAOGR({h.codcur},{h.codhab}) references unknown codcur={h.codcur}"
                )

    def test_histescolargr_codpes_in_vinculopessoausp(self, client: Client) -> None:
        with client.session() as s:
            pes_ids = {r.codpes for r in s.scalars(select(VINCULOPESSOAUSP)).all()}
            for h in s.scalars(select(HISTESCOLARGR)).all():
                assert h.codpes in pes_ids, (
                    f"HISTESCOLARGR.codpes={h.codpes} not found in VINCULOPESSOAUSP"
                )

    def test_histescolargr_turma_in_turmagr(self, client: Client) -> None:
        with client.session() as s:
            turma_keys = {(r.coddis, r.verdis, r.codtur) for r in s.scalars(select(TURMAGR)).all()}
            for h in s.scalars(select(HISTESCOLARGR)).all():
                if h.codtur.strip() == NO_CLASS:
                    continue
                assert (
                    h.coddis,
                    h.verdis,
                    h.codtur,
                ) in turma_keys, f"HISTESCOLARGR.codpes={h.codpes} references unknown turma"

    def test_ministrante_codperhor_in_periodohorario(self, client: Client) -> None:
        with client.session() as s:
            perhor_ids = {r.codperhor for r in s.scalars(select(PERIODOHORARIO)).all()}
            for m in s.scalars(select(MINISTRANTE)).all():
                assert m.codperhor in perhor_ids, (
                    f"MINISTRANTE.codpes={m.codpes} references unknown codperhor={m.codperhor}"
                )

    def test_ministrante_codpes_in_vinculopessoausp(self, client: Client) -> None:
        with client.session() as s:
            pes_ids = {r.codpes for r in s.scalars(select(VINCULOPESSOAUSP)).all()}
            for m in s.scalars(select(MINISTRANTE)).all():
                assert m.codpes in pes_ids, (
                    f"MINISTRANTE.codpes={m.codpes} not found in VINCULOPESSOAUSP"
                )

    def test_ministrante_turma_in_turmagr(self, client: Client) -> None:
        with client.session() as s:
            turma_keys = {(r.coddis, r.verdis, r.codtur) for r in s.scalars(select(TURMAGR)).all()}
            for m in s.scalars(select(MINISTRANTE)).all():
                assert (
                    m.coddis,
                    m.verdis,
                    m.codtur,
                ) in turma_keys, f"MINISTRANTE.codpes={m.codpes} references unknown turma"

    def test_requisitogr_coddis_in_disciplinagr(self, client: Client) -> None:
        with client.session() as s:
            dis_keys = {(r.coddis, r.verdis) for r in s.scalars(select(DISCIPLINAGR)).all()}
            for r in s.scalars(select(REQUISITOGR)).all():
                assert (
                    r.coddis,
                    r.verdis,
                ) in dis_keys, (
                    f"REQUISITOGR discipline ({r.coddis!r}, {r.verdis}) not in DISCIPLINAGR"
                )

    def test_requisitogr_coddisreq_in_disciplinagr(self, client: Client) -> None:
        with client.session() as s:
            dis_keys = {(r.coddis, r.verdis) for r in s.scalars(select(DISCIPLINAGR)).all()}
            for r in s.scalars(select(REQUISITOGR)).all():
                assert (
                    r.coddisreq,
                    r.verdisreq,
                ) in dis_keys, (
                    f"REQUISITOGR req discipline ({r.coddisreq!r}, {r.verdisreq})"
                    " not in DISCIPLINAGR"
                )

    def test_requisitogr_hab_in_habilitacaogr(self, client: Client) -> None:
        with client.session() as s:
            hab_keys = {(r.codcur, r.codhab) for r in s.scalars(select(HABILITACAOGR)).all()}
            for r in s.scalars(select(REQUISITOGR)).all():
                assert (
                    r.codcur,
                    r.codhab,
                ) in hab_keys, f"REQUISITOGR references unknown hab ({r.codcur},{r.codhab})"

    def test_turmagr_discipline_in_disciplinagr(self, client: Client) -> None:
        with client.session() as s:
            dis_keys = {(r.coddis, r.verdis) for r in s.scalars(select(DISCIPLINAGR)).all()}
            for t in s.scalars(select(TURMAGR)).all():
                assert (
                    t.coddis,
                    t.verdis,
                ) in dis_keys, f"TURMAGR references unknown discipline ({t.coddis!r}, {t.verdis})"

    def test_vinculopessoausp_codcurgrd_in_cursogr(self, client: Client) -> None:
        with client.session() as s:
            cur_ids = {r.codcur for r in s.scalars(select(CURSOGR)).all()}
            for v in s.scalars(select(VINCULOPESSOAUSP)).all():
                if v.codcurgrd is not None:
                    assert v.codcurgrd in cur_ids, (
                        f"VINCULOPESSOAUSP.codpes={v.codpes} has unknown codcurgrd={v.codcurgrd}"
                    )

    def test_vinculopessoausp_hab_in_habilitacaogr(self, client: Client) -> None:
        with client.session() as s:
            hab_keys = {(r.codcur, r.codhab) for r in s.scalars(select(HABILITACAOGR)).all()}
            for v in s.scalars(select(VINCULOPESSOAUSP)).all():
                if v.codcurgrd is not None and v.codhab is not None:
                    assert (v.codcurgrd, v.codhab) in hab_keys, (
                        f"VINCULOPESSOAUSP.codpes={v.codpes} has unknown"
                        f" hab ({v.codcurgrd},{v.codhab})"
                    )


class TestSample:
    def _history(self, client: Client, codpes: int) -> list[HISTESCOLARGR]:
        with client.session() as s:
            return list(s.scalars(select(HISTESCOLARGR).where(HISTESCOLARGR.codpes == codpes)))

    def _outcomes(self, client: Client, codpes: int) -> Counter[tuple[str, str | None]]:
        rows = self._history(client, codpes)
        return Counter((r.stamtr, r.rstfim and r.rstfim.strip()) for r in rows)

    def test_people_are_invented(self, client: Client) -> None:
        with client.session() as s:
            assert all(99000000 < v.codpes < 99001000 for v in s.scalars(select(VINCULOPESSOAUSP)))

    def test_the_catalog_never_says_who_edited_a_row(self) -> None:
        path = Path(__file__).parents[2] / "src/pyreplicado/sample/catalog.json"
        for content in json.loads(path.read_text(encoding="utf-8")).values():
            assert not [column for column in content["columns"] if column.startswith("codpes")]

    def test_every_student_is_active_in_the_bcc(self, client: Client) -> None:
        with client.session() as s:
            query = select(VINCULOPESSOAUSP).where(VINCULOPESSOAUSP.tipvin.like("ALUNOGR%"))
            links = s.scalars(query).all()
        assert [(v.codcurgrd, v.sitatl) for v in links] == [(BCC, "A")] * len(
            [*real_students(), *INVENTED]
        )

    def test_kiwi_has_an_enrollment_without_a_class(self, client: Client) -> None:
        rows = self._history(client, 99000001)
        assert any(r.stamtr == "M" and not r.rstfim and r.codtur.strip() == "0" for r in rows)

    def test_the_repeater_fails_and_passes_the_same_subject(self, client: Client) -> None:
        rows = [r for r in self._history(client, 99000003) if r.coddis == "MAT2453"]
        assert [(r.rstfim or "").strip() for r in rows] == ["RN", "RN", "A"]
        assert self._outcomes(client, 99000003)["M", "RA"] > 0

    def test_the_transferred_student_has_two_programmes(self, client: Client) -> None:
        rows = self._history(client, 99000004)
        assert {r.codpgm for r in rows} == {1, 2}
        credited = [r for r in rows if (r.rstfim or "").strip() == "D"]
        assert len(credited) == 8 and {r.codpgm for r in credited} == {2}

    def test_the_returned_student_was_away_for_a_year(self, client: Client) -> None:
        rows = self._history(client, 99000005)
        assert self._outcomes(client, 99000005)["E", "T"] == 5
        assert not [r for r in rows if r.codtur.startswith("2023")]

    def test_both_courses_have_a_curriculum_with_requirements(self, client: Client) -> None:
        with client.session() as s:
            assert {c.codcur for c in s.scalars(select(CURRICULOGR))} == {BCC, MATHEMATICS}
            assert {r.codcur for r in s.scalars(select(REQUISITOGR))} == {BCC, MATHEMATICS}


def _terms(student: Student) -> dict[str, list[Entry]]:
    terms = defaultdict(list)
    for entry in student.history:
        if entry.term:
            terms[entry.term].append(entry)
    return dict(sorted(terms.items()))


class TestInventedStudents:
    def test_credits_per_semester_vary_as_in_the_bcc(self) -> None:
        subjects = sample_rows()["DISCIPLINAGR"]
        credits = {d["coddis"]: d["creaul"] for d in subjects if d["dtaatvdis"]}
        average, heaviest = {}, {}
        for student in INVENTED:
            loads = [sum(credits[e.subject] for e in term) for term in _terms(student).values()]
            average[student.name], heaviest[student.name] = sum(loads) / len(loads), max(loads)
        assert average["Davi Devagar"] < 14 < 17 < average["Tadeu Transferido"]
        assert heaviest["Lia Ligeira"] == 32 == max(heaviest.values())

    @pytest.mark.parametrize("student", INVENTED, ids=lambda s: s.name)
    def test_requirements_of_the_bcc_were_met(self, student: Student) -> None:
        # Subject -> its alternatives, one per group; (subject, "CR") may be in the same term.
        groups: dict[str, dict[int, set[tuple[str, str]]]] = defaultdict(lambda: defaultdict(set))
        for r in sample_rows()["REQUISITOGR"]:
            if r["codcur"] == BCC:
                groups[r["coddis"]][r["numgrpreq"]].add((r["coddisreq"], r["tipreq"]))
        done = {e.subject for e in student.history if e.outcome == "transfer credit"}
        program = max(e.program for e in student.history)
        for term, entries in _terms(student).items():
            now = {e.subject for e in entries}
            for entry in entries:
                needed = groups.get(entry.subject)
                if needed and entry.program == program and entry.outcome != "removed":
                    assert any(
                        all(code in done or (kind == "CR" and code in now) for code, kind in group)
                        for group in needed.values()
                    ), f"{entry.subject} in {term}"
            done |= {e.subject for e in entries if e.outcome == "passed"}


class TestStudentFormat:
    def test_numbers_and_names_are_unique(self) -> None:
        everyone = [*real_students(), *INVENTED]
        assert len({s.number for s in everyone}) == len({s.name for s in everyone}) == len(everyone)

    def test_the_files_are_as_the_export_writes_them(self) -> None:
        folder = Path(__file__).parents[2] / "src/pyreplicado/sample/real_students"
        files = {path.read_text(encoding="utf-8") for path in folder.glob("*.json")}
        assert files == {as_json(student) for student in real_students()}

    def test_a_real_looking_number_is_refused(self) -> None:
        with pytest.raises(ValidationError, match="greater than 99000000"):
            Student(12345678, "Someone", "A case", "2024-01-01", [])

    def test_an_unknown_outcome_is_refused(self) -> None:
        with pytest.raises(ValidationError, match="Input should be 'passed'"):
            Entry("MAC0110", "2024.1", "exploded")  # type: ignore[arg-type]

    def test_every_outcome_is_stored_differently(self) -> None:
        assert len(set(OUTCOMES.values())) == len(OUTCOMES)

    def test_a_subject_missing_from_the_catalog_says_what_to_do(self) -> None:
        student = Student(99000050, "X", "A case", "2024-01-01", [Entry("MAC0110", None, "passed")])
        with pytest.raises(ValueError, match=r"MAC0110 .*export_sample"):
            people_rows([student], versions={})
