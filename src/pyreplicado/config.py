from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PYREPLICADO_",
        env_file=".env",
        env_file_encoding="utf-8",
        # The consumer's .env is shared with its own application settings, so it
        # will contain keys that are not ours. Ignore them instead of raising:
        # only PYREPLICADO_-prefixed keys are ours to validate.
        extra="ignore",
    )

    mode: Literal["real", "fake"] = Field(
        default="real",
        description="'real' connects to Replicado. 'fake' uses in-memory SQLite.",
    )

    # Real mode
    database_url: SecretStr | None = Field(
        default=None,
        description=(
            "Required when mode=real. "
            "Example: mssql+pyodbc://user:pass@host/replicado?driver=ODBC+Driver+17+for+SQL+Server"
        ),
    )
    pool_size: int = Field(default=5, ge=1, le=50)
    max_overflow: int = Field(default=10, ge=0)

    # Shared
    sql_echo: bool = Field(
        default=False,
        description="Log all SQL statements to stdout. Never enable in production.",
    )
