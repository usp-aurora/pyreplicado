from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, TypeVar

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from pyreplicado.config import Settings
from pyreplicado.schema import Base

if TYPE_CHECKING:
    from collections.abc import Generator

    from sqlalchemy.sql import Select

RowT = TypeVar("RowT", bound=DeclarativeBase)


class Client:
    """
    Entry point for the pyreplicado library.

    Behaviour is controlled entirely by PYREPLICADO_* environment variables.
    Consumer code is identical in all environments.

    Real mode  (PYREPLICADO_DATABASE_URL is set):
        Connects to the live Replicado database.

    Fake mode  (PYREPLICADO_MODE=fake):
        Creates an in-memory SQLite database seeded with realistic fake data.
        No credentials or network access required.

    Usage:
        client = Client()

        with client.session() as session:
            rows = session.scalars(select(CURSOGR)).all()

        for batch in client.iterate(select(TURMAGR), chunk_size=5000):
            sync_to_app_db(batch)
    """

    def __init__(self) -> None:
        settings = Settings()
        if settings.mode == "fake":
            self._engine = self._build_fake_engine(settings)
        else:
            self._engine = self._build_real_engine(settings)
        self._enforce_read_only()
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)

    def _build_real_engine(self, settings: Settings) -> Engine:
        return create_engine(
            settings.database_url.get_secret_value(),  # type: ignore[union-attr]
            pool_size=settings.pool_size,
            max_overflow=settings.max_overflow,
            echo=settings.sql_echo,
        )

    def _build_fake_engine(self, settings: Settings) -> Engine:
        from sqlalchemy.dialects.sqlite.base import SQLiteTypeCompiler

        from pyreplicado.factories import seed_all

        # MSSQL-specific types have no SQLite equivalent; teach the SQLite
        # compiler to render them as the closest generic type so create_all works.
        SQLiteTypeCompiler.visit_SMALLDATETIME = lambda self, type_, **kw: "DATETIME"  # type: ignore[attr-defined]
        SQLiteTypeCompiler.visit_TIMESTAMP = lambda self, type_, **kw: "BLOB"  # type: ignore[method-assign]
        SQLiteTypeCompiler.visit_TINYINT = lambda self, type_, **kw: "INTEGER"  # type: ignore[attr-defined]

        engine = create_engine("sqlite:///:memory:", echo=settings.sql_echo)

        @event.listens_for(engine, "connect")
        def _register_collations(dbapi_conn: object, _: object) -> None:
            import sqlite3

            if isinstance(dbapi_conn, sqlite3.Connection):
                dbapi_conn.create_collation("Latin1_General_CS_AS", lambda a, b: (a > b) - (a < b))

        Base.metadata.create_all(engine)
        seed_all(engine, rows_per_table=settings.fake_rows, seed=settings.fake_seed)
        return engine

    def _enforce_read_only(self) -> None:
        @event.listens_for(self._engine, "before_execute")
        def _block_writes(
            conn: object,
            clauseelement: object,
            multiparams: object,
            params: object,
            execution_options: object,
        ) -> None:
            sql = str(clauseelement).strip().upper()
            if any(
                sql.startswith(kw)
                for kw in ("INSERT", "UPDATE", "DELETE", "DROP", "TRUNCATE", "ALTER")
            ):
                raise PermissionError(
                    "pyreplicado is a read-only library. Write operations are not permitted."
                )

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """
        Context manager that yields an open SQLAlchemy Session.
        Closed automatically on exit regardless of exceptions.

        Usage:
            with client.session() as session:
                rows = session.scalars(select(CURSOGR)).all()
        """
        sess: Session = self._session_factory()
        try:
            yield sess
        finally:
            sess.close()

    def close(self) -> None:
        """
        Dispose the underlying SQLAlchemy Engine and release DB resources.

        Tests and consumers call this to ensure in-memory SQLite engines
        are torn down and do not produce ResourceWarning on teardown.
        """
        # dispose closes all connections and frees underlying resources
        self._engine.dispose()

    def iterate(
        self,
        select_statement: Select[tuple[RowT]],
        *,
        chunk_size: int = 1000,
    ) -> Generator[list[RowT], None, None]:
        """
        Memory-safe streaming iterator. Fetches rows in batches of `chunk_size`
        without loading the full result into memory.

        Usage:
            for batch in client.iterate(
                select(TURMAGR).where(TURMAGR.coddis == "ACH0021"),
                chunk_size=5000,
            ):
                sync_to_app_db(batch)
        """
        select_statement = select_statement.execution_options(yield_per=chunk_size)
        with self.session() as session:
            result = session.scalars(select_statement)
            batch: list[RowT] = []
            for row in result:
                batch.append(row)
                if len(batch) >= chunk_size:
                    yield batch
                    batch = []
            if batch:
                yield batch
