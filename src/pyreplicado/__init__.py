from sqlalchemy import and_, or_, select

from pyreplicado.client import Client
from pyreplicado.schema import (
    Base,
    CAMPUS,
    COLEGIADO,
    CURRICULOGR,
    CURSOGR,
    DISCIPLINAGR,
    ENDUSP,
    GRADECURRICULAR,
    HISTESCOLARGR,
    MINISTRANTE,
    PERIODOHORARIO,
    REQUISITOGR,
    TURMAGR,
    UNIDADE,
    VINCULOPESSOAUSP,
)

__all__ = [
    "Base",
    "CAMPUS",
    "Client",
    "COLEGIADO",
    "CURRICULOGR",
    "CURSOGR",
    "DISCIPLINAGR",
    "ENDUSP",
    "GRADECURRICULAR",
    "HISTESCOLARGR",
    "MINISTRANTE",
    "PERIODOHORARIO",
    "REQUISITOGR",
    "TURMAGR",
    "UNIDADE",
    "VINCULOPESSOAUSP",
    "and_",
    "or_",
    "select",
]
