from sqlalchemy import *  # noqa: F403
from sqlalchemy.orm import aliased

from pyreplicado.client import Client
from pyreplicado.schema import (
    COLEGIADO,
    CURRICULOGR,
    CURSOGR,
    DISCIPLINAGR,
    GRADECURRICULAR,
    HABILITACAOGR,
    HISTESCOLARGR,
    MINISTRANTE,
    PERIODOHORARIO,
    REQUISITOGR,
    TURMAGR,
    VINCULOPESSOAUSP,
    Base,
    all_models,
)

__all__ = [
    "COLEGIADO",
    "CURRICULOGR",
    "CURSOGR",
    "DISCIPLINAGR",
    "GRADECURRICULAR",
    "HABILITACAOGR",
    "HISTESCOLARGR",
    "MINISTRANTE",
    "PERIODOHORARIO",
    "REQUISITOGR",
    "TURMAGR",
    "VINCULOPESSOAUSP",
    "Base",
    "Client",
    "aliased",
    "all_models",
]
