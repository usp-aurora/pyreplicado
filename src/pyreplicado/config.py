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
        description=(
            "Required when mode=real. "
            "Example: mssql+pyodbc://user:pass@host/replicado?driver=ODBC+Driver+17+for+SQL+Server"
        ),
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
        description="Random seed for reproducible fake data. Set to a fixed value in tests.",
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
