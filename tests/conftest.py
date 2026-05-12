from __future__ import annotations

import os

import pytest

os.environ.setdefault("PYREPLICADO_MODE", "fake")
os.environ.setdefault("PYREPLICADO_FAKE_ROWS", "50")
os.environ.setdefault("PYREPLICADO_FAKE_SEED", "42")

from pyreplicado import Client


@pytest.fixture(scope="session")
def client() -> Client:
    """
    A single Client instance shared across the test session.
    Fake mode creates the DB and seeds it once per session.
    """
    return Client()
