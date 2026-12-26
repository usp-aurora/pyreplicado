"""
Integration tests against the live Replicado MSSQL database.

These tests are skipped automatically when PYREPLICADO_DATABASE_URL is not
set or the server is unreachable.  Run them explicitly on a machine with DB
access:

    pytest -m integration
    pytest tests/integration/
"""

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
    text,
)


@pytest.mark.integration
class TestRealConnection:
    @pytest.mark.parametrize("model", all_models, ids=lambda m: m.__tablename__)
    def test_table_has_rows(self, real_client: Client, model: type) -> None:
        with real_client.session() as s:
            rows = s.scalars(select(model).limit(1)).all()
        assert len(rows) > 0, f"{model.__tablename__} returned no rows from live DB"


@pytest.mark.integration
class TestRealReadOnly:
    def test_insert_raises(self, real_client: Client) -> None:
        insert_sql = (
            "INSERT INTO COLEGIADO (codclg, sglclg, tipclg, nomclg)"
            " VALUES (9999, 'TST ', 'Conselho            ', 'Test')"
        )
        with (
            pytest.raises(PermissionError, match="read-only"),
            real_client.session() as s,
        ):
            s.execute(text(insert_sql))

    def test_update_raises(self, real_client: Client) -> None:
        with (
            pytest.raises(PermissionError, match="read-only"),
            real_client.session() as s,
        ):
            s.execute(text("UPDATE COLEGIADO SET nomclg = 'X' WHERE 1 = 0"))

    def test_delete_raises(self, real_client: Client) -> None:
        with (
            pytest.raises(PermissionError, match="read-only"),
            real_client.session() as s,
        ):
            s.execute(text("DELETE FROM COLEGIADO WHERE 1 = 0"))


@pytest.mark.integration
class TestRealJoins:
    def test_curriculogr_joined_to_habilitacaogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(CURRICULOGR, HABILITACAOGR)
                .join(
                    HABILITACAOGR,
                    (HABILITACAOGR.codcur == CURRICULOGR.codcur)
                    & (HABILITACAOGR.codhab == CURRICULOGR.codhab),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_cursogr_joined_to_colegiado(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(CURSOGR, COLEGIADO)
                .join(
                    COLEGIADO,
                    (COLEGIADO.codclg == CURSOGR.codclg) & (COLEGIADO.sglclg == CURSOGR.sglclg),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_cursogr_joined_to_habilitacaogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(CURSOGR, HABILITACAOGR)
                .join(HABILITACAOGR, HABILITACAOGR.codcur == CURSOGR.codcur)
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_gradecurricular_joined_to_curriculogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(GRADECURRICULAR, CURRICULOGR)
                .join(CURRICULOGR, CURRICULOGR.codcrl == GRADECURRICULAR.codcrl)
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_gradecurricular_joined_to_disciplinagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(GRADECURRICULAR, DISCIPLINAGR)
                .join(
                    DISCIPLINAGR,
                    (DISCIPLINAGR.coddis == GRADECURRICULAR.coddis)
                    & (DISCIPLINAGR.verdis == GRADECURRICULAR.verdis),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0
        for grade, dis in rows:
            assert dis.coddis == grade.coddis

    def test_histescolargr_joined_to_turmagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(HISTESCOLARGR, TURMAGR)
                .join(
                    TURMAGR,
                    (TURMAGR.coddis == HISTESCOLARGR.coddis)
                    & (TURMAGR.verdis == HISTESCOLARGR.verdis)
                    & (TURMAGR.codtur == HISTESCOLARGR.codtur),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_histescolargr_student_in_vinculopessoausp(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(HISTESCOLARGR)
                .join(VINCULOPESSOAUSP, VINCULOPESSOAUSP.codpes == HISTESCOLARGR.codpes)
                .limit(5)
            )
            rows = s.scalars(stmt).all()
        assert len(rows) > 0

    def test_ministrante_joined_to_periodohorario(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(MINISTRANTE, PERIODOHORARIO)
                .join(PERIODOHORARIO, PERIODOHORARIO.codperhor == MINISTRANTE.codperhor)
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_ministrante_joined_to_turmagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(MINISTRANTE, TURMAGR)
                .join(
                    TURMAGR,
                    (TURMAGR.coddis == MINISTRANTE.coddis)
                    & (TURMAGR.verdis == MINISTRANTE.verdis)
                    & (TURMAGR.codtur == MINISTRANTE.codtur),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_ministrante_joined_to_vinculopessoausp(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(MINISTRANTE)
                .join(VINCULOPESSOAUSP, VINCULOPESSOAUSP.codpes == MINISTRANTE.codpes)
                .limit(5)
            )
            rows = s.scalars(stmt).all()
        assert len(rows) > 0

    def test_requisitogr_joined_to_disciplinagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(REQUISITOGR, DISCIPLINAGR)
                .join(
                    DISCIPLINAGR,
                    (DISCIPLINAGR.coddis == REQUISITOGR.coddis)
                    & (DISCIPLINAGR.verdis == REQUISITOGR.verdis),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_requisitogr_joined_to_habilitacaogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(REQUISITOGR, HABILITACAOGR)
                .join(
                    HABILITACAOGR,
                    (HABILITACAOGR.codcur == REQUISITOGR.codcur)
                    & (HABILITACAOGR.codhab == REQUISITOGR.codhab),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_requisitogr_req_joined_to_disciplinagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            dis_req = DISCIPLINAGR.__table__.alias("dis_req")
            stmt = (
                select(REQUISITOGR)
                .join(
                    dis_req,
                    (dis_req.c.coddis == REQUISITOGR.coddisreq)
                    & (dis_req.c.verdis == REQUISITOGR.verdisreq),
                )
                .limit(5)
            )
            rows = s.scalars(stmt).all()
        assert len(rows) > 0

    def test_turmagr_joined_to_disciplinagr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(TURMAGR, DISCIPLINAGR)
                .join(
                    DISCIPLINAGR,
                    (DISCIPLINAGR.coddis == TURMAGR.coddis)
                    & (DISCIPLINAGR.verdis == TURMAGR.verdis),
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_vinculopessoausp_joined_to_cursogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(VINCULOPESSOAUSP, CURSOGR)
                .join(CURSOGR, CURSOGR.codcur == VINCULOPESSOAUSP.codcurgrd)
                .where(VINCULOPESSOAUSP.codcurgrd.is_not(None))
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0

    def test_vinculopessoausp_joined_to_habilitacaogr(self, real_client: Client) -> None:
        with real_client.session() as s:
            stmt = (
                select(VINCULOPESSOAUSP, HABILITACAOGR)
                .join(
                    HABILITACAOGR,
                    (HABILITACAOGR.codcur == VINCULOPESSOAUSP.codcurgrd)
                    & (HABILITACAOGR.codhab == VINCULOPESSOAUSP.codhab),
                )
                .where(
                    VINCULOPESSOAUSP.codcurgrd.is_not(None) & VINCULOPESSOAUSP.codhab.is_not(None)
                )
                .limit(5)
            )
            rows = s.execute(stmt).all()
        assert len(rows) > 0
