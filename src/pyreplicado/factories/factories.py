from __future__ import annotations

import random

import factory
from faker import Faker
from sqlalchemy.orm import Session

from pyreplicado.schema import (
    CampusRow,
    ColegiadoRow,
    CurriculoGrRow,
    CursoGrRow,
    DisciplinaGrRow,
    EndUspRow,
    GradeCurricularRow,
    HistEscolarGrRow,
    MinistranteRow,
    PeriodoHorarioRow,
    RequisitoGrRow,
    TurmaGrRow,
    UnidadeRow,
    VinculoPessoaUspRow,
)

fake = Faker("pt_BR")


class BaseFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        sqlalchemy_session_persistence = "commit"


class CampusFactory(BaseFactory):
    class Meta:
        model = CampusRow

    codcam = factory.Sequence(lambda n: n + 1)
    nomcam = factory.LazyFunction(lambda: fake.city().upper())
    sglcam = factory.LazyFunction(lambda: fake.lexify("???").upper())


class UnidadeFactory(BaseFactory):
    class Meta:
        model = UnidadeRow

    codund = factory.Sequence(lambda n: n + 1)
    nomund = factory.LazyFunction(lambda: f"FACULDADE DE {fake.word().upper()}")
    sglund = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codcam = factory.SelfAttribute("campus.codcam")
    campus = factory.SubFactory(CampusFactory)


class ColegiadoFactory(BaseFactory):
    class Meta:
        model = ColegiadoRow

    codclg = factory.Sequence(lambda n: n + 1)
    nomclg = factory.LazyFunction(lambda: f"COLEGIADO DE {fake.word().upper()}")
    codund = None


class CursoGrFactory(BaseFactory):
    class Meta:
        model = CursoGrRow

    codcur = factory.Sequence(lambda n: str(55000 + n))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    nomcur = factory.LazyFunction(lambda: f"BACHARELADO EM {fake.job().upper()}")
    codund = None


class CurriculoGrFactory(BaseFactory):
    class Meta:
        model = CurriculoGrRow

    codcur = factory.Sequence(lambda n: str(55000 + n))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codcurriculogr = factory.LazyFunction(lambda: fake.lexify("???").upper())
    anocurriculogr = factory.LazyFunction(lambda: random.randint(2000, 2024))
    dtainicio = factory.LazyFunction(lambda: fake.date())
    dtafim = None


class DisciplinaGrFactory(BaseFactory):
    class Meta:
        model = DisciplinaGrRow

    coddis = factory.Sequence(lambda n: f"MAC{3000 + n:04d}")
    nomdis = factory.LazyFunction(lambda: fake.catch_phrase().upper())
    creaula = factory.LazyFunction(lambda: random.choice([2, 4, 6]))
    cretra = factory.LazyFunction(lambda: random.choice([2, 4]))
    codund = None


class GradeCurricularFactory(BaseFactory):
    class Meta:
        model = GradeCurricularRow

    codcur = factory.Sequence(lambda n: str(55000 + n))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codcurriculogr = factory.LazyFunction(lambda: fake.lexify("???").upper())
    coddis = factory.Sequence(lambda n: f"MAC{3000 + n:04d}")
    tipobgdis = factory.LazyFunction(lambda: random.choice(["OBR", "OPT", "ELE"]))
    numcreditos = factory.LazyFunction(lambda: random.choice([2, 4, 6, 8]))


class HistEscolarGrFactory(BaseFactory):
    class Meta:
        model = HistEscolarGrRow

    codpes = factory.Sequence(lambda n: 1000000 + n)
    coddis = factory.Sequence(lambda n: f"MAC{3000 + n:04d}")
    codtur = factory.Sequence(lambda n: n + 1)
    anomes = factory.LazyFunction(lambda: f"{random.randint(2020, 2024)}{random.randint(1, 2):02d}")
    notfnl = factory.LazyFunction(lambda: round(random.uniform(0, 10), 1))
    concep = factory.LazyFunction(lambda: random.choice(["A", "B", "C", "D", "E", None]))
    dtainimat = factory.LazyFunction(lambda: fake.date())
    dtafimmat = factory.LazyFunction(lambda: fake.date())


class MinistranteFactory(BaseFactory):
    class Meta:
        model = MinistranteRow

    codpes = factory.Sequence(lambda n: 2000000 + n)
    codtur = factory.Sequence(lambda n: n + 1)
    anomes = factory.LazyFunction(lambda: f"{random.randint(2020, 2024)}{random.randint(1, 2):02d}")
    nompes = factory.LazyFunction(lambda: fake.name().upper())
    codund = None


class PeriodoHorarioFactory(BaseFactory):
    class Meta:
        model = PeriodoHorarioRow

    codtur = factory.Sequence(lambda n: n + 1)
    anomes = factory.LazyFunction(lambda: f"{random.randint(2020, 2024)}{random.randint(1, 2):02d}")
    diased = factory.LazyFunction(lambda: random.choice(["SEG", "TER", "QUA", "QUI", "SEX"]))
    horini = factory.LazyFunction(
        lambda: f"{random.randint(7, 20):02d}:{random.choice(['00', '30'])}"
    )
    horfim = factory.LazyFunction(
        lambda: f"{random.randint(8, 22):02d}:{random.choice(['00', '30'])}"
    )
    codtipprd = factory.LazyFunction(lambda: random.choice(["TEORICA", "PRATICA", None]))


class RequisitoGrFactory(BaseFactory):
    class Meta:
        model = RequisitoGrRow

    codcur = factory.Sequence(lambda n: str(55000 + n))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codcurriculogr = factory.LazyFunction(lambda: fake.lexify("???").upper())
    coddis = factory.Sequence(lambda n: f"MAC{3000 + n:04d}")
    coddisreq = factory.Sequence(lambda n: f"MAC{4000 + n:04d}")
    tipreq = factory.LazyFunction(lambda: random.choice(["PRE", "IND", None]))


class TurmaGrFactory(BaseFactory):
    class Meta:
        model = TurmaGrRow

    codtur = factory.Sequence(lambda n: n + 1)
    anomes = factory.LazyFunction(lambda: f"{random.randint(2020, 2024)}{random.randint(1, 2):02d}")
    codcur = factory.LazyFunction(lambda: str(random.randint(55000, 55999)))
    codhab = factory.LazyFunction(lambda: fake.lexify("????").upper())
    codofg = factory.LazyFunction(lambda: fake.numerify("######"))
    coddis = None
    numvag = factory.LazyFunction(lambda: random.randint(20, 60))
    numvagofe = factory.LazyFunction(lambda: random.randint(0, 60))
    dtainicio = factory.LazyFunction(lambda: fake.date())
    dtafim = factory.LazyFunction(lambda: fake.date())


class VinculoPessoaUspFactory(BaseFactory):
    class Meta:
        model = VinculoPessoaUspRow

    codpes = factory.Sequence(lambda n: 1000000 + n)
    tipvinpesnam = factory.LazyFunction(lambda: random.choice(["ALUNO", "SERVIDOR", "DOCENTE"]))
    codund = factory.LazyFunction(lambda: random.randint(1, 99))
    nompes = factory.LazyFunction(lambda: fake.name().upper())
    dtainivin = factory.LazyFunction(lambda: fake.date())
    dtafimvin = None


class EndUspFactory(BaseFactory):
    class Meta:
        model = EndUspRow

    codpes = factory.Sequence(lambda n: 1000000 + n)
    tipend = factory.LazyFunction(lambda: random.choice(["RESIDENCIAL", "COMERCIAL"]))
    logend = factory.LazyFunction(lambda: fake.street_name().upper())
    numend = factory.LazyFunction(lambda: fake.building_number())
    cplend = None
    baired = factory.LazyFunction(lambda: fake.bairro().upper())
    cidend = factory.LazyFunction(lambda: fake.city().upper())
    estend = factory.LazyFunction(lambda: fake.estado_sigla())
    cepend = factory.LazyFunction(lambda: fake.postcode())
    dtaatuend = factory.LazyFunction(lambda: fake.date())


def seed_all(engine: object, *, rows_per_table: int = 100, seed: int | None = None) -> None:
    """
    Seeds all tables with factory-generated fake data.
    Called internally by Client when PYREPLICADO_MODE=fake.
    Not part of the public API.
    """
    if seed is not None:
        random.seed(seed)
        Faker.seed(seed)

    with Session(engine) as session:  # type: ignore[arg-type]
        for factory_cls in (
            CampusFactory,
            UnidadeFactory,
            ColegiadoFactory,
            CursoGrFactory,
            CurriculoGrFactory,
            DisciplinaGrFactory,
            GradeCurricularFactory,
            HistEscolarGrFactory,
            MinistranteFactory,
            PeriodoHorarioFactory,
            RequisitoGrFactory,
            TurmaGrFactory,
            VinculoPessoaUspFactory,
            EndUspFactory,
        ):
            factory_cls._meta.sqlalchemy_session = session  # type: ignore[attr-defined]

        CampusFactory.create_batch(max(1, rows_per_table // 10))
        UnidadeFactory.create_batch(max(1, rows_per_table // 5))
        ColegiadoFactory.create_batch(max(1, rows_per_table // 5))
        CursoGrFactory.create_batch(rows_per_table)
        CurriculoGrFactory.create_batch(rows_per_table)
        DisciplinaGrFactory.create_batch(rows_per_table)
        GradeCurricularFactory.create_batch(rows_per_table)
        HistEscolarGrFactory.create_batch(rows_per_table)
        MinistranteFactory.create_batch(rows_per_table)
        PeriodoHorarioFactory.create_batch(rows_per_table)
        RequisitoGrFactory.create_batch(rows_per_table)
        TurmaGrFactory.create_batch(rows_per_table)
        VinculoPessoaUspFactory.create_batch(rows_per_table)
        EndUspFactory.create_batch(rows_per_table)
