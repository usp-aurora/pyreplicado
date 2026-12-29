from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from unittest.mock import patch

import pytest

from pyreplicado import (
    CURSOGR,
    HISTESCOLARGR,
    PERIODOHORARIO,
    REQUISITOGR,
    Client,
    create_engine,
    select,
    text,
)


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
                return len(session.scalars(select(REQUISITOGR)).all())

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


class TestSampleUpdates:
    NINA = 99000008

    def _outcomes(self, client: Client) -> dict[tuple[str, str], str]:
        query = select(HISTESCOLARGR).where(HISTESCOLARGR.codpes == self.NINA)
        with client.session() as session:
            return {
                (r.coddis.strip(), r.codtur[:5]): f"{r.stamtr}{(r.rstfim or '').strip()}"
                for r in session.scalars(query)
            }

    def test_a_history_moves_forward_and_back(self) -> None:
        with closing(Client(mode="fake")) as client:
            start = self._outcomes(client)
            client.show_sample_updates(self.NINA, 1)
            graded = self._outcomes(client)
            client.show_sample_updates(self.NINA, 4)
            end = self._outcomes(client)
            client.show_sample_updates(self.NINA, 0)
            assert self._outcomes(client) == start

        assert start["MAC0209", "20261"] == "M" and graded["MAC0209", "20261"] == "MA"
        assert graded["MAT2454", "20261"] == end["MAT2454", "20261"] == "MRN"
        assert end["MAT2454", "20262"] == "MA" and end["MAC0350", "20262"] == "ET"
        assert graded.keys() == start.keys() < end.keys()

    def test_other_students_and_clients_do_not_change(self, client: Client) -> None:
        def others(c: Client) -> int:
            with c.session() as s:
                query = select(HISTESCOLARGR).where(HISTESCOLARGR.codpes != self.NINA)
                return len(s.scalars(query).all())

        with closing(Client(mode="fake")) as moved:
            moved.show_sample_updates(self.NINA, 2)
            assert others(moved) == others(client)
            assert self._outcomes(moved) != self._outcomes(client)

    def test_sessions_stay_read_only(self) -> None:
        with closing(Client(mode="fake")) as client:
            client.show_sample_updates(self.NINA, 1)
            with pytest.raises(PermissionError), client.session() as session:
                session.execute(text("DELETE FROM HISTESCOLARGR"))

    def test_refuses_what_the_sample_does_not_have(self, client: Client) -> None:
        with pytest.raises(ValueError, match="has 4 updates, not 5"):
            client.show_sample_updates(self.NINA, 5)
        with pytest.raises(ValueError, match="not a student"):
            client.show_sample_updates(1, 1)

    def test_says_what_each_update_does(self, client: Client) -> None:
        assert len(client.sample_updates(self.NINA)) == 4
        assert client.sample_updates(99000001) == client.sample_updates(1) == []
        with closing(_real()) as real:
            assert real.sample_updates(self.NINA) == []

    def test_only_the_sample_can_change(self) -> None:
        for client in (Client(mode="fake", rows=[]), _real()):
            with closing(client), pytest.raises(RuntimeError, match="fake mode"):
                client.show_sample_updates(self.NINA, 1)


def _real() -> Client:
    """A real-mode client that never reaches a network."""
    engine = create_engine("sqlite://")
    with (
        patch("pyreplicado.client.create_engine", return_value=engine),
        pytest.warns(UserWarning),
    ):
        return Client(mode="real", database_url="mssql+pyodbc://nowhere")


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
