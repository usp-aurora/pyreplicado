from __future__ import annotations

from typing import TYPE_CHECKING

from pyreplicado.config import Settings

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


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
