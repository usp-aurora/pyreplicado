# pyreplicado — Library Design Document

> **Historical.** This is the design written before the library was built, kept for
> its reasoning. The code differs: there is no `client.iterate()` (stream with
> `yield_per`), the `CAMPUS`, `UNIDADE` and `ENDUSP` tables are not mapped, and model
> classes are named after their tables (`CURSOGR`, not `CursoGrRow`). The `README.md`
> describes the library as it is.

**Version:** 3.0
**Status:** Final Draft — Ready for Implementation
**Stack:** Python 3.12+, SQLAlchemy 2.0, sqlacodegen, factory_boy, Faker, Pytest, Ruff, Mypy

---

## Table of Contents

- [pyreplicado — Library Design Document](#pyreplicado--library-design-document)
	- [Table of Contents](#table-of-contents)
	- [1. What This Library Is](#1-what-this-library-is)
	- [2. Goals \& Non-Goals](#2-goals--non-goals)
		- [Goals](#goals)
		- [Non-Goals](#non-goals)
	- [3. Architecture](#3-architecture)
		- [Key Design Decisions](#key-design-decisions)
	- [4. Project Structure](#4-project-structure)
	- [5. Schema Generation with sqlacodegen](#5-schema-generation-with-sqlacodegen)
		- [Mapped tables](#mapped-tables)
		- [Why generate instead of hand-write](#why-generate-instead-of-hand-write)
		- [Generation command](#generation-command)
		- [What the generated file looks like](#what-the-generated-file-looks-like)
		- [Re-exporting from `schema/__init__.py`](#re-exporting-from-schema__init__py)
	- [6. The Client — Dual Backend Model](#6-the-client--dual-backend-model)
	- [7. Fake Mode \& Factories](#7-fake-mode--factories)
		- [Design principle](#design-principle)
		- [factory\_boy + Faker](#factory_boy--faker)
		- [The `seed_all` function](#the-seed_all-function)
		- [Re-exporting from `factories/__init__.py`](#re-exporting-from-factories__init__py)
	- [8. Public API — What Consumers Import](#8-public-api--what-consumers-import)
		- [Usage examples](#usage-examples)
		- [Consumer test usage — `pyreplicado.factories`](#consumer-test-usage--pyreplicadofactories)
		- [Environment matrix](#environment-matrix)
	- [9. Testing Strategy with Pytest](#9-testing-strategy-with-pytest)
		- [Philosophy](#philosophy)
		- [`conftest.py`](#conftestpy)
		- [Unit tests](#unit-tests)
	- [10. Linting \& Formatting with Ruff](#10-linting--formatting-with-ruff)
		- [Key rules](#key-rules)
	- [11. Static Type Checking with Mypy](#11-static-type-checking-with-mypy)
	- [12. Configuration \& Environment](#12-configuration--environment)
		- [Full environment variable reference](#full-environment-variable-reference)
		- [Example `.env` files](#example-env-files)
	- [13. Handling Schema Drift](#13-handling-schema-drift)
		- [Detecting drift](#detecting-drift)
		- [After regenerating — checklist](#after-regenerating--checklist)
		- [CI freshness check](#ci-freshness-check)
	- [14. Full `pyproject.toml`](#14-full-pyprojecttoml)
	- [15. Makefile](#15-makefile)
		- [Developer workflow summary](#developer-workflow-summary)

---

## 1. What This Library Is

**pyreplicado** is a read-only Python library that provides typed access to a
curated subset of the Replicado database — a private university database
(USP/Replicado) that has unpredictable availability and restricted credentials.

The library solves three problems at once:

1. **Typed schema.** The Replicado table definitions are introspected from the
   live database, auto-generated as SQLAlchemy ORM models, and committed to
   this repository. Consumers never need database access to work with the
   schema.

2. **Configured connection.** `Client()` handles engine setup, connection
   pooling, and read-only enforcement. Consumers provide credentials via
   environment variables.

3. **Fake mode.** When credentials are unavailable or the database is offline,
   `PYREPLICADO_MODE=fake` makes `Client()` return an in-memory SQLite
   database pre-seeded with realistic fake data. Consumer code is identical in
   both modes — the environment drives the behaviour.

**The same worker script runs in all environments:**

```python
from pyreplicado import Client, CursoGrRow, select

client = Client()  # real or fake depending on environment

with client.session() as session:
    rows = session.scalars(
        select(CursoGrRow).where(CursoGrRow.codcur == "55090")
    ).all()
```

---

## 2. Goals & Non-Goals

### Goals

- **Read-only access only.** No INSERT, UPDATE, or DELETE is ever possible.
- **Strongly typed.** Every column is typed via SQLAlchemy's `Mapped[T]`.
  Mypy validates column access and comparisons at static analysis time.
- **Single import surface.** Consumers only ever import from `pyreplicado`.
  SQLAlchemy is an internal implementation detail.
- **Zero-friction setup.** `Client()` reads all configuration from environment
  variables. No arguments required.
- **Offline-capable.** `PYREPLICADO_MODE=fake` requires no credentials and no
  network. Consumer code does not change.
- **Identical interface in all modes.** One worker script, zero conditional
  logic based on environment.
- **Worker-safe streaming.** `client.iterate()` for memory-safe chunked
  iteration over large result sets.
- **Schema always in sync.** One command regenerates all schema files from the
  live database. Schema is never written by hand.
- **Modern Python.** Targets Python 3.12+.

### Non-Goals

- Write operations of any kind.
- A custom query builder or filter DSL.
- Pydantic models or any additional serialization layer.
- Migrations or schema management.
- Async support (can be added in v2 via `asyncpg`).
- Caching (left to the consumer).

---

## 3. Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                          Consumer                            │
│                                                              │
│  from pyreplicado import Client, CursoGrRow, select          │
│                                                              │
│  client = Client()   ← same line in all environments        │
│                                                              │
│  with client.session() as session:                           │
│      rows = session.scalars(select(CursoGrRow)).all()        │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                   pyreplicado __init__.py                    │
│   Re-exports: Client, select, and_, or_, all Row classes     │
└───────────┬───────────────────────────┬──────────────────────┘
            │                           │
┌───────────▼───────────┐   ┌───────────▼──────────────────────┐
│      client.py        │   │     schema/_generated.py         │
│                       │   │                                   │
│  Client               │   │  Auto-generated by sqlacodegen.  │
│  ├─ __init__          │   │  Never edited by hand.           │
│  │   reads Settings   │   │                                   │
│  │   ┌─ mode=real ──► │   │  class CursoGrRow(Base): ...     │
│  │   │  real engine   │   │  class TurmaGrRow(Base): ...     │
│  │   └─ mode=fake ──► │   │  class UnidadeRow(Base): ...     │
│  │      fake engine   │   │  ... (14 tables total)           │
│  ├─ session()         │   └──────────────────────────────────┘
│  └─ iterate()         │
│                       │   ┌──────────────────────────────────┐
│  config.py            │   │      factories/factories.py     │
│  PYREPLICADO_*        │   │                                  │
│  env vars             │   │  CursoGrFactory                  │
└───────────┬───────────┘   │  TurmaGrFactory                  │
            │               │  UnidadeFactory                  │
            │               │  ... (one per table)             │
            │               └──────────────┬───────────────────┘
            │                              │ used internally by
            │                              │ fake engine seeder
┌───────────▼──────────────────────────────▼───────────────────┐
│                       SQLAlchemy 2.0                         │
│      Engine (PostgreSQL or SQLite), Session, select()        │
└───────────┬──────────────────────────────────────────────────┘
            │
    ┌───────┴────────┐
    │                │
┌───▼────────┐  ┌────▼──────────────────┐
│ Replicado  │  │ SQLite in-memory      │
│ Database   │  │ (fake mode)           │
│ (real mode)│  │ seeded by factories   │
└────────────┘  └───────────────────────┘
```

### Key Design Decisions

| Concern | Decision |
|---|---|
| Query API | Standard SQLAlchemy — no custom wrapper |
| Schema definition | Auto-generated by `sqlacodegen` from 14 curated tables, never hand-written |
| Return types | SQLAlchemy mapped dataclasses directly — no Pydantic layer |
| Import surface | Everything re-exported from `pyreplicado` — no SQLAlchemy imports in consumer code |
| Read-only enforcement | SQLAlchemy engine event listener blocks all DML in both modes |
| Fake mode | In-memory SQLite + factory_boy seeding, driven by `PYREPLICADO_MODE=fake` |
| Identical interface | `Client()` behaves identically in real and fake modes |
| Configuration | `pydantic-settings` reads `PYREPLICADO_*` env vars |
| Streaming | `client.iterate(stmt)` for memory-safe chunked iteration |

---

## 4. Project Structure

```
pyreplicado/
├── pyproject.toml              # Single config file for all tooling
├── Makefile                    # sync-schema and dev commands
├── README.md
├── src/
│   └── pyreplicado/
│       ├── __init__.py         # Public re-exports — the only file consumers care about
│       ├── client.py           # Client: dual backend, session, iterate, read-only enforcement
│       ├── config.py           # Settings via pydantic-settings
│       ├── schema/
│       │   ├── __init__.py     # Re-exports all Row classes from _generated.py
│       │   └── _generated.py  # NEVER EDIT — run `make sync-schema` to update
│       └── factories/
│           ├── __init__.py     # Re-exports all factory classes
│           └── factories.py  # factory_boy factories for all 14 tables
└── tests/
    ├── conftest.py             # Client fixture (fake mode), sample data helpers
    ├── unit/
    │   └── test_client.py      # Session lifecycle, read-only, iterate(), fake mode
    └── integration/
        └── test_client.py      # Full stack against real database (CI only)
```

The underscore prefix on `_generated.py` signals that it is owned by a tool
and must never be edited by hand. `factories.py` carries no underscore because
it is manually maintained — it is a first-class part of the library that must
be updated whenever `_generated.py` changes (see Section 13 on schema drift).

---

## 5. Schema Generation with sqlacodegen

### Mapped tables

pyreplicado maps the following 14 tables from the Replicado database. This list
is the default value of `PYREPLICADO_TABLES` (see Section 12) and is used by
`make sync-schema`.

| Table | Description |
|---|---|
| `COLEGIADO` | Collegiate bodies |
| `CURRICULOGR` | Curriculum records |
| `CURSOGR` | Undergraduate courses |
| `DISCIPLINAGR` | Disciplines / subjects |
| `GRADECURRICULAR` | Curriculum grid |
| `HISTESCOLARGR` | Academic history |
| `MINISTRANTE` | Instructors |
| `PERIODOHORARIO` | Time periods / schedule |
| `REQUISITOGR` | Prerequisites |
| `TURMAGR` | Class sections |
| `VINCULOPESSOAUSP` | USP person affiliations |
| `CAMPUS` | Campuses |
| `ENDUSP` | USP addresses |
| `UNIDADE` | University units / departments |

### Why generate instead of hand-write

The Replicado database is the source of truth. Any hand-written schema will
eventually drift. `sqlacodegen` introspects the live database and produces
exact models. The generated file is committed so consumers never need a
database connection to use the library.

### Generation command

The generation command is wrapped in `make sync-schema`. The tables are read
from `PYREPLICADO_TABLES` (see Section 12). When run, it overwrites
`src/pyreplicado/schema/_generated.py` and should be followed by a `git diff`
review before committing.

### What the generated file looks like

`sqlacodegen` with `--generator declarative` produces SQLAlchemy 2.0 ORM
classes. The exact column names and types depend on the live schema at
generation time. The structure will look approximately like this:

```python
# src/pyreplicado/schema/_generated.py
#
# !! DO NOT EDIT !!
# Generated by sqlacodegen. Run `make sync-schema` to regenerate.

from __future__ import annotations

from sqlalchemy import Integer, String, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class CampusRow(Base):
    __tablename__ = "CAMPUS"

    codcam: Mapped[int] = mapped_column(Integer, primary_key=True)
    nomcam: Mapped[str] = mapped_column(String(60), nullable=False)
    sglcam: Mapped[str | None] = mapped_column(String(10))


class UnidadeRow(Base):
    __tablename__ = "UNIDADE"

    codund: Mapped[int] = mapped_column(Integer, primary_key=True)
    nomund: Mapped[str] = mapped_column(String(60), nullable=False)
    sglund: Mapped[str | None] = mapped_column(String(10))
    codcam: Mapped[int | None] = mapped_column(Integer, ForeignKey("CAMPUS.codcam"))

    campus: Mapped[CampusRow | None] = relationship(back_populates="unidades")


class CursoGrRow(Base):
    __tablename__ = "CURSOGR"

    codcur: Mapped[str] = mapped_column(String(5), primary_key=True)
    codhab: Mapped[str] = mapped_column(String(5), primary_key=True)
    nomcur: Mapped[str] = mapped_column(String(100), nullable=False)
    codund: Mapped[int | None] = mapped_column(Integer, ForeignKey("UNIDADE.codund"))

# ... remaining 11 tables follow the same pattern
```

> `Mapped[T]` on every column, no exceptions. `Mapped[str | None]` signals a
> nullable column. Nullability is enforced by the type system, not by
> documentation.

### Re-exporting from `schema/__init__.py`

This file is hand-written. It explicitly re-exports every class from
`_generated.py`. When a new table is added, this is the only file that needs
a manual edit.

```python
# src/pyreplicado/schema/__init__.py

from pyreplicado.schema._generated import (
    Base,
    CampusRow,
    ColegiadoRow,
    CurriculoGrRow,
    CursoGrRow,
    DisciplinaGrRow,
    EndUspRow,
    GradeCurricularRow,
    HistEscolarGrRow,
    MinistranteRow,
    PeriodoHorarioRow,
    RequisitoGrRow,
    TurmaGrRow,
    UnidadeRow,
    VinculoPessoaUspRow,
)

__all__ = [
    "Base",
    "CampusRow",
    "ColegiadoRow",
    "CurriculoGrRow",
    "CursoGrRow",
    "DisciplinaGrRow",
    "EndUspRow",
    "GradeCurricularRow",
    "HistEscolarGrRow",
    "MinistranteRow",
    "PeriodoHorarioRow",
    "RequisitoGrRow",
    "TurmaGrRow",
    "UnidadeRow",
    "VinculoPessoaUspRow",
]
```

---

## 6. The Client — Dual Backend Model

`Client` is the single object consumers instantiate. Its behaviour is
determined entirely by environment variables — the consumer code never changes.

```python
# src/pyreplicado/client.py

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from typing import TypeVar

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.sql import Select

from pyreplicado.config import Settings
from pyreplicado.schema import Base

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
            rows = session.scalars(select(CursoGrRow)).all()

        for batch in client.iterate(select(TurmaGrRow), chunk_size=5000):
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

    # ── Backend builders ──────────────────────────────────────────────────────

    def _build_real_engine(self, settings: Settings) -> Engine:
        return create_engine(
            settings.database_url.get_secret_value(),  # type: ignore[union-attr]
            pool_size=settings.pool_size,
            max_overflow=settings.max_overflow,
            echo=settings.sql_echo,
        )

    def _build_fake_engine(self, settings: Settings) -> Engine:
        """
        Creates an in-memory SQLite database, creates all mapped tables,
        and seeds each table with factory-generated fake data.
        """
        from pyreplicado.factories import seed_all

        engine = create_engine("sqlite:///:memory:", echo=settings.sql_echo)
        Base.metadata.create_all(engine)
        seed_all(engine, rows_per_table=settings.fake_rows, seed=settings.fake_seed)
        return engine

    # ── Read-only enforcement ─────────────────────────────────────────────────

    def _enforce_read_only(self) -> None:
        """
        Attaches an engine-level event listener that raises PermissionError
        before any DML statement reaches the database.
        Applies in both real and fake modes — keeps the fake mode honest.
        """

        @event.listens_for(self._engine, "before_execute")
        def _block_writes(  # type: ignore[no-untyped-def]
            conn, clauseelement, multiparams, params, execution_options
        ) -> None:
            sql = str(clauseelement).strip().upper()
            if any(
                sql.startswith(kw)
                for kw in ("INSERT", "UPDATE", "DELETE", "DROP", "TRUNCATE", "ALTER")
            ):
                raise PermissionError(
                    "pyreplicado is a read-only library. "
                    "Write operations are not permitted."
                )

    # ── Public interface ──────────────────────────────────────────────────────

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """
        Context manager that yields an open SQLAlchemy Session.
        Closed automatically on exit regardless of exceptions.

        Usage:
            with client.session() as session:
                rows = session.scalars(select(CursoGrRow)).all()
        """
        sess: Session = self._session_factory()
        try:
            yield sess
        finally:
            sess.close()

    def iterate(
        self,
        stmt: Select[tuple[RowT]],
        *,
        chunk_size: int = 1000,
    ) -> Generator[list[RowT], None, None]:
        """
        Memory-safe streaming iterator. Fetches rows in batches of `chunk_size`
        without loading the full result into memory.
        Designed for sync workers processing millions of rows.

        Usage:
            for batch in client.iterate(
                select(TurmaGrRow).where(TurmaGrRow.codcur == "55090"),
                chunk_size=5000,
            ):
                sync_to_app_db(batch)
        """
        stmt = stmt.execution_options(yield_per=chunk_size)
        with self.session() as session:
            result = session.scalars(stmt)
            batch: list[RowT] = []
            for row in result:
                batch.append(row)
                if len(batch) >= chunk_size:
                    yield batch
                    batch = []
            if batch:
                yield batch
```

---

## 7. Fake Mode & Factories

### Design principle

Fake mode is an internal implementation detail. Consumers never import
factories directly. The factory layer exists solely to power `Client` when
`PYREPLICADO_MODE=fake`. Consumers do not need to know it exists.

### factory_boy + Faker

Factories are built with `factory_boy` using `SQLAlchemyModelFactory` as the
base. Faker is used with the `pt_BR` locale to produce realistic Brazilian
university data.

```python
# src/pyreplicado/factories/factories.py
#
# Update this file whenever _generated.py changes (see Section 13).

from __future__ import annotations

import random

import factory
from faker import Faker
from sqlalchemy.orm import Session

from pyreplicado.schema import (
    CampusRow,
    CursoGrRow,
    TurmaGrRow,
    UnidadeRow,
    VinculoPessoaUspRow,
    # ... all 14 Row classes
)

fake = Faker("pt_BR")


# ── Base ──────────────────────────────────────────────────────────────────────

class BaseFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        sqlalchemy_session_persistence = "commit"


# ── Factories ─────────────────────────────────────────────────────────────────

class CampusFactory(BaseFactory):
    class Meta:
        model = CampusRow

    codcam = factory.Sequence(lambda n: n + 1)
    nomcam = factory.LazyFunction(lambda: fake.city().upper())
    sglcam = factory.LazyFunction(lambda: fake.lexify("???").upper())


class UnidadeFactory(BaseFactory):
    class Meta:
        model = UnidadeRow

    codund = factory.Sequence(lambda n: n + 1)
    nomund = factory.LazyFunction(
        lambda: f"FACULDADE DE {fake.word().upper()}"
    )
    sglund = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codcam = factory.SelfAttribute("..campus.codcam")
    campus = factory.SubFactory(CampusFactory)


class CursoGrFactory(BaseFactory):
    class Meta:
        model = CursoGrRow

    codcur = factory.Sequence(lambda n: str(55000 + n))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    nomcur = factory.LazyFunction(
        lambda: f"BACHARELADO EM {fake.job().upper()}"
    )
    codund = factory.SelfAttribute("..unidade.codund")
    unidade = factory.SubFactory(UnidadeFactory)


class TurmaGrFactory(BaseFactory):
    class Meta:
        model = TurmaGrRow

    codtur = factory.Sequence(lambda n: n + 1)
    codcur = factory.LazyFunction(lambda: str(random.randint(55000, 55999)))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codofg = factory.LazyFunction(lambda: fake.numerify("######"))
    # ... remaining columns populated with appropriate fake data


class VinculoPessoaUspFactory(BaseFactory):
    class Meta:
        model = VinculoPessoaUspRow

    codpes = factory.Sequence(lambda n: 1000000 + n)
    nompes = factory.LazyFunction(lambda: fake.name().upper())
    tipvinpesnam = factory.LazyFunction(
        lambda: random.choice(["ALUNO", "SERVIDOR", "DOCENTE"])
    )
    codund = factory.LazyFunction(lambda: random.randint(1, 99))


# ... remaining 9 factories follow the same pattern
```

### The `seed_all` function

`seed_all` is called once by `_build_fake_engine` to populate the in-memory
database. It creates rows for every table in dependency order so that foreign
key relationships are satisfied.

```python
# src/pyreplicado/factories/factories.py (continued)

def seed_all(engine: object, *, rows_per_table: int = 100, seed: int | None = None) -> None:
    """
    Seeds all tables with factory-generated fake data.
    Called internally by Client when PYREPLICADO_MODE=fake.
    Not part of the public API.
    """
    if seed is not None:
        random.seed(seed)
        Faker.seed(seed)

    with Session(engine) as session:  # type: ignore[arg-type]
        # Seed in dependency order — parents before children
        campuses = CampusFactory.create_batch(max(1, rows_per_table // 10), _session=session)
        unidades = UnidadeFactory.create_batch(max(1, rows_per_table // 5), _session=session)
        CursoGrFactory.create_batch(rows_per_table, _session=session)
        TurmaGrFactory.create_batch(rows_per_table, _session=session)
        VinculoPessoaUspFactory.create_batch(rows_per_table, _session=session)
        # ... remaining tables
```

### Re-exporting from `factories/__init__.py`

`pyreplicado.factories` is a secondary public surface intended for consumer
test code. All factory classes are exported alongside `seed_all`.

```python
# src/pyreplicado/factories/__init__.py

from pyreplicado.factories.factories import (
    CampusFactory,
    ColegiadoFactory,
    CurriculoGrFactory,
    CursoGrFactory,
    DisciplinaGrFactory,
    EndUspFactory,
    GradeCurricularFactory,
    HistEscolarGrFactory,
    MinistranteFactory,
    PeriodoHorarioFactory,
    RequisitoGrFactory,
    TurmaGrFactory,
    UnidadeFactory,
    VinculoPessoaUspFactory,
    seed_all,
)

__all__ = [
    # Internal seeding entrypoint — used by Client in fake mode
    "seed_all",
    # Factory classes — available to consumer test code
    "CampusFactory",
    "ColegiadoFactory",
    "CurriculoGrFactory",
    "CursoGrFactory",
    "DisciplinaGrFactory",
    "EndUspFactory",
    "GradeCurricularFactory",
    "HistEscolarGrFactory",
    "MinistranteFactory",
    "PeriodoHorarioFactory",
    "RequisitoGrFactory",
    "TurmaGrFactory",
    "UnidadeFactory",
    "VinculoPessoaUspFactory",
]
```

---

## 8. Public API — What Consumers Import

The library has two import surfaces:

- **`pyreplicado`** — production use. Client, schema Row classes, and SQLAlchemy
  query primitives.
- **`pyreplicado.factories`** — test use only. Factory classes for building
  in-memory Row instances without a database connection.

Consumers never import from `sqlalchemy`, `pyreplicado.schema`, or
`pyreplicado.factories.factories` directly.

```python
# src/pyreplicado/__init__.py

from sqlalchemy import and_, or_, select

from pyreplicado.client import Client
from pyreplicado.schema import (
    Base,
    CampusRow,
    ColegiadoRow,
    CurriculoGrRow,
    CursoGrRow,
    DisciplinaGrRow,
    EndUspRow,
    GradeCurricularRow,
    HistEscolarGrRow,
    MinistranteRow,
    PeriodoHorarioRow,
    RequisitoGrRow,
    TurmaGrRow,
    UnidadeRow,
    VinculoPessoaUspRow,
)

__all__ = [
    # Connection
    "Client",
    # Schema — all 14 mapped tables
    "Base",
    "CampusRow",
    "ColegiadoRow",
    "CurriculoGrRow",
    "CursoGrRow",
    "DisciplinaGrRow",
    "EndUspRow",
    "GradeCurricularRow",
    "HistEscolarGrRow",
    "MinistranteRow",
    "PeriodoHorarioRow",
    "RequisitoGrRow",
    "TurmaGrRow",
    "UnidadeRow",
    "VinculoPessoaUspRow",
    # SQLAlchemy query primitives
    "select",
    "and_",
    "or_",
]
```

### Usage examples

```python
from pyreplicado import Client, CursoGrRow, TurmaGrRow, UnidadeRow, select, and_
from datetime import datetime, timezone

client = Client()  # behaviour driven by environment, never by this line

# ── Simple query ──────────────────────────────────────────────────────────────
with client.session() as session:
    cursos = session.scalars(
        select(CursoGrRow).order_by(CursoGrRow.nomcur).limit(100)
    ).all()

# ── Filtered query ────────────────────────────────────────────────────────────
with client.session() as session:
    turmas = session.scalars(
        select(TurmaGrRow).where(TurmaGrRow.codcur == "55090")
    ).all()

# ── Compound filter ───────────────────────────────────────────────────────────
with client.session() as session:
    rows = session.scalars(
        select(CursoGrRow).where(
            and_(
                CursoGrRow.codund == 8,
                CursoGrRow.nomcur.like("BACHARELADO%"),
            )
        )
    ).all()

# ── Join ──────────────────────────────────────────────────────────────────────
with client.session() as session:
    rows = session.scalars(
        select(CursoGrRow)
        .join(UnidadeRow)
        .where(UnidadeRow.sglund == "IME")
    ).all()

# ── Single record ─────────────────────────────────────────────────────────────
with client.session() as session:
    curso = session.scalars(
        select(CursoGrRow).where(CursoGrRow.codcur == "55090")
    ).first()

# ── Bulk streaming worker ─────────────────────────────────────────────────────
for batch in client.iterate(select(TurmaGrRow), chunk_size=5000):
    sync_to_app_db(batch)

# ── Incremental sync ──────────────────────────────────────────────────────────
for batch in client.iterate(
    select(TurmaGrRow).where(TurmaGrRow.dtainicio > "2024-01-01"),
    chunk_size=5000,
):
    sync_to_app_db(batch)
```

### Consumer test usage — `pyreplicado.factories`

Consumers can import factory classes directly in their test code to build
in-memory Row instances without any database or `Client` involved.

The key distinction is `build` vs `create`:

| Method | What it does | When to use |
|---|---|---|
| `Factory.build()` | Constructs a Row instance in memory, no DB | Consumer unit tests |
| `Factory.build_batch(n)` | Constructs a list of n instances, no DB | Consumer unit tests |
| `Factory.create()` | Persists to DB via session | Internal — used by `seed_all` |

```python
# In a consumer project's test file

from pyreplicado.factories import CursoGrFactory, TurmaGrFactory, VinculoPessoaUspFactory

# ── Build a single in-memory instance ────────────────────────────────────────
curso = CursoGrFactory.build()
assert curso.nomcur.startswith("BACHARELADO")

# ── Build a batch ─────────────────────────────────────────────────────────────
turmas = TurmaGrFactory.build_batch(50)
assert len(turmas) == 50
assert all(isinstance(t.codtur, int) for t in turmas)

# ── Override specific fields ──────────────────────────────────────────────────
curso = CursoGrFactory.build(codcur="55090", codund=8)
assert curso.codcur == "55090"

# ── Use in a test for consumer sync logic ────────────────────────────────────
def test_my_sync_worker():
    vinculos = VinculoPessoaUspFactory.build_batch(100)
    result = my_sync_function(vinculos)
    assert result.synced_count == 100
    assert result.errors == []
```

### Environment matrix

| `PYREPLICADO_DATABASE_URL` | `PYREPLICADO_MODE` | Result |
|---|---|---|
| Set | `real` (or unset) | Connects to live Replicado database |
| Unset | `fake` | In-memory SQLite, seeded with fake data |
| Set | `fake` | In-memory SQLite (DATABASE_URL is ignored) |
| Unset | `real` | `ValidationError` at startup — URL required in real mode |

---

## 9. Testing Strategy with Pytest

### Philosophy

- All tests use `PYREPLICADO_MODE=fake`. No real database required for any
  test, including tests run in CI.
- The `client` fixture is a `Client()` instance in fake mode. Tests get the
  full real `Client` code path — including read-only enforcement — against a
  seeded in-memory database.
- Integration tests (`@pytest.mark.integration`) are reserved for smoke-testing
  the real database connection and are run only on merge to `main`.

### `conftest.py`

```python
# tests/conftest.py

from __future__ import annotations

import os
import pytest

# Force fake mode for all tests before any import of pyreplicado
os.environ.setdefault("PYREPLICADO_MODE", "fake")
os.environ.setdefault("PYREPLICADO_FAKE_ROWS", "50")
os.environ.setdefault("PYREPLICADO_FAKE_SEED", "42")

from pyreplicado import Client  # noqa: E402


@pytest.fixture(scope="session")
def client() -> Client:
    """
    A single Client instance shared across the test session.
    Fake mode creates the DB and seeds it once per session.
    """
    return Client()
```

### Unit tests

```python
# tests/unit/test_client.py

from __future__ import annotations

import pytest
from sqlalchemy import select, text

from pyreplicado import Client, CursoGrRow, TurmaGrRow, UnidadeRow


class TestFakeMode:
    def test_client_initialises_without_credentials(self) -> None:
        """Client() in fake mode requires no DATABASE_URL."""
        client = Client()
        assert client is not None

    def test_session_returns_seeded_rows(self, client: Client) -> None:
        with client.session() as session:
            rows = session.scalars(select(CursoGrRow)).all()
        assert len(rows) > 0

    def test_fake_data_is_reproducible(self) -> None:
        """Same FAKE_SEED produces identical data across Client instances."""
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
        assert not session.is_active


class TestReadOnlyEnforcement:
    def test_insert_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"):
            with client.session() as session:
                session.execute(text("INSERT INTO CURSOGR VALUES ('X','Y','Z',1)"))

    def test_update_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"):
            with client.session() as session:
                session.execute(text("UPDATE CURSOGR SET nomcur = 'X'"))

    def test_delete_raises_in_fake_mode(self, client: Client) -> None:
        with pytest.raises(PermissionError, match="read-only"):
            with client.session() as session:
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
```

---

## 10. Linting & Formatting with Ruff

```toml
[tool.ruff]
target-version = "py312"
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # pyflakes
    "I",    # isort
    "UP",   # pyupgrade — enforces modern Python syntax
    "B",    # flake8-bugbear
    "C4",   # flake8-comprehensions
    "ANN",  # flake8-annotations — all functions must be typed
    "RUF",  # Ruff-specific rules
    "SIM",  # flake8-simplify
    "TCH",  # type-checking imports must live in TYPE_CHECKING blocks
    "PTH",  # use pathlib over os.path
]
ignore = [
    "ANN101",  # Missing type annotation for `self`
    "ANN102",  # Missing type annotation for `cls`
]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["ANN", "S101"]

[tool.ruff.lint.isort]
known-first-party = ["pyreplicado"]
force-sort-within-sections = true

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

### Key rules

| Rule set | What it enforces |
|---|---|
| `UP` | `list[str]` not `List[str]`; `X \| Y` not `Optional[X]` |
| `ANN` | Every argument and return type annotated |
| `TCH` | Type-only imports inside `if TYPE_CHECKING:` blocks |
| `I` | Imports sorted: stdlib → third-party → first-party |

---

## 11. Static Type Checking with Mypy

```toml
[tool.mypy]
python_version = "3.12"
strict = true
plugins = ["sqlalchemy.ext.mypy.plugin"]

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false

[[tool.mypy.overrides]]
module = "factory.*"
ignore_missing_imports = true
```

The `sqlalchemy.ext.mypy.plugin` is required. Without it, mypy treats
`Mapped[T]` column access as `Any`. With it:

```python
reveal_type(row.nomcur)      # str
reveal_type(row.codund)      # int | None
```

Comparing a `Mapped[int]` column to a `str` is a static type error, caught
before any code runs.

---

## 12. Configuration & Environment

```python
# src/pyreplicado/config.py

from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PYREPLICADO_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    mode: Literal["real", "fake"] = Field(
        default="real",
        description="'real' connects to Replicado. 'fake' uses in-memory SQLite.",
    )

    # Real mode
    database_url: SecretStr | None = Field(
        default=None,
        description="Required when mode=real. "
        "Example: mssql+pyodbc://user:pass@host/replicado?driver=ODBC+Driver+17+for+SQL+Server",
    )
    pool_size: int = Field(default=5, ge=1, le=50)
    max_overflow: int = Field(default=10, ge=0)

    # Fake mode
    fake_rows: int = Field(
        default=100,
        description="Number of rows to generate per table in fake mode.",
    )
    fake_seed: int | None = Field(
        default=None,
        description="Random seed for reproducible fake data. "
        "Set to a fixed value in tests.",
    )

    # Shared
    sql_echo: bool = Field(
        default=False,
        description="Log all SQL statements to stdout. Never enable in production.",
    )

    # Schema generation (used by make sync-schema only, not at runtime)
    tables: str = Field(
        default=(
            "COLEGIADO,CURRICULOGR,CURSOGR,DISCIPLINAGR,GRADECURRICULAR,"
            "HISTESCOLARGR,MINISTRANTE,PERIODOHORARIO,REQUISITOGR,TURMAGR,"
            "VINCULOPESSOAUSP,CAMPUS,ENDUSP,UNIDADE"
        ),
        description="Comma-separated list of tables for make sync-schema.",
    )
```

### Full environment variable reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `PYREPLICADO_MODE` | ❌ | `real` | `real` or `fake` |
| `PYREPLICADO_DATABASE_URL` | ✅ in real mode | — | SQLAlchemy connection string |
| `PYREPLICADO_POOL_SIZE` | ❌ | `5` | Connection pool size |
| `PYREPLICADO_MAX_OVERFLOW` | ❌ | `10` | Extra connections above pool size |
| `PYREPLICADO_FAKE_ROWS` | ❌ | `100` | Rows per table in fake mode |
| `PYREPLICADO_FAKE_SEED` | ❌ | `None` | Fixed seed for reproducible fake data |
| `PYREPLICADO_SQL_ECHO` | ❌ | `false` | Print all SQL to stdout |
| `PYREPLICADO_TABLES` | ❌ | 14 tables (see above) | Used by `make sync-schema` only |

### Example `.env` files

```bash
# .env.production
PYREPLICADO_MODE=real
PYREPLICADO_DATABASE_URL=mssql+pyodbc://user:pass@host/replicado?driver=ODBC+Driver+17+for+SQL+Server
PYREPLICADO_POOL_SIZE=10

# .env.development  (no credentials needed)
PYREPLICADO_MODE=fake
PYREPLICADO_FAKE_ROWS=200
PYREPLICADO_FAKE_SEED=42

# .env.test  (used by pytest via conftest.py)
PYREPLICADO_MODE=fake
PYREPLICADO_FAKE_ROWS=50
PYREPLICADO_FAKE_SEED=42
```

---

## 13. Handling Schema Drift

### Detecting drift

Run `make sync-schema`. `sqlacodegen` re-introspects the live database and
overwrites `_generated.py`. `git diff` shows exactly what changed.

### After regenerating — checklist

1. `git diff src/pyreplicado/schema/_generated.py` — review all column changes.
2. Update `src/pyreplicado/schema/__init__.py` if tables were added or removed.
3. Update `src/pyreplicado/__init__.py` for the same reason.
4. **Update `src/pyreplicado/factories/factories.py`** — this is the critical
   step. New columns need to be added to the relevant factories. Removed
   columns must be removed. Type changes must be reflected in fake data
   generation logic. If this file is not updated, `seed_all` will fail when
   fake mode tries to insert rows with missing or invalid columns.
5. Run `make ci`. Mypy will surface any consumer-facing type regressions.
   Factory errors will surface in the test suite.
6. Bump the library version in `pyproject.toml` for any breaking changes.
7. Document changes in `CHANGELOG.md`.

### CI freshness check

```bash
# In CI pipeline — fails if committed schema is stale
make sync-schema
git diff --exit-code src/pyreplicado/schema/_generated.py
```

---

## 14. Full `pyproject.toml`

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "pyreplicado"
version = "0.1.0"
description = "Read-only SQLAlchemy client for the Replicado database."
requires-python = ">=3.12"
dependencies = [
    "sqlalchemy>=2.0",
    "pydantic-settings>=2.0",
]

[project.optional-dependencies]
mssql = ["pyodbc>=5.0"]
dev = [
    "sqlacodegen>=3.0",
    "factory-boy>=3.3",
    "faker>=25.0",
    "pytest>=8.0",
    "pytest-cov>=5.0",
    "ruff>=0.4",
    "mypy>=1.10",
    "sqlalchemy[mypy]>=2.0",
    "pyodbc>=5.0",
]

[tool.hatch.build.targets.wheel]
packages = ["src/pyreplicado"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["--strict-markers", "--tb=short", "-q"]
markers = [
    "integration: marks tests that require a live database",
]

[tool.ruff]
target-version = "py312"
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "C4", "ANN", "RUF", "SIM", "TCH", "PTH"]
ignore = ["ANN101", "ANN102"]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["ANN", "S101"]

[tool.ruff.lint.isort]
known-first-party = ["pyreplicado"]
force-sort-within-sections = true

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.mypy]
python_version = "3.12"
strict = true
plugins = ["sqlalchemy.ext.mypy.plugin"]

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false

[[tool.mypy.overrides]]
module = "factory.*"
ignore_missing_imports = true
```

---

## 15. Makefile

```makefile
.PHONY: sync-schema lint format typecheck test test-all install

# ── Schema ────────────────────────────────────────────────────────────────────

sync-schema:
	@echo "Regenerating schema from live database..."
	@echo "Tables: $(PYREPLICADO_TABLES)"
	sqlacodegen "$(PYREPLICADO_DATABASE_URL)" \
		--generator declarative \
		--tables "$(PYREPLICADO_TABLES)" \
		--outfile src/pyreplicado/schema/_generated.py
	@echo ""
	@echo "Done. Next steps:"
	@echo "  1. git diff src/pyreplicado/schema/_generated.py"
	@echo "  2. Update schema/__init__.py if tables changed"
	@echo "  3. Update factories/factories.py to match new columns"
	@echo "  4. make ci"

# ── Code quality ──────────────────────────────────────────────────────────────

format:
	ruff format .

lint:
	ruff format --check .
	ruff check .

typecheck:
	mypy src/

# ── Tests ─────────────────────────────────────────────────────────────────────

test:
	pytest -m "not integration"

test-all:
	pytest

# ── Setup ─────────────────────────────────────────────────────────────────────

install:
	pip install -e ".[dev,mssql]"

# ── CI ────────────────────────────────────────────────────────────────────────

ci: lint typecheck test
```

### Developer workflow summary

```bash
# First-time setup
make install

# Daily development — no credentials needed
cp .env.development .env
make test

# After upstream Replicado schema changes
make sync-schema                                          # requires DB access
git diff src/pyreplicado/schema/_generated.py            # review changes
# manually update schema/__init__.py and factories/factories.py
make ci                                                   # verify everything passes

# Before merging
make ci
```

---

*End of Design Document — Version 3.0*