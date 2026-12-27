from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from pyreplicado import CURSOGR, DISCIPLINAGR, PERIODOHORARIO, Client, select, text


class TestFakeMode:
    def test_client_initialises_without_credentials(self) -> None:
        client = Client()
        client.close()

    def test_session_returns_seeded_rows(self, client: Client) -> None:
        with client.session() as session:
            rows = session.scalars(select(CURSOGR)).all()
        assert len(rows) > 0

    def test_fake_data_is_reproducible(self) -> None:
        c1, c2 = Client(), Client()
        try:
            with c1.session() as s1, c2.session() as s2:
                names1 = [r.nomcur for r in s1.scalars(select(CURSOGR)).all()]
                names2 = [r.nomcur for r in s2.scalars(select(CURSOGR)).all()]
            assert names1 == names2
        finally:
            c1.close()
            c2.close()

    def test_every_thread_sees_the_same_data(self, client: Client) -> None:
        """A web server answers each request in some thread of a pool."""

        def count(_: int) -> int:
            with client.session() as session:
                return len(session.scalars(select(DISCIPLINAGR)).all())

        with ThreadPoolExecutor(8) as pool:
            counts = set(pool.map(count, range(200)))
        assert len(counts) == 1 and counts != {0}

    def test_rows_replace_the_sample(self) -> None:
        row = PERIODOHORARIO(codperhor=7, horent="08:00", horsai="09:40")
        client = Client(mode="fake", rows=[row])
        try:
            with client.session() as session:
                assert [p.codperhor for p in session.scalars(select(PERIODOHORARIO))] == [7]
                assert session.scalars(select(CURSOGR)).all() == []
        finally:
            client.close()


class TestSession:
    def test_filter_returns_subset(self, client: Client) -> None:
        with client.session() as session:
            all_rows = session.scalars(select(CURSOGR)).all()
        assert len(all_rows) > 0, "expected seeded rows in CURSOGR"
        target = all_rows[0].codcur
        with client.session() as session:
            filtered = session.scalars(select(CURSOGR).where(CURSOGR.codcur == target)).all()
        assert len(filtered) > 0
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
