# pyreplicado

A read-only Python client for USP's **Replicado** database (undergraduate courses, subjects, curricula, prerequisites, transcripts). It gives you typed SQLAlchemy models for the tables Aurora uses, a configured connection, and a **fake mode** that needs no credentials.

## Requirements

| What | When |
|---|---|
| Python 3.12+ and [uv](https://docs.astral.sh/uv/) | Always |
| Microsoft ODBC Driver 17 or 18 for SQL Server | Real mode only ([install guide](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server); on macOS: `brew tap microsoft/mssql-release && brew install msodbcsql18`) |
| Replicado credentials (host, username, password) and a machine USP lets connect | Real mode only |

## Quick start

```bash
make install            # uv sync --extra dev (includes pyodbc)
make test               # unit tests (they run in fake mode: no database is needed)
```

## Connecting to the real Replicado

### 1. Build the connection URL

USP gives you a host, a username and a password. pyreplicado wants them as one SQLAlchemy URL, with the password percent-encoded. Let SQLAlchemy build it, so special characters in the password are encoded for you:

```bash
uv run python -c "
import getpass
from sqlalchemy import URL
print(URL.create(
    'mssql+pyodbc',
    username=input('username: '),
    password=getpass.getpass('password: '),
    host=input('host: '),
    port=1433,
    database='replicado',
    query={'driver': 'ODBC Driver 18 for SQL Server', 'TrustServerCertificate': 'yes'},
).render_as_string(hide_password=False))"
```

- `driver` must match an installed driver exactly. List them with `odbcinst -q -d`.
- `TrustServerCertificate=yes` is needed by Driver 18 when the server's certificate is not trusted by your machine.
- Change `port` or `database` if you have different ones.

### 2. Put it in `.env`

```bash
cp .env.example .env
```

Replace the example `PYREPLICADO_DATABASE_URL` with the URL from step 1. Write it **without quotes**: the Makefile reads this file too, and would keep the quotes as part of the URL. `.env` is gitignored; never commit it.

### 3. Check the connection

```bash
make check-connection
```

It runs two read-only queries and prints `OK: connected to database replicado; CURSOGR has N rows`. On failure it prints the error and a hint:

| Hint | What to do |
|---|---|
| ODBC driver not installed | Install it, or fix `driver=` to a name `odbcinst -q -d` lists |
| Login failed | Check the username and password; rebuild the URL with step 1 |
| Timed out / cannot reach the host | Check host and port. USP may only accept connections from its network, a VPN, an allowed IP or an SSH tunnel (then the host is `127.0.0.1` and the tunnel's local port) |

`make check-connection` always uses real mode, even if `.env` sets `PYREPLICADO_MODE=fake`.

### 4. Run the integration tests (optional)

```bash
make test-all
```

They check that every mapped table has rows, that joins work, and that writes are refused. They are **skipped** when the database is unreachable (they don't show as failed in this scenario).

## Configuration

Settings come from `PYREPLICADO_*` environment variables or from a `.env` file in the **current directory** (so when a backend uses pyreplicado, it reads the backend's `.env`).

| Variable | Default | Meaning |
|---|---|---|
| `PYREPLICADO_MODE` | `real` | `real` connects to Replicado; `fake` uses an in-memory SQLite database with [sample data](#sample-data-fake-mode) |
| `PYREPLICADO_DATABASE_URL` | none | Required in real mode (see above) |
| `PYREPLICADO_POOL_SIZE` | `5` | Connection pool size (1–50) |
| `PYREPLICADO_MAX_OVERFLOW` | `10` | Extra connections above the pool size |
| `PYREPLICADO_SQL_ECHO` | `false` | Print every SQL statement; never in production |

In real mode without a URL, `Client()` raises a `ValueError` that names the variable. In fake mode the URL is ignored.

## Using it

Everything is exported from the top-level package, including SQLAlchemy's query functions (`select`, `func`, `text`, …). Model classes are named after their tables.

```python
from pyreplicado import CURSOGR, HABILITACAOGR, Client, select

client = Client()  # real or fake, decided by the PYREPLICADO_* settings

with client.session() as session:
    courses = session.scalars(select(CURSOGR).where(CURSOGR.codcur == 45052)).all()

    rows = session.execute(
        select(CURSOGR, HABILITACAOGR).join(HABILITACAOGR, HABILITACAOGR.codcur == CURSOGR.codcur)
    ).all()

# Large result sets: stream them.
with client.session() as session:
    for row in session.scalars(select(CURSOGR).execution_options(yield_per=1000)):
        ...

client.close()  # in tests, to release the engine
```

Replicado's `CHAR` columns are padded with spaces: strip them (`value.strip()`, or `func.rtrim(...)` in a query).

**Read-only.** Any statement starting with `INSERT`, `UPDATE`, `DELETE`, `DROP`, `TRUNCATE` or `ALTER` raises `PermissionError`, in both modes.

### Tables

`COLEGIADO`, `CURRICULOGR`, `CURSOGR`, `DISCIPLINAGR`, `GRADECURRICULAR`, `HABILITACAOGR`, `HISTESCOLARGR`, `MINISTRANTE`, `PERIODOHORARIO`, `REQUISITOGR`, `TURMAGR`, `VINCULOPESSOAUSP`. The list lives in `src/pyreplicado/tables.yaml`; `all_models` holds every class. Column meanings: `docs/replicado.dbml` and USP's "Visão de Replicação Padrão – Graduação" document.

### Sample data (fake mode)

A small piece of USP that fits together, the same on every run:

- **Real, public data:** the BCC (`45052-0`) and mathematics (`45031-0`), with their current curricula, requirements and subjects, plus every active subject of USP. Only the subjects of the IME, of those curricula and of the students' histories have their long texts (objectives `objdis`, syllabus `pgmrsudis` and `pgmdis`): those of all of USP are about 30 MB.
- **Students of the BCC**, one file each in `src/pyreplicado/sample/students/`, with invented names and numbers. Kiwi's history is real, published with consent; the others are invented:

| USP number | Who | What they are good for |
|---|---|---|
| `99000001` | Kiwi Colcheia | A long history, an exchange, an enrollment without a class |
| `99000002` | Caio Calouro | First semester in progress |
| `99000003` | Rita Refaz | Failed by grade and by absence, repeated subjects, an enrollment that was removed |
| `99000004` | Tadeu Transferido | Came from mathematics: two programs and eight transfer credits |
| `99000005` | Tânia Trancou e Voltou | Withdrew from a semester, was away for a year, is active again |
| `99000006` | Lia Ligeira | Up to 32 credits a semester, almost done in the seventh |
| `99000007` | Davi Devagar | 12 credits a semester, in the eleventh with subjects still to take |
| `99000008` | Nina Novidade | Her history changes in four updates: grades, enrollments, a withdrawal |

The credits per semester follow the spread found in the BCC (lecture credits, counts of December 2026): the median is 24 to 26 in the first year and 15 to 18 from the fifth semester on, and only 5% ever took 32 or more in one semester.

The sample stops in the first semester of 2026. To refresh the public data, see the top of `scripts/export_sample.py`.

### Adding a student

Each student is a file in `src/pyreplicado/sample/students/`, and every file there is loaded. The fields are those of `Student` in `src/pyreplicado/sample/student.py`:

```json
{
  "number": 99000008,
  "name": "An invented name",
  "about": "What this history is good for testing",
  "started": "2023-01-27",
  "history": [
    {"subject": "MAC0110", "term": "2023.1", "outcome": "passed", "grade": 9.7},
    {"subject": "MAC0121", "term": null, "outcome": "requested"}
  ]
}
```

1. Write the file by hand for an invented student. For a real history, which may have cases nobody would invent:
   - **Ask the person first.** This repository is public. They must agree to publish their subjects, terms and grades, and know that a classmate may recognise the sequence even without a name.
   - Copy the history from Replicado. The script asks for the USP number and never writes it:

     ```bash
     uv run python scripts/export_student.py --name "An invented name" \
         --about "Real history, published with consent: what it is good for"
     ```

2. If a subject is not in the catalog, the script and the tests say so. Run `scripts/export_sample.py` as its first lines explain.
3. Read the file, add the student to the table above, and run `make ci`.

The format keeps the outcome of each subject, not the whole row: class codes and subject versions are rebuilt. If the case you want depends on them, extend `Entry`. For now, only active students of the BCC fit.

### A history that changes

A student may have `updates`: what USP changes in their history later, one step at a time. The sample starts before the first. To test what your code does when a history changes, move the student forward (or back) and read again:

```python
client = Client(mode="fake")
client.sample_updates(99000008)          # what each update does, in order
client.show_sample_updates(99000008, 1)  # after the first update
client.show_sample_updates(99000008, 0)  # back to the start
```

Each update is `{"about": "...", "entries": [...]}`, with `about` in Portuguese, because applications show it to who is testing. An entry replaces the line with the same subject, term and program, and any other is a new line. In real mode the method raises `RuntimeError`: Replicado is never written to. The step lives in the client's memory, so a new `Client` starts from the beginning.

### Testing your own code

For a specific case, give the client your own rows. They replace the sample:

```python
from pyreplicado import CURSOGR, Client

client = Client(mode="fake", rows=[CURSOGR(codcur=1, codclg=45, sglclg="CG", ...)])
```

## Developing pyreplicado

```bash
make format            # ruff format + autofix
make ci                # lint + mypy (src/) + unit tests: run before every commit
make test-all          # also the integration tests (real database)
```

### Adding a table

1. Add its name to `src/pyreplicado/tables.yaml`.
2. `make sync-schema` (needs a working `PYREPLICADO_DATABASE_URL`), then review `git diff src/pyreplicado/schema/_generated.py`. Never edit that file by hand.
3. Export the class from `src/pyreplicado/schema/__init__.py` and from `src/pyreplicado/__init__.py`.
4. Add rows for it to the sample: in `COLUMNS` of `scripts/export_sample.py` if the data is public, in `people_rows` of `src/pyreplicado/sample/rows.py` if it is about people.
5. `make ci`.

To refresh the schema after Replicado changes, run step 2, then `make ci`: the sample stops loading if a column it uses is gone.
