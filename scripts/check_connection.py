"""Check that PYREPLICADO_DATABASE_URL reaches Replicado.

Usage: make check-connection   (or: uv run python scripts/check_connection.py)

Reads the URL from the environment or `.env`, runs two read-only queries and
says what went wrong if they fail. Never prints the password.
"""

import sys

from sqlalchemy import make_url

from pyreplicado import CURSOGR, Client, func, select, text
from pyreplicado.config import Settings

HINTS = {
    "IM002": "the ODBC driver named in `driver=` is not installed (see `odbcinst -q -d`)",
    "Can't open lib": "the ODBC driver named in `driver=` is not installed (see `odbcinst -q -d`)",
    "28000": "login failed: check the username and the URL-encoded password",
    "HYT00": "timed out: this machine cannot reach the host (USP network, VPN or firewall)",
    "08001": "cannot reach the host: check the host and port, or the USP network/VPN",
}


def main() -> int:
    url = Settings(mode="real").database_url
    if url is None:
        print("PYREPLICADO_DATABASE_URL is not set (environment or .env)", file=sys.stderr)
        return 1
    parsed = make_url(url.get_secret_value())
    port = parsed.port or 1433
    print(f"connecting to {parsed.host}:{port}/{parsed.database} as {parsed.username}")
    try:
        client = Client(mode="real")
        with client.session() as s:
            database = s.execute(text("SELECT DB_NAME()")).scalar()
            courses = s.execute(select(func.count()).select_from(CURSOGR)).scalar()
        client.close()
    except Exception as exc:
        message = str(exc)
        hint = next((h for code, h in HINTS.items() if code in message), None)
        print(f"FAILED: {type(exc).__name__}: {message.splitlines()[0][:300]}", file=sys.stderr)
        if hint:
            print(f"hint: {hint}", file=sys.stderr)
        return 1
    print(f"OK: connected to database {database}; CURSOGR has {courses} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
