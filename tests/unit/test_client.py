from __future__ import annotations

import pytest
from sqlalchemy import select, text

from pyreplicado import Client, CursoGrRow


class TestFakeMode:
    def test_client_initialises_without_credentials(self) -> None:
        client = Client()
        assert client is not None

    def test_session_returns_seeded_rows(self, client: Client) -> None:
        with client.session() as session:
            rows = session.scalars(select(CursoGrRow)).all()
        assert len(rows) > 0

    def test_fake_data_is_reproducible(self) -> None:
        c1, c2 = Client(), Client()
        with c1.session() as s1, c2.session() as s2:
            names1 = [r.nomcur for r in s1.scalars(select(CursoGrRow)).all()]
            names2 = [r.nomcur for r in s2.scalars(select(CursoGrRow)).all()]
        assert names1 == names2


class TestSession:
    def test_filter_returns_subset(self, client: Client) -> None:
        with client.session() as session:
            all_rows = session.scalars(select(CursoGrRow)).all()
            if all_rows:
                target = all_rows[0].codcur
                filtered = session.scalars(
                    select(CursoGrRow).where(CursoGrRow.codcur == target)
                ).all()
                assert all(r.codcur == target for r in filtered)

    def test_session_closes_after_context(self, client: Client) -> None:
        with client.session() as session:
            pass
        assert not session.in_transaction()


class TestReadOnlyEnforcement:
    def test_insert_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"), client.session() as session:
            session.execute(text("INSERT INTO CURSOGR VALUES ('X','Y','Z',1)"))

    def test_update_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"), client.session() as session:
            session.execute(text("UPDATE CURSOGR SET nomcur = 'X'"))

    def test_delete_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"), client.session() as session:
            session.execute(text("DELETE FROM CURSOGR"))


class TestIterate:
    def test_iterate_yields_all_rows(self, client: Client) -> None:
        all_rows = [row for batch in client.iterate(select(CursoGrRow)) for row in batch]
        assert len(all_rows) > 0

    def test_iterate_respects_chunk_size(self, client: Client) -> None:
        batches = list(client.iterate(select(CursoGrRow), chunk_size=3))
        assert all(len(b) <= 3 for b in batches)

    def test_iterate_applies_filter(self, client: Client) -> None:
        with client.session() as session:
            sample = session.scalars(select(CursoGrRow)).first()
        if sample:
            results = [
                row
                for batch in client.iterate(
                    select(CursoGrRow).where(CursoGrRow.codcur == sample.codcur)
                )
                for row in batch
            ]
            assert all(r.codcur == sample.codcur for r in results)
