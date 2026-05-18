"""Tests that seed_all populates every table and maintains FK consistency."""

from __future__ import annotations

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
