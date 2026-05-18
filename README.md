# pyreplicado

Python client for USP Replicado database. Provides a script for generating typed SQLAlchemy models from the database, a configured connection client, and a fake mode for offline development and testing.

## Requirements

| Requirement | Details |
|---|---|
| Python | 3.12 |
| uv | Used for managing python libraries, version and venv |
| ODBC Driver for SQL Server | **Real mode only.** [Microsoft ODBC Driver 17+](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server) must be installed on the host machine. Not needed for fake mode. |
| Replicado credentials | **Real mode only.** A valid `PYREPLICADO_DATABASE_URL` pointing to the Replicado instance. Not needed for fake mode. |


## Installation

This package is not published to PyPI. Install directly from the repository:

```bash
# Core install — works for fake mode and consumers who manage their own ODBC driver
uv add "git+https://github.com/usp-aurora/pyreplicado.git"

# With the MSSQL extra — required for real mode against the Replicado database
uv add "pyreplicado[mssql] @ git+https://github.com/usp-aurora/pyreplicado.git"
```

The `[mssql]` extra adds `pyodbc`, which is the ODBC driver needed to connect to Microsoft SQL Server. If you're only running in fake mode (e.g. in CI or local development without credentials), the base install is enough.


## Configuration

All settings are read from `PYREPLICADO_*` environment variables. You can set them directly in your shell or place them in a `.env` file at your project root — `pyreplicado` loads it automatically.

### Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `PYREPLICADO_MODE` | No | `real` | `real` connects to Replicado; `fake` uses in-memory SQLite |
| `PYREPLICADO_DATABASE_URL` | Yes (real mode) | — | SQLAlchemy connection string (see example below) |
| `PYREPLICADO_POOL_SIZE` | No | `5` | Connection pool size (1–50) |
| `PYREPLICADO_MAX_OVERFLOW` | No | `10` | Extra connections above pool size |
| `PYREPLICADO_FAKE_ROWS` | No | `100` | Rows per table in fake mode |
| `PYREPLICADO_FAKE_SEED` | No | `None` | Fixed random seed for reproducible fake data |
| `PYREPLICADO_SQL_ECHO` | No | `false` | Print all SQL to stdout — never enable in production |

### Environment matrix

| `PYREPLICADO_DATABASE_URL` | `PYREPLICADO_MODE` | Result |
|---|---|---|
| Set | `real` or unset | Connects to live Replicado database |
| Unset | `fake` | In-memory SQLite, seeded with fake data |
| Set | `fake` | In-memory SQLite (URL is ignored) |
| Unset | `real` | Error at startup — URL is required |

### Building the database URL

`PYREPLICADO_DATABASE_URL` is a standard SQLAlchemy connection string with this structure:

```
mssql+pyodbc://USERNAME:PASSWORD@HOST:PORT/DATABASE?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
```

 **Note:** If you are using a self-signed certificate or want to ignore SSL certificate verification errors, append `&TrustServerCertificate=yes` to the connection string (using `&`, not `;` — SQLAlchemy URLs use standard query-string separators). This is required for some environments using the Microsoft ODBC Driver 18+ for SQL Server.

| Part | Example | Notes |
|---|---|---|
| `USERNAME` | `replicado_ro` | The database user |
| `PASSWORD` | `s3cr3t%40usp` | URL-encoded (see below) |
| `HOST` | `replicado.usp.br` | Hostname or IP |
| `PORT` | `1433` | Optional — defaults to 1433 |
| `DATABASE` | `replicado` | Database name |
| `driver` | `ODBC+Driver+17+for+SQL+Server` | Must match the driver installed on your machine |

#### Encoding special characters in the password

Passwords containing characters like `@`, `#`, `/`, `%`, `:`, or `+` must be percent-encoded, otherwise the URL parser will misinterpret them. Generate the encoded password with:

```bash
uv run python -c "from urllib.parse import quote_plus; print(quote_plus('your_password_here'))"
```

Common encodings for reference:

| Character | Encoded |
|---|---|
| `@` | `%40` |
| `#` | `%23` |
| `%` | `%25` |
| `/` | `%2F` |
| `:` | `%3A` |
| `+` | `%2B` |
| space | `%20` |

#### Finding the installed ODBC driver name

The `driver` query parameter must exactly match the name registered on your system.

```bash
# macOS / Linux
odbcinst -q -d

# Windows (PowerShell)
Get-OdbcDriver | Select-Object Name
```

Common values: `ODBC Driver 17 for SQL Server`, `ODBC Driver 18 for SQL Server`.

#### Full example

```
mssql+pyodbc://replicado_ro:s3cr3t%40usp@replicado.usp.br:1433/replicado?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
```

### Example `.env` files

```bash
# .env  (production)
PYREPLICADO_MODE=real
PYREPLICADO_DATABASE_URL=mssql+pyodbc://replicado_ro:s3cr3t%40usp@replicado.usp.br/replicado?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
PYREPLICADO_POOL_SIZE=10
```

```bash
# .env  (development — no credentials needed)
PYREPLICADO_MODE=fake
PYREPLICADO_FAKE_ROWS=200
PYREPLICADO_FAKE_SEED=42
```


## Usage

Everything you need is exported from the top-level `pyreplicado` package. You never need to import from SQLAlchemy or from `pyreplicado`'s internal modules.

```python
from pyreplicado import Client, CursoGrRow, TurmaGrRow, UnidadeRow, select, and_
```

### Creating a client

```python
from pyreplicado import Client

client = Client()  # mode is driven by PYREPLICADO_* env vars, not by this line
```

### Querying

Use `client.session()` as a context manager. It yields a standard SQLAlchemy `Session` — any query that works with SQLAlchemy 2.0 works here.

```python
from pyreplicado import Client, CursoGrRow, select

client = Client()

# All rows
with client.session() as session:
    cursos = session.scalars(select(CursoGrRow)).all()

# Filtered
with client.session() as session:
    turmas = session.scalars(
        select(TurmaGrRow).where(TurmaGrRow.codcur == "55090")
    ).all()

# Compound filter
with client.session() as session:
    rows = session.scalars(
        select(CursoGrRow).where(
            and_(
                CursoGrRow.codund == 8,
                CursoGrRow.nomcur.like("BACHARELADO%"),
            )
        )
    ).all()

# Join
with client.session() as session:
    rows = session.scalars(
        select(CursoGrRow)
        .join(UnidadeRow)
        .where(UnidadeRow.sglund == "IME")
    ).all()

# Single record
with client.session() as session:
    curso = session.scalars(
        select(CursoGrRow).where(CursoGrRow.codcur == "55090")
    ).first()
```

### Streaming large result sets

`client.iterate()` fetches rows in chunks without loading the full result into memory. Use it whenever you're processing more rows than fit comfortably in RAM.

```python
from pyreplicado import Client, TurmaGrRow, select

client = Client()

for batch in client.iterate(select(TurmaGrRow), chunk_size=5000):
    sync_to_app_db(batch)  # each batch is a list[TurmaGrRow]

# With a filter
for batch in client.iterate(
    select(TurmaGrRow).where(TurmaGrRow.dtainicio > "2024-01-01"),
    chunk_size=5000,
):
    sync_to_app_db(batch)
```

### Read-only enforcement

`pyreplicado` is read-only. Any attempt to INSERT, UPDATE, DELETE, DROP, TRUNCATE, or ALTER raises `PermissionError` immediately, in both real and fake modes.

```python
with client.session() as session:
    session.execute(text("DELETE FROM CURSOGR"))
# PermissionError: pyreplicado is a read-only library. Write operations are not permitted.
```

## Fake mode

Set `PYREPLICADO_MODE=fake` and no credentials or network access are needed. `Client()` creates an in-memory SQLite database and seeds every table.

Your application code is identical in both modes:

```python
# This line is the same whether you're hitting the real DB or running offline.
client = Client()
```

To get reproducible fake data across runs (useful in tests), set a fixed seed:

```bash
PYREPLICADO_MODE=fake
PYREPLICADO_FAKE_SEED=42
```

---

## Testing your own code

`pyreplicado.factories` exports factory classes that build in-memory Row instances without any database connection or `Client` involved. Use them in your unit tests to construct typed inputs.

```python
from pyreplicado.factories import CursoGrFactory, TurmaGrFactory, VinculoPessoaUspFactory

# Build a single instance in memory
curso = CursoGrFactory.build()
assert curso.nomcur.startswith("BACHARELADO")

# Build a batch
turmas = TurmaGrFactory.build_batch(50)
assert len(turmas) == 50

# Override specific fields
curso = CursoGrFactory.build(codcur="55090", codund=8)
assert curso.codcur == "55090"

# Use in a test for your sync worker
def test_sync_worker():
    vinculos = VinculoPessoaUspFactory.build_batch(100)
    result = my_sync_function(vinculos)
    assert result.synced_count == 100
```

`build()` and `build_batch()` construct instances in memory only — no session, no database. `create()` persists to a database and is used internally by `seed_all`; you shouldn't need it in consumer tests.

## Available tables

| Class | Table | Description |
|---|---|---|
| `CampusRow` | `CAMPUS` | Campuses |
| `ColegiadoRow` | `COLEGIADO` | Collegiate bodies |
| `CurriculoGrRow` | `CURRICULOGR` | Curriculum records |
| `CursoGrRow` | `CURSOGR` | Undergraduate courses |
| `DisciplinaGrRow` | `DISCIPLINAGR` | Disciplines / subjects |
| `EndUspRow` | `ENDUSP` | USP addresses |
| `GradeCurricularRow` | `GRADECURRICULAR` | Curriculum grid |
| `HistEscolarGrRow` | `HISTESCOLARGR` | Academic history |
| `MinistranteRow` | `MINISTRANTE` | Instructors |
| `PeriodoHorarioRow` | `PERIODOHORARIO` | Time periods / schedule |
| `RequisitoGrRow` | `REQUISITOGR` | Prerequisites |
| `TurmaGrRow` | `TURMAGR` | Class sections |
| `UnidadeRow` | `UNIDADE` | University units / departments |
| `VinculoPessoaUspRow` | `VINCULOPESSOAUSP` | USP person affiliations |

---

## Adding a new table

The list of mapped tables lives in [`src/pyreplicado/tables.yaml`](src/pyreplicado/tables.yaml). Adding a table is a five-step process.

**1. Add the table name to `tables.yaml`**

```yaml
tables:
  - CAMPUS
  - COLEGIADO
  # ... existing tables ...
  - YOUR_NEW_TABLE   # ← add here
```

**2. Regenerate the schema**

This requires `PYREPLICADO_DATABASE_URL` to be set in your `.env`.

```bash
make sync-schema
git diff src/pyreplicado/schema/_generated.py  # review the new class
```

**3. Re-export the new class from `schema/__init__.py`**

```python
# src/pyreplicado/schema/__init__.py
from pyreplicado.schema._generated import (
    ...,
    YourNewTableRow,   # add import
)

__all__ = [
    ...,
    "YourNewTableRow",  # add to __all__
]
```

**4. Add a factory to `factories/factories.py` and `factories/__init__.py`**

Each mapped table needs a factory for fake mode to seed it. Add a `SQLAlchemyModelFactory` subclass for the new table, following the pattern of existing factories. Then export it from `factories/__init__.py`.

**5. Re-export from the top-level `__init__.py` and verify**

```python
# src/pyreplicado/__init__.py
from pyreplicado.schema import ..., YourNewTableRow

__all__ = [..., "YourNewTableRow"]
```

```bash
make ci   # lint + typecheck + all tests must pass
```


## Developer setup

### First-time setup

```bash
# Install all dev dependencies
make install

# Copy the credentials template and fill in PYREPLICADO_DATABASE_URL
cp .env.example .env
```

### Daily development

```bash
# Auto-format code and fix auto-fixable lint issues
make format

# Check formatting and linting without modifying files (used in CI)
make lint

# Run unit tests only — no live DB needed
make test

# Run all tests including integration tests (requires live DB)
make test-all

# Lint + typecheck + unit tests (full CI check)
make ci
```

### Refreshing the schema from the live database

When the upstream Replicado database changes (new columns, type changes), regenerate `_generated.py`:

```bash
make sync-schema
git diff src/pyreplicado/schema/_generated.py  # review what changed
```

After regenerating:

1. Update `src/pyreplicado/schema/__init__.py` if tables were added or removed.
2. Update `src/pyreplicado/factories/factories.py` to match any new or changed columns.
3. Run `make ci` — all checks must pass before committing.

