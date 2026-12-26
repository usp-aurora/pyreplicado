from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from pyreplicado import Client
from pyreplicado.config import Settings

if TYPE_CHECKING:
    from pathlib import Path


def test_foreign_keys_in_dotenv_are_ignored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A consumer's .env holds its own settings too; they must not break ours.

    Consumers run pyreplicado from their own project directory, so the .env it
    reads is the consumer's, full of keys that are not PYREPLICADO_-prefixed.
    """
    (tmp_path / ".env").write_text(
        "DATABASE_URL=postgresql://app/db\nENVIRONMENT=development\nPYREPLICADO_MODE=fake\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PYREPLICADO_MODE", raising=False)

    settings = Settings()

    assert settings.mode == "fake"


def test_real_mode_without_a_url_names_the_missing_variable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)  # no .env here
    monkeypatch.delenv("PYREPLICADO_DATABASE_URL", raising=False)

    with pytest.raises(ValueError, match="PYREPLICADO_DATABASE_URL"):
        Client(mode="real")
