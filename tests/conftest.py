from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

import pytest

os.environ.setdefault("PYREPLICADO_MODE", "fake")
os.environ.setdefault("PYREPLICADO_FAKE_ROWS", "50")
os.environ.setdefault("PYREPLICADO_FAKE_SEED", "42")

from pyreplicado import Client


@pytest.fixture(scope="session")
def client() -> Generator[Client, None, None]:
    """
    A single fake-mode Client shared across the unit test session.
    Disposed on teardown to avoid ResourceWarning on the in-memory SQLite DB.
    """
    c = Client()
    yield c
    c.close()
