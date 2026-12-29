from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Literal
from uuid import uuid4
import warnings

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import QueuePool

from pyreplicado.config import Settings
from pyreplicado.schema import Base

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable


class Client:
    """
    Entry point for the pyreplicado library.

    Behaviour is controlled entirely by PYREPLICADO_* environment variables.
    Consumer code is identical in all environments.

    Real mode  (PYREPLICADO_DATABASE_URL is set):
        Connects to the live Replicado database.

    Fake mode  (PYREPLICADO_MODE=fake):
        Creates an in-memory SQLite database with a small, coherent sample of USP
        (see pyreplicado.sample). No credentials or network access required.
        `rows` replaces the sample with your own model instances, for tests:
            Client(mode="fake", rows=[CURSOGR(codcur=1, ...)])

    Usage:
        client = Client()

        with client.session() as session:
            rows = session.scalars(select(CURSOGR)).all()

        # For large result sets, stream with yield_per:
        with client.session() as session:
            for row in session.scalars(select(TURMAGR).execution_options(yield_per=5000)):
                process(row)
    """

    def __init__(
        self,
        *,
        mode: Literal["real", "fake"] | None = None,
        database_url: str | None = None,
        pool_size: int | None = None,
        max_overflow: int | None = None,
        sql_echo: bool | None = None,
        rows: Iterable[Base] | None = None,
    ) -> None:
        if database_url is not None:
            warnings.warn(
                "Passing 'database_url' directly exposes credentials in source code or "
                "call stacks. Prefer the PYREPLICADO_DATABASE_URL environment variable.",
                stacklevel=2,
            )

        overrides = {
            k: v
            for k, v in {
                "mode": mode,
                "database_url": database_url,
                "pool_size": pool_size,
                "max_overflow": max_overflow,
                "sql_echo": sql_echo,
            }.items()
            if v is not None
        }
        settings = Settings.model_validate(overrides)

        # Fake mode only: the way around the read-only rule, for `show_sample_updates`.
        self._sample_writer: Engine | None = None
        if settings.mode == "fake":
            url = f"sqlite:///file:pyreplicado-{uuid4().hex}?mode=memory&cache=shared&uri=true"
            self._engine = self._build_fake_engine(url, settings, rows)
            if rows is None:
                self._sample_writer = self._open_fake_engine(url, settings)
        else:
            self._engine = self._build_real_engine(settings)
        self._enforce_read_only()
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)

    def _build_real_engine(self, settings: Settings) -> Engine:
        if settings.database_url is None:
            raise ValueError(
                "PYREPLICADO_DATABASE_URL is not set. Real mode needs it, in the environment "
                "or in .env; for sample data use PYREPLICADO_MODE=fake."
            )
        return create_engine(
            settings.database_url.get_secret_value(),
            pool_size=settings.pool_size,
            max_overflow=settings.max_overflow,
            # Long-lived consumers (web servers, workers) outlive idle connections.
            pool_pre_ping=True,
            echo=settings.sql_echo,
        )

    def _build_fake_engine(
        self, url: str, settings: Settings, rows: Iterable[Base] | None
    ) -> Engine:
        from sqlalchemy.dialects.sqlite.base import SQLiteTypeCompiler

        from pyreplicado.sample.rows import load_sample

        # MSSQL-specific types have no SQLite equivalent; teach the SQLite
        # compiler to render them as the closest generic type so create_all works.
        SQLiteTypeCompiler.visit_SMALLDATETIME = lambda self, type_, **kw: "DATETIME"  # type: ignore[attr-defined]
        SQLiteTypeCompiler.visit_TIMESTAMP = lambda self, type_, **kw: "BLOB"  # type: ignore[method-assign]
        SQLiteTypeCompiler.visit_TINYINT = lambda self, type_, **kw: "INTEGER"  # type: ignore[attr-defined]

        engine = self._open_fake_engine(url, settings)
        Base.metadata.create_all(engine)
        if rows is None:
            load_sample(engine)
        else:
            with Session(engine, expire_on_commit=False) as session:
                session.add_all(rows)
                session.commit()
        return engine

    @staticmethod
    def _open_fake_engine(url: str, settings: Settings) -> Engine:
        # A named in-memory database, shared by the connections of this client only.
        # A plain "sqlite://" gives each thread its own, empty, database, and one
        # connection for all the threads mixes up their results. The database lives
        # while the pool keeps a connection open, that is, until close().
        engine = create_engine(
            url,
            echo=settings.sql_echo,
            poolclass=QueuePool,
            connect_args={"check_same_thread": False},
        )

        @event.listens_for(engine, "connect")
        def _register_collations(dbapi_conn: object, _: object) -> None:
            import sqlite3

            if isinstance(dbapi_conn, sqlite3.Connection):
                dbapi_conn.create_collation("Latin1_General_CS_AS", lambda a, b: (a > b) - (a < b))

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

    def sample_updates(self, codpes: int) -> list[str]:
        """
        What each update of a student of the sample does, in order. Empty for
        anyone else, and always in real mode.
        """
        from pyreplicado.sample.student import read_students

        if self._sample_writer is None:
            return []
        return [u.about for s in read_students() if s.number == codpes for u in s.updates]

    def show_sample_updates(self, codpes: int, updates: int) -> None:
        """
        Sample data only: make a student's history what it is after the first
        `updates` of their updates (`pyreplicado.sample.student.Student.updates`),
        as if USP had just changed it. 0 is the start; any order is allowed.
        """
        from pyreplicado.sample.rows import replace_history
        from pyreplicado.sample.student import read_students

        if self._sample_writer is None:
            raise RuntimeError("Only the sample data of the fake mode has updates to show.")
        student = next((s for s in read_students() if s.number == codpes), None)
        if student is None:
            raise ValueError(f"{codpes} is not a student of the sample")
        replace_history(self._sample_writer, student.after(updates))

    def close(self) -> None:
        """
        Dispose the underlying SQLAlchemy Engine and release DB resources.

        Tests and consumers call this to ensure in-memory SQLite engines
        are torn down and do not produce ResourceWarning on teardown.
        """
        # dispose closes all connections and frees underlying resources
        self._engine.dispose()
        if self._sample_writer is not None:
            self._sample_writer.dispose()
