"""
Factory-boy factories for seeding pyreplicado's fake mode (PYREPLICADO_MODE=fake).

Each factory maps to one SQLAlchemy model in pyreplicado.schema and generates realistic
Brazilian university data using pt_BR Faker. They are used by seed_all() to populate an
in-memory SQLite database so the Client can be exercised without a live MSSQL connection.

Trailing-space note: many string literals here look oddly padded (e.g. "ALUNOGR                  ").
This is intentional. The live Replicado database uses MSSQL CHAR(n) columns, which always
right-pad stored values to their declared fixed width. Fake values must match that shape so
that equality checks, .strip() calls, and any other code that runs against real DB output
also works correctly in fake mode.
"""

from __future__ import annotations

import decimal
import random
from typing import TYPE_CHECKING

import factory
import factory.alchemy
from factory.declarations import LazyAttribute, LazyFunction, SelfAttribute, Sequence
from faker import Faker
from sqlalchemy.orm import Session

if TYPE_CHECKING:
    from sqlalchemy import Engine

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
)

fake = Faker("pt_BR")

_COLEGIADO_NOME_PREFIXES: dict[str, str] = {
    "Câmara              ": "Câmara de",
    "Centro              ": "Centro de",
    "Comissão            ": "Comissão de",
    "Congregação         ": "Congregação da",
    "Conselho            ": "Conselho de",
    "Instituto Nacional  ": "Instituto Nacional de",
    "Laboratório         ": "Laboratório de",
    "Núcleo de Apoio     ": "Núcleo de Apoio em",
    "Pró-Reitoria        ": "Pró-Reitoria de",
}

_COLEGIADO_TEMAS = [
    "Assuntos Discentes",
    "Cultura e Extensão",
    "Extensão Universitária",
    "Gestão de Pessoas",
    "Graduação",
    "Inclusão e Pertencimento",
    "Inovação e Transferência de Tecnologia",
    "Pesquisa",
    "Pós-Graduação",
    "Relações Internacionais",
]

_COURSE_NAMES = [
    "Bacharelado em Administração",
    "Bacharelado em Arquitetura e Urbanismo",
    "Bacharelado em Biologia",
    "Bacharelado em Ciência da Computação",
    "Bacharelado em Direito",
    "Bacharelado em Economia",
    "Bacharelado em Engenharia Civil",
    "Bacharelado em Engenharia Elétrica",
    "Bacharelado em Engenharia Mecânica",
    "Bacharelado em Farmácia",
    "Bacharelado em Filosofia",
    "Bacharelado em Física",
    "Bacharelado em História",
    "Bacharelado em Letras",
    "Bacharelado em Matemática",
    "Bacharelado em Medicina",
    "Bacharelado em Nutrição",
    "Bacharelado em Psicologia",
    "Bacharelado em Química",
    "Licenciatura em Biologia",
    "Licenciatura em Física",
    "Licenciatura em História",
    "Licenciatura em Letras",
    "Licenciatura em Matemática",
]

_DIS_PREFIXES = [
    "ACA",
    "ACE",
    "ACH",
    "BCB",
    "BIB",
    "CCM",
    "EDA",
    "EDM",
    "FIS",
    "FLF",
    "FLO",
    "GEO",
    "MAC",
    "MAE",
    "MAP",
    "MAT",
    "QBQ",
    "QFL",
]

_DISCIPLINE_NAMES = [
    "ÁLGEBRA LINEAR E APLICAÇÕES",
    "ALGORITMOS E ESTRUTURAS DE DADOS I",
    "ALGORITMOS E ESTRUTURAS DE DADOS II",
    "ANÁLISE REAL",
    "ANATOMIA HUMANA I",
    "BANCO DE DADOS",
    "BIOQUÍMICA GERAL",
    "CÁLCULO I",
    "CÁLCULO II",
    "CÁLCULO NUMÉRICO",
    "CIRCUITOS ELÉTRICOS I",
    "COMPILADORES",
    "ENGENHARIA DE SOFTWARE",
    "FILOSOFIA DA CIÊNCIA",
    "FÍSICA I",
    "FÍSICA II",
    "FISIOLOGIA GERAL",
    "GENÉTICA",
    "GEOMETRIA ANALÍTICA",
    "HISTÓRIA DA CIÊNCIA",
    "INGLÊS INSTRUMENTAL",
    "INTELIGÊNCIA ARTIFICIAL",
    "INTRODUÇÃO À COMPUTAÇÃO",
    "LABORATÓRIO DE FÍSICA EXPERIMENTAL",
    "LÍNGUA PORTUGUESA",
    "LÓGICA MATEMÁTICA",
    "MECÂNICA DOS SÓLIDOS",
    "METODOLOGIA CIENTÍFICA",
    "MÉTODOS NUMÉRICOS",
    "MICROBIOLOGIA GERAL",
    "ORGANIZAÇÃO E ARQUITETURA DE COMPUTADORES",
    "PROBABILIDADE E ESTATÍSTICA",
    "PROCESSAMENTO DE IMAGENS",
    "QUÍMICA GERAL",
    "REDES DE COMPUTADORES",
    "RESISTÊNCIA DOS MATERIAIS",
    "SINAIS E SISTEMAS",
    "SISTEMAS OPERACIONAIS",
    "TEORIA DOS GRAFOS",
    "TERMODINÂMICA",
]

_HAB_NAMES = [
    "Bacharel em Ciência da Computação",
    "Ênfase em Engenharia de Software",
    "Ênfase em Processamento de Imagens",
    "Ênfase em Redes e Sistemas Distribuídos",
    "Ênfase em Sistemas de Informação",
    "Habilitação em Ciências Atmosféricas",
    "Habilitação em Ecologia",
    "Habilitação em Oceanografia",
    "Opção Bioinformática",
    "Opção Matemática Aplicada",
]

_SIGCLG = [
    "CCEX        ",
    "CG          ",
    "CIP         ",
    "CPG         ",
    "NAP         ",
]

_TIPCLG = [
    "Câmara              ",
    "Centro              ",
    "Comissão            ",
    "Congregação         ",
    "Conselho            ",
    "Instituto Nacional  ",
    "Laboratório         ",
    "Núcleo de Apoio     ",
    "Pró-Reitoria        ",
]

_TIPTUR = [
    "Dispensa            ",
    "Prática             ",
    "Prática Vinculada   ",
    "Teórica             ",
    "Teórica Vinculada   ",
]

_TIPVIN = [
    "ALUMNI                   ",
    "ALUNOGR                  ",
    "ALUNOPD                  ",
    "ALUNOPOS                 ",
    "BOLSISTAPESQUISA         ",
    "ESTAGIARIO               ",
    "EXTERNO                  ",
    "PESQUISADORCOLAB         ",
    "PROFVISITANTE            ",
    "SERVIDOR                 ",
]


class BaseFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        sqlalchemy_session_persistence = "commit"


class COLEGIADOFactory(BaseFactory):
    class Meta:
        model = COLEGIADO

    codclg = Sequence(lambda n: n + 1)
    sglclg = LazyFunction(lambda: random.choice(_SIGCLG))
    tipclg = LazyFunction(lambda: random.choice(_TIPCLG))
    nomclg = LazyAttribute(
        lambda o: (
            f"{_COLEGIADO_NOME_PREFIXES.get(o.tipclg, 'Comissão de')}"
            f" {random.choice(_COLEGIADO_TEMAS)}"
        )
    )
    dtacri = LazyFunction(lambda: fake.date_time_between(start_date="-30y", end_date="-1y"))
    dtainival = LazyFunction(lambda: fake.date_time_between(start_date="-30y", end_date="-1y"))
    artttm = LazyFunction(lambda: random.choice(["a ", "o "]))
    codundrsp = LazyFunction(lambda: random.randint(1, 99))


class CURRICULOGRFactory(BaseFactory):
    class Meta:
        model = CURRICULOGR

    codcrl = Sequence(lambda n: str(10200000000 + n).zfill(12)[:12])
    codcur = Sequence(lambda n: 1000 + n * 10)
    codhab = LazyFunction(lambda: random.randint(0, 5))
    dtainicrl = LazyFunction(lambda: fake.date_time_between(start_date="-20y", end_date="-3y"))
    dtafimcrl = LazyAttribute(
        lambda o: random.choice(
            [None, fake.date_time_between(start_date=o.dtainicrl, end_date="now")]
        )
    )
    duridlcur = LazyFunction(lambda: random.choice([4, 6, 8, 10]))
    durmaxcurusp = LazyFunction(lambda: random.choice([8, 10, 12, 14]))
    durmincurusp = LazyFunction(lambda: random.choice([4, 6, 8]))
    cgahorobgaul = LazyFunction(lambda: random.choice([1800, 2400, 3000]))
    cgahortot = LazyFunction(lambda: random.choice([3360, 4200, 5040]))
    sitcrl = LazyFunction(lambda: random.choice(["AT", "DT", "EN", None]))


class CURSOGRFactory(BaseFactory):
    class Meta:
        model = CURSOGR
        exclude = ("_area_choice",)

    codcur = Sequence(lambda n: 1000 + n * 10)
    codclg = 1
    sglclg = LazyFunction(lambda: "CG          ")
    nomcur = LazyFunction(lambda: random.choice(_COURSE_NAMES))
    nomabv = SelfAttribute("nomcur")
    dtaatvcur = LazyFunction(lambda: fake.date_time_between(start_date="-40y", end_date="-1y"))
    dtadtvcur = LazyAttribute(
        lambda o: random.choice(
            [None, fake.date_time_between(start_date=o.dtaatvcur, end_date="now")]
        )
    )
    dtainival = LazyAttribute(lambda o: fake.date_time_between(start_date=o.dtaatvcur))
    tipcur = LazyFunction(lambda: random.choice(["S", "A", "Q"]))
    totvag = LazyFunction(lambda: random.choice([30, 40, 50, 60, 80, 100]))
    _area_choice = LazyFunction(lambda: random.choice(["bio", "hum", "exa", None]))
    staarecurbio = LazyAttribute(lambda o: "B" if o._area_choice == "bio" else None)
    staarecurhum = LazyAttribute(lambda o: "H" if o._area_choice == "hum" else None)
    staarecurexa = LazyAttribute(lambda o: "E" if o._area_choice == "exa" else None)


class DISCIPLINAGRFactory(BaseFactory):
    class Meta:
        model = DISCIPLINAGR

    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    nomdis = Sequence(
        lambda n: (
            _DISCIPLINE_NAMES[n % len(_DISCIPLINE_NAMES)]
            + (f" {n // len(_DISCIPLINE_NAMES) + 1}" if n >= len(_DISCIPLINE_NAMES) else "")
        )
    )
    creaul = LazyFunction(lambda: random.randint(1, 6))
    cretrb = LazyFunction(lambda: random.randint(0, 4))
    dtaatvdis = LazyFunction(lambda: fake.date_time_between(start_date="-30y", end_date="-1y"))
    dtadtvdis = LazyAttribute(
        lambda o: random.choice(
            [None, fake.date_time_between(start_date=o.dtaatvdis, end_date="now")]
        )
    )
    objdis = LazyAttribute(lambda o: f"Objetivo de {o.nomdis}")
    pgmdis = LazyAttribute(lambda o: f"Programa de {o.nomdis}")
    tipdis = LazyFunction(lambda: random.choice(["A", "S", "Q"]))
    staofesgdavl = "S"
    stapmdcfthor = "S"


class GRADECURRICULARFactory(BaseFactory):
    class Meta:
        model = GRADECURRICULAR

    codcrl = Sequence(lambda n: str(10200000000 + n).zfill(12)[:12])
    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    numsemidl = LazyFunction(lambda: random.randint(1, 10))
    tipobg = LazyFunction(lambda: random.choice(["C", "L", "O"]))


class HABILITACAOGRFactory(BaseFactory):
    class Meta:
        model = HABILITACAOGR

    codcur = Sequence(lambda n: 1000 + n * 10)
    codhab = Sequence(lambda n: n % 5)
    tiphab = LazyFunction(lambda: random.choice(["U", "H", "O", "E"]))
    numvaghab = LazyFunction(lambda: random.choice([30, 40, 50, 60, 80]))
    dtaatvhab = LazyFunction(lambda: fake.date_time_between(start_date="-30y", end_date="-1y"))
    dtadtvhab = LazyAttribute(
        lambda o: random.choice(
            [None, fake.date_time_between(start_date=o.dtaatvhab, end_date="now")]
        )
    )
    nomhab = Sequence(lambda n: _HAB_NAMES[n % len(_HAB_NAMES)])
    perhab = LazyFunction(lambda: random.choice(["Integral", "Noturno", "Diurno"]))


class HISTESCOLARGRFactory(BaseFactory):
    class Meta:
        model = HISTESCOLARGR

    codpes = Sequence(lambda n: 1000000 + n)
    codpgm = 1
    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    codtur = LazyFunction(lambda: f"{random.randint(2010, 2024)}{random.randint(100, 999)}"[:7])
    dtacrihst = LazyFunction(lambda: fake.date_time_between(start_date="-10y", end_date="now"))
    stamtr = LazyFunction(lambda: random.choice(["E", "I", "M", "P", "R"]))
    rstfim = LazyFunction(lambda: random.choice(["A ", "D ", "RA", "RF", "RN", "T ", None]))
    notfim = LazyAttribute(
        lambda o: (
            None
            if o.rstfim is None or o.rstfim.strip() == "T"
            else decimal.Decimal(str(round(random.uniform(0, 10), 2)))
        )
    )
    frqfim = LazyAttribute(
        lambda o: (
            None
            if o.rstfim is None or o.rstfim.strip() == "T"
            else decimal.Decimal(str(round(random.uniform(0, 100), 2)))
        )
    )
    discrl = LazyFunction(lambda: random.choice(["C", "L", "N", "O"]))


class MINISTRANTEFactory(BaseFactory):
    class Meta:
        model = MINISTRANTE

    codpes = Sequence(lambda n: 2000000 + n)
    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    codtur = LazyFunction(lambda: f"{random.randint(2010, 2024)}{random.randint(100, 999)}"[:7])
    codperhor = decimal.Decimal(1)
    diasmnocp = LazyFunction(lambda: random.choice(["seg", "ter", "qua", "qui", "sex"]))
    dtainiocp = LazyFunction(lambda: fake.date_time_between(start_date="-2y", end_date="now"))
    dtainiaul = SelfAttribute("dtainiocp")
    dtafimaul = LazyAttribute(
        lambda o: fake.date_time_between(start_date=o.dtainiocp, end_date="now")
    )
    stamis = LazyFunction(lambda: random.choice(["N", "A"]))


class PERIODOHORARIOFactory(BaseFactory):
    class Meta:
        model = PERIODOHORARIO

    codperhor = Sequence(lambda n: decimal.Decimal(n + 1))
    horent = LazyFunction(lambda: f"{random.randint(7, 20):02d}:{random.choice(['00', '30'])}")
    horsai = LazyAttribute(
        lambda o: (lambda h, m, dur: f"{h + dur:02d}:{m:02d}")(
            int(o.horent[:2]), int(o.horent[3:]), random.choice([1, 2, 3, 4])
        )
    )
    horiniitv = "00:00"
    horfimitv = "00:00"


class REQUISITOGRFactory(BaseFactory):
    class Meta:
        model = REQUISITOGR

    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    codcur = Sequence(lambda n: 1000 + n * 10)
    codhab = LazyFunction(lambda: random.randint(0, 5))
    numgrpreq = LazyFunction(lambda: random.randint(1, 3))
    coddisreq = Sequence(
        lambda n: f"{_DIS_PREFIXES[(n + 5) % len(_DIS_PREFIXES)]}{n + 2000:04d}"[:7]
    )
    verdisreq = 1
    tipreq = LazyFunction(lambda: random.choice(["CR", "PR", "S "]))
    stamtrrcp = LazyFunction(lambda: random.choice(["N", "S"]))


class TURMAGRFactory(BaseFactory):
    class Meta:
        model = TURMAGR

    coddis = Sequence(lambda n: f"{_DIS_PREFIXES[n % len(_DIS_PREFIXES)]}{n + 1000:04d}"[:7])
    verdis = 1
    codtur = LazyFunction(lambda: f"{random.randint(2010, 2024)}{random.randint(100, 999)}"[:7])
    tiptur = LazyFunction(lambda: random.choice(_TIPTUR))
    numvagtur = LazyFunction(lambda: random.randint(0, 60))
    tipmtr = LazyFunction(lambda: random.choice(["N", "Q", "C", "I"]))
    statur = LazyFunction(lambda: random.choice(["A", "D", "C", None]))
    staturati = LazyFunction(lambda: random.choice(["F", "M", None]))
    staofesgdavl = "S"
    dtainitur = LazyFunction(lambda: fake.date_time_between(start_date="-5y", end_date="-1d"))
    dtafimtur = LazyAttribute(
        lambda o: (
            random.choice([None, fake.date_time_between(start_date=o.dtainitur, end_date="now")])
            if o.dtainitur
            else None
        )
    )
    cgahorteo = LazyFunction(lambda: random.choice([0, 30, 60, 90, 120]))
    cgahorpra = LazyFunction(lambda: random.choice([0, 15, 30, 45, 60]))
    numvagturcpl = LazyFunction(lambda: random.randint(0, 10))
    numins = LazyFunction(lambda: random.randint(0, 60))
    nummtr = LazyFunction(lambda: random.randint(0, 60))


class VINCULOPESSOAUSPFactory(BaseFactory):
    class Meta:
        model = VINCULOPESSOAUSP

    codpes = Sequence(lambda n: 3000000 + n)
    numseqpes = 0
    tipvin = LazyFunction(lambda: random.choice(_TIPVIN))
    dtainivin = LazyFunction(lambda: fake.date_time_between(start_date="-20y", end_date="now"))
    sitatl = LazyFunction(lambda: random.choice(["A", "D", "P"]))
    dtainisitatl = SelfAttribute("dtainivin")
    stabcocadvin = LazyFunction(lambda: random.choice(["C", "F", "M", "O", "S"]))
    nompes = LazyFunction(lambda: fake.name())
    nompesfon = LazyAttribute(lambda o: o.nompes.upper() if o.nompes else None)  # TODO
    codund = LazyFunction(lambda: random.randint(1, 99))
    codcurgrd: int | None = None
    codhab: int | None = None


def seed_all(engine: Engine, *, rows_per_table: int = 100, seed: int | None = None) -> None:
    """
    Seeds all tables with factory-generated fake data.
    Called internally by Client when PYREPLICADO_MODE=fake.
    Not part of the public API.
    """
    if seed is not None:
        random.seed(seed)
        Faker.seed(seed)

    all_factories = [
        COLEGIADOFactory,
        CURSOGRFactory,
        HABILITACAOGRFactory,
        CURRICULOGRFactory,
        DISCIPLINAGRFactory,
        GRADECURRICULARFactory,
        PERIODOHORARIOFactory,
        TURMAGRFactory,
        VINCULOPESSOAUSPFactory,
        HISTESCOLARGRFactory,
        MINISTRANTEFactory,
        REQUISITOGRFactory,
    ]

    with Session(engine) as session:
        for f in all_factories:
            f._meta.sqlalchemy_session = session

        # COLEGIADO
        n_clg = max(3, rows_per_table // 5)
        colegiados = [COLEGIADOFactory.create(codclg=i + 1) for i in range(n_clg)]

        # CURSOGR
        cursos = []
        for i in range(rows_per_table):
            clg = random.choice(colegiados)
            cursos.append(
                CURSOGRFactory.create(
                    codcur=1000 + i * 10,
                    codclg=clg.codclg,
                    sglclg=clg.sglclg,
                )
            )

        # HABILITACAOGR
        habilitacoes: list[HABILITACAOGR] = []
        for curso in cursos:
            for codhab in range(random.randint(1, 3)):
                habilitacoes.append(
                    HABILITACAOGRFactory.create(
                        codcur=curso.codcur,
                        codhab=codhab,
                        nomhab=_HAB_NAMES[codhab % len(_HAB_NAMES)],
                    )
                )

        # CURRICULOGR
        curriculos = []
        for i in range(rows_per_table):
            hab = random.choice(habilitacoes)
            codcrl = f"{hab.codcur:04d}{i:08d}"[:12]
            curriculos.append(
                CURRICULOGRFactory.create(
                    codcrl=codcrl,
                    codcur=hab.codcur,
                    codhab=hab.codhab,
                )
            )

        # DISCIPLINAGR
        disciplinas = []
        for i in range(rows_per_table):
            prefix = _DIS_PREFIXES[i % len(_DIS_PREFIXES)]
            coddis = f"{prefix}{i + 1000:04d}"[:7]
            disciplinas.append(DISCIPLINAGRFactory.create(coddis=coddis, verdis=1))

        # GRADECURRICULAR
        used_grade: set[tuple[str, str, int]] = set()
        i = 0
        while i < rows_per_table:
            crl = random.choice(curriculos)
            dis = random.choice(disciplinas)
            key = (crl.codcrl, dis.coddis, dis.verdis)
            if key in used_grade:
                continue
            i += 1
            used_grade.add(key)
            GRADECURRICULARFactory.create(
                codcrl=crl.codcrl,
                coddis=dis.coddis,
                verdis=dis.verdis,
            )

        # PERIODOHORARIO
        periodos = PERIODOHORARIOFactory.create_batch(max(10, rows_per_table // 5))

        # TURMAGR
        used_turmas: set[tuple[str, int, str]] = set()
        turmas = []
        i = 0
        while i < rows_per_table:
            dis = random.choice(disciplinas)
            codtur = f"{random.randint(2010, 2024)}{random.randint(100, 999)}"[:7]
            key = (dis.coddis, dis.verdis, codtur)
            if key in used_turmas:
                continue
            i += 1
            used_turmas.add(key)
            turmas.append(
                TURMAGRFactory.create(coddis=dis.coddis, verdis=dis.verdis, codtur=codtur)
            )

        # VINCULOPESSOAUSP
        n_students = rows_per_table - (rows_per_table // 10)
        vinculos: list[VINCULOPESSOAUSP] = []

        for i in range(n_students):
            hab = random.choice(habilitacoes)
            vinculos.append(
                VINCULOPESSOAUSPFactory.create(
                    codpes=1000000 + i,
                    codund=random.randint(1, 99),
                    tipvin="ALUNOGR                  ",
                    codcurgrd=hab.codcur,
                    codhab=hab.codhab,
                )
            )

        for i in range(rows_per_table - n_students):
            vinculos.append(
                VINCULOPESSOAUSPFactory.create(
                    codpes=2000000 + i,
                    codund=random.randint(1, 99),
                    tipvin="SERVIDOR                 ",
                    codcurgrd=None,
                    codhab=None,
                )
            )

        student_codpes = [v.codpes for v in vinculos if v.tipvin.strip() == "ALUNOGR"]
        instructor_codpes = [v.codpes for v in vinculos if v.tipvin.strip() == "SERVIDOR"]

        # HISTESCOLARGR
        used_hist: set[tuple[int, str, int, str]] = set()
        for _ in range(rows_per_table):
            turma = random.choice(turmas)
            codpes = random.choice(student_codpes)
            key = (codpes, turma.coddis, turma.verdis, turma.codtur)
            if key in used_hist:
                continue
            used_hist.add(key)
            HISTESCOLARGRFactory.create(
                codpes=codpes,
                codpgm=1,
                coddis=turma.coddis,
                verdis=turma.verdis,
                codtur=turma.codtur,
            )

        # MINISTRANTE
        used_minis: set[tuple[int, str, int, str]] = set()
        i = 0
        while i < rows_per_table:
            turma = random.choice(turmas)
            periodo = random.choice(periodos)
            codpes = random.choice(instructor_codpes)
            simple_key = (codpes, turma.coddis, turma.verdis, turma.codtur)
            if simple_key in used_minis:
                continue
            i += 1
            used_minis.add(simple_key)
            MINISTRANTEFactory.create(
                codpes=codpes,
                coddis=turma.coddis,
                verdis=turma.verdis,
                codtur=turma.codtur,
                codperhor=periodo.codperhor,
            )

        # REQUISITOGR
        used_reqs: set[tuple[str, int, int, int, int, str, int]] = set()
        i = 0
        while i < rows_per_table:
            dis = random.choice(disciplinas)
            disreq = random.choice(disciplinas)
            if dis.coddis == disreq.coddis:
                continue
            hab = random.choice(habilitacoes)
            numgrpreq = random.randint(1, 3)
            key = (
                dis.coddis,
                dis.verdis,
                hab.codcur,
                hab.codhab,
                numgrpreq,
                disreq.coddis,
                disreq.verdis,
            )
            if key in used_reqs:
                continue
            i += 1
            used_reqs.add(key)
            REQUISITOGRFactory.create(
                coddis=dis.coddis,
                verdis=dis.verdis,
                codcur=hab.codcur,
                codhab=hab.codhab,
                numgrpreq=numgrpreq,
                coddisreq=disreq.coddis,
                verdisreq=disreq.verdis,
            )
