from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

import pytest
from sqlalchemy import text

from pyreplicado import Client


@pytest.fixture(scope="session")
def real_client() -> Generator[Client, None, None]:
    """
    A Client connected to the live Replicado MSSQL database.

    Requires PYREPLICADO_DATABASE_URL to be set (via .env or the shell).
    Skips automatically if the DB is unreachable so integration tests do not
    block CI pipelines that lack database access.

    Run integration tests explicitly:
        pytest -m integration
    """
    saved = os.environ.get("PYREPLICADO_MODE")
    os.environ["PYREPLICADO_MODE"] = "real"
    try:
        c = Client()
        with c.session() as s:
            s.execute(text("SELECT 1"))
    except Exception as exc:
        pytest.skip(f"Real database not reachable: {exc}")
    finally:
        # Restore mode so any later unit fixtures see the right default.
        if saved is None:
            os.environ.pop("PYREPLICADO_MODE", None)
        else:
            os.environ["PYREPLICADO_MODE"] = saved
    yield c
    c.close()
