import datetime
import decimal

from sqlalchemy import (
    CHAR,
    DECIMAL,
    TEXT,
    DateTime,
    Integer,
    Numeric,
    PrimaryKeyConstraint,
    SmallInteger,
    String,
)
from sqlalchemy.dialects.mssql import SMALLDATETIME, TIMESTAMP, TINYINT
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class COLEGIADO(Base):
    __tablename__ = "COLEGIADO"
    __table_args__ = (PrimaryKeyConstraint("codclg", "sglclg", name="inxcolegiado1"),)

    codclg: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    sglclg: Mapped[str] = mapped_column(CHAR(12, "Latin1_General_CS_AS"), primary_key=True)
    tipclg: Mapped[str] = mapped_column(CHAR(20, "Latin1_General_CS_AS"), nullable=False)
    nomclg: Mapped[str] = mapped_column(String(180, "Latin1_General_CS_AS"), nullable=False)
    dtacri: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    dtainival: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    codclgspe: Mapped[int | None] = mapped_column(SmallInteger)
    sglclgspe: Mapped[str | None] = mapped_column(CHAR(12, "Latin1_General_CS_AS"))
    bselgl: Mapped[str | None] = mapped_column(String(60, "Latin1_General_CS_AS"))
    numpro: Mapped[str | None] = mapped_column(CHAR(11, "Latin1_General_CS_AS"))
    dtaexo: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    epfatb: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    codema: Mapped[str | None] = mapped_column(String(80, "Latin1_General_CS_AS"))
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    nomabvclg: Mapped[str | None] = mapped_column(String(20, "Latin1_General_CS_AS"))
    codundrsp: Mapped[int | None] = mapped_column(TINYINT)
    numtelref: Mapped[str | None] = mapped_column(CHAR(10, "Latin1_General_CS_AS"))
    idframcod: Mapped[str | None] = mapped_column(String(10, "Latin1_General_CS_AS"))
    numfaxref: Mapped[str | None] = mapped_column(CHAR(8, "Latin1_General_CS_AS"))
    codlocddd: Mapped[decimal.Decimal | None] = mapped_column(Numeric(5, 0))
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    artttm: Mapped[str | None] = mapped_column(CHAR(2, "Latin1_General_CS_AS"))
    numcde_co: Mapped[int | None] = mapped_column(SmallInteger)
    urlsieref: Mapped[str | None] = mapped_column(String(255, "Latin1_General_CS_AS"))
    staprp: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    nomabvclgigl: Mapped[str | None] = mapped_column(String(60, "Latin1_General_CS_AS"))
    nomabvclgepa: Mapped[str | None] = mapped_column(String(60, "Latin1_General_CS_AS"))
    nomabvclgfcs: Mapped[str | None] = mapped_column(String(60, "Latin1_General_CS_AS"))
    nomclgigl: Mapped[str | None] = mapped_column(String(180, "Latin1_General_CS_AS"))
    nomclgepa: Mapped[str | None] = mapped_column(String(180, "Latin1_General_CS_AS"))
    nomclgfcs: Mapped[str | None] = mapped_column(String(180, "Latin1_General_CS_AS"))
    stadplfoausp: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))


class CURRICULOGR(Base):
    __tablename__ = "CURRICULOGR"
    __table_args__ = (PrimaryKeyConstraint("codcrl", name="inxcurriculogr1"),)

    codcrl: Mapped[str] = mapped_column(CHAR(12, "Latin1_General_CS_AS"), primary_key=True)
    codcur: Mapped[int] = mapped_column(Integer, nullable=False)
    codhab: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dtainicrl: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimcrl: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    duridlcur: Mapped[int | None] = mapped_column(TINYINT)
    durmaxcurusp: Mapped[int | None] = mapped_column(TINYINT)
    durmincurusp: Mapped[int | None] = mapped_column(TINYINT)
    cgaoptcpltrb: Mapped[int | None] = mapped_column(SmallInteger)
    cgahorobgaul: Mapped[int | None] = mapped_column(SmallInteger)
    cgahorobgtrb: Mapped[int | None] = mapped_column(SmallInteger)
    cgaoptcplaul: Mapped[int | None] = mapped_column(SmallInteger)
    cgaoptlreaul: Mapped[int | None] = mapped_column(SmallInteger)
    cgahortot: Mapped[int | None] = mapped_column(SmallInteger)
    cgahorobgeto: Mapped[int | None] = mapped_column(SmallInteger)
    durmaxcfe: Mapped[int | None] = mapped_column(TINYINT)
    durmincfe: Mapped[int | None] = mapped_column(TINYINT)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    cgaoptlretrb: Mapped[int | None] = mapped_column(SmallInteger)
    obscrl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    numpro: Mapped[str | None] = mapped_column(CHAR(11, "Latin1_General_CS_AS"))
    sitcrl: Mapped[str | None] = mapped_column(CHAR(2, "Latin1_General_CS_AS"))
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    cgahorobgaac: Mapped[int | None] = mapped_column(SmallInteger)
    pctaac: Mapped[decimal.Decimal | None] = mapped_column(DECIMAL(5, 2))
    staadaavlcev: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    cgahortotatvext: Mapped[int | None] = mapped_column(SmallInteger)
    totcgahoraexcrl: Mapped[int | None] = mapped_column(SmallInteger)
    totcgahoraexopt: Mapped[int | None] = mapped_column(SmallInteger)


class CURSOGR(Base):
    __tablename__ = "CURSOGR"
    __table_args__ = (PrimaryKeyConstraint("codcur", name="inxcursogr1"),)

    codcur: Mapped[int] = mapped_column(Integer, primary_key=True)
    codclg: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    sglclg: Mapped[str] = mapped_column(CHAR(12, "Latin1_General_CS_AS"), nullable=False)
    dtaatvcur: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    tipcur: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    nomcur: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomabv: Mapped[str | None] = mapped_column(String(50, "Latin1_General_CS_AS"))
    dtaprpcur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtacricur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtadtvcur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaapr1: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaapr2: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaapr3: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaapr4: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaapr5: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtaaprcee: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    bselglcee: Mapped[str | None] = mapped_column(String(10, "Latin1_General_CS_AS"))
    dtaaprmec: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    bselglmec: Mapped[str | None] = mapped_column(String(10, "Latin1_General_CS_AS"))
    staarecurbio: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staarecurhum: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staarecurexa: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    objcur: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    totvag: Mapped[int | None] = mapped_column(SmallInteger)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    nomcurdpl: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    dtainival: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    staensdtc: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    nomcurigl: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomcurepa: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomcurfcs: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomcurdpligl: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomcurdplepa: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    nomcurdplfcs: Mapped[str | None] = mapped_column(String(100, "Latin1_General_CS_AS"))
    staprjpegcur: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stapsudtzcrl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    urldtzcrl: Mapped[str | None] = mapped_column(String(255, "Latin1_General_CS_AS"))
    jussemdtzcrl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    numseqendclg: Mapped[int | None] = mapped_column(TINYINT)


class DISCIPLINAGR(Base):
    __tablename__ = "DISCIPLINAGR"
    __table_args__ = (PrimaryKeyConstraint("coddis", "verdis", name="inxdisciplinagr1"),)

    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    nomdis: Mapped[str] = mapped_column(String(240, "Latin1_General_CS_AS"), nullable=False)
    creaul: Mapped[int | None] = mapped_column(TINYINT)
    cretrb: Mapped[int | None] = mapped_column(TINYINT)
    dtaatvdis: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtadtvdis: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    durdis: Mapped[int | None] = mapped_column(TINYINT)
    objdis: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    numvagdis: Mapped[int | None] = mapped_column(SmallInteger)
    numvagdiscpl: Mapped[int | None] = mapped_column(TINYINT)
    pgmdis: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    pgmrsudis: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    tipdis: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    cgahoreto: Mapped[int | None] = mapped_column(SmallInteger)
    staarecln: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    nomdisord: Mapped[str | None] = mapped_column(String(240, "Latin1_General_CS_AS"))
    cgahorlcn: Mapped[int | None] = mapped_column(SmallInteger)
    staofesgdavl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stapmdcfthor: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    cgaacdciecul: Mapped[int | None] = mapped_column(SmallInteger)
    numpro: Mapped[str | None] = mapped_column(CHAR(11, "Latin1_General_CS_AS"))
    nomdisepa: Mapped[str | None] = mapped_column(String(240, "Latin1_General_CS_AS"))
    objdisepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    pgmdisepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    pgmrsudisepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    nomdisigl: Mapped[str | None] = mapped_column(String(240, "Latin1_General_CS_AS"))
    objdisigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    pgmdisigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    pgmrsudisigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    sitdis: Mapped[str | None] = mapped_column(CHAR(2, "Latin1_General_CS_AS"))
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    codlinegr: Mapped[str | None] = mapped_column(CHAR(3, "Latin1_General_CS_AS"))
    stapsuatvani: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    ptccmseiaani: Mapped[str | None] = mapped_column(String(30, "Latin1_General_CS_AS"))
    dtainivalprp: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimvalprp: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    cgahoratvext: Mapped[int | None] = mapped_column(SmallInteger)
    grpavoatvext: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    objatvext: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    dscatvext: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    idcavlatvext: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    grpavoatvextigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    objatvextigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    dscatvextigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    idcavlatvextigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    grpavoatvextepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    objatvextepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    dscatvextepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    idcavlatvextepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    mtdens: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    mtdensigl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    mtdensepa: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    stavgmdid: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staetr: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dscatvpvs: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    staecvatvext: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))


class GRADECURRICULAR(Base):
    __tablename__ = "GRADECURRICULAR"
    __table_args__ = (
        PrimaryKeyConstraint("codcrl", "coddis", "verdis", name="inxgradecurricular1"),
    )

    codcrl: Mapped[str] = mapped_column(CHAR(12, "Latin1_General_CS_AS"), primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    numsemidl: Mapped[int] = mapped_column(TINYINT, nullable=False)
    tipobg: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    dtaincdis: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    jusaltgdecrl: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    cicdisgdecrl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    totstu: Mapped[int | None] = mapped_column(SmallInteger)


class HABILITACAOGR(Base):
    __tablename__ = "HABILITACAOGR"
    __table_args__ = (PrimaryKeyConstraint("codcur", "codhab", name="inxhabilitacaogr1"),)

    codcur: Mapped[int] = mapped_column(Integer, primary_key=True)
    codhab: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    dtaatvhab: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    tiphab: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    numvaghab: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dtadtvhab: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    nomhab: Mapped[str | None] = mapped_column(String(200, "Latin1_General_CS_AS"))
    perhab: Mapped[str | None] = mapped_column(String(10, "Latin1_General_CS_AS"))
    objhab: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    numsemopc: Mapped[int | None] = mapped_column(Integer)
    numcreopc: Mapped[int | None] = mapped_column(Integer)
    numvaghabcpl: Mapped[int | None] = mapped_column(TINYINT)
    numvaghabcvn: Mapped[int | None] = mapped_column(TINYINT)
    titccd: Mapped[str | None] = mapped_column(String(255, "Latin1_General_CS_AS"))
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    staaltcrl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    tipper: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    tipfinhab: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staofemst: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    titccdfem: Mapped[str | None] = mapped_column(String(255, "Latin1_General_CS_AS"))
    dtaapr_co: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    numporcee: Mapped[int | None] = mapped_column(SmallInteger)
    dtaporcee: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtapub_do: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtainival: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    nomhabigl: Mapped[str | None] = mapped_column(String(200, "Latin1_General_CS_AS"))
    nomhabepa: Mapped[str | None] = mapped_column(String(200, "Latin1_General_CS_AS"))
    nomhabfcs: Mapped[str | None] = mapped_column(String(200, "Latin1_General_CS_AS"))
    perhabigl: Mapped[str | None] = mapped_column(String(15, "Latin1_General_CS_AS"))
    perhabepa: Mapped[str | None] = mapped_column(String(15, "Latin1_General_CS_AS"))
    perhabfcs: Mapped[str | None] = mapped_column(String(15, "Latin1_General_CS_AS"))
    stapolensdtc: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stahabcpo: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    anoingexiaac: Mapped[int | None] = mapped_column(SmallInteger)
    stapmdaacspe: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stadpscgahorext: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    codaregerena: Mapped[int | None] = mapped_column(TINYINT)
    codareepfena: Mapped[int | None] = mapped_column(TINYINT)
    codaredtlena: Mapped[int | None] = mapped_column(SmallInteger)
    codrtuena: Mapped[str | None] = mapped_column(CHAR(7, "Latin1_General_CS_AS"))
    codine: Mapped[int | None] = mapped_column(Integer)
    stanaoptpena: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))


class HISTESCOLARGR(Base):
    __tablename__ = "HISTESCOLARGR"
    __table_args__ = (
        PrimaryKeyConstraint(
            "codpes", "codpgm", "coddis", "verdis", "codtur", name="inxhistescolargr1"
        ),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    codpgm: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    dtacrihst: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    stamtr: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    notfim: Mapped[decimal.Decimal | None] = mapped_column(DECIMAL(4, 2))
    notfim2: Mapped[decimal.Decimal | None] = mapped_column(DECIMAL(4, 2))
    frqfim: Mapped[decimal.Decimal | None] = mapped_column(DECIMAL(5, 2))
    rstfim: Mapped[str | None] = mapped_column(CHAR(2, "Latin1_General_CS_AS"))
    dtavalfim: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtavalfim2: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    discrl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    primtralu: Mapped[int | None] = mapped_column(TINYINT)
    stacrihstesc: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    aplori: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    numseqtur: Mapped[int | None] = mapped_column(TINYINT)
    aplorifrqnot: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtlstamtr: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    primtr: Mapped[int | None] = mapped_column(TINYINT)
    clsesmalutur: Mapped[int | None] = mapped_column(SmallInteger)
    stainsavlcev: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtavalavlcev: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    notavlcev: Mapped[decimal.Decimal | None] = mapped_column(DECIMAL(4, 2))
    jusalthstesc: Mapped[str | None] = mapped_column(String(500, "Latin1_General_CS_AS"))


class MINISTRANTE(Base):
    __tablename__ = "MINISTRANTE"
    __table_args__ = (
        PrimaryKeyConstraint(
            "codpes",
            "coddis",
            "verdis",
            "codtur",
            "codperhor",
            "diasmnocp",
            "dtainiocp",
            "dtainiaul",
            name="inxministrante1",
        ),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    codperhor: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), primary_key=True)
    diasmnocp: Mapped[str] = mapped_column(CHAR(3, "Latin1_General_CS_AS"), primary_key=True)
    dtainiocp: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, primary_key=True)
    dtainiaul: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, primary_key=True)
    stamis: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    dtafimaul: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)


class PERIODOHORARIO(Base):
    __tablename__ = "PERIODOHORARIO"
    __table_args__ = (PrimaryKeyConstraint("codperhor", name="inxperiodohorario1"),)

    codperhor: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), primary_key=True)
    horent: Mapped[str] = mapped_column(CHAR(5, "Latin1_General_CS_AS"), nullable=False)
    horsai: Mapped[str] = mapped_column(CHAR(5, "Latin1_General_CS_AS"), nullable=False)
    horiniitv: Mapped[str | None] = mapped_column(CHAR(5, "Latin1_General_CS_AS"))
    horfimitv: Mapped[str | None] = mapped_column(CHAR(5, "Latin1_General_CS_AS"))
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)


class REQUISITOGR(Base):
    __tablename__ = "REQUISITOGR"
    __table_args__ = (
        PrimaryKeyConstraint(
            "coddis",
            "verdis",
            "codcur",
            "codhab",
            "numgrpreq",
            "coddisreq",
            "verdisreq",
            name="inxrequisitogr1",
        ),
    )

    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codcur: Mapped[int] = mapped_column(Integer, primary_key=True)
    codhab: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    numgrpreq: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    coddisreq: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdisreq: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    tipreq: Mapped[str] = mapped_column(CHAR(2, "Latin1_General_CS_AS"), nullable=False)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    stamtrrcp: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtaultaltsta: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtacad: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[int | None] = mapped_column(Integer)


class TURMAGR(Base):
    __tablename__ = "TURMAGR"
    __table_args__ = (PrimaryKeyConstraint("coddis", "verdis", "codtur", name="inxturmagr1"),)

    coddis: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, "Latin1_General_CS_AS"), primary_key=True)
    tiptur: Mapped[str] = mapped_column(CHAR(20, "Latin1_General_CS_AS"), nullable=False)
    numvagtur: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dtainitur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimtur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    statur: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    cgahorteo: Mapped[int | None] = mapped_column(SmallInteger)
    cgahorpra: Mapped[int | None] = mapped_column(SmallInteger)
    tipmtr: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staofesgdavl: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    staturati: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtacritur: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    numvagturcpl: Mapped[int | None] = mapped_column(SmallInteger)
    numvagopt: Mapped[int | None] = mapped_column(SmallInteger)
    numvagecr: Mapped[int | None] = mapped_column(SmallInteger)
    numins: Mapped[int | None] = mapped_column(SmallInteger)
    numinscpl: Mapped[int | None] = mapped_column(SmallInteger)
    numinsopt: Mapped[int | None] = mapped_column(SmallInteger)
    numinsecr: Mapped[int | None] = mapped_column(SmallInteger)
    numpmtobg: Mapped[int | None] = mapped_column(SmallInteger)
    numpmtcpl: Mapped[int | None] = mapped_column(SmallInteger)
    numpmtopt: Mapped[int | None] = mapped_column(SmallInteger)
    numpmtecr: Mapped[int | None] = mapped_column(SmallInteger)
    nummtr: Mapped[int | None] = mapped_column(SmallInteger)
    nummtrturcpl: Mapped[int | None] = mapped_column(SmallInteger)
    nummtropt: Mapped[int | None] = mapped_column(SmallInteger)
    nummtrecr: Mapped[int | None] = mapped_column(SmallInteger)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    numvagoptlre: Mapped[int | None] = mapped_column(SmallInteger)
    numinsoptlre: Mapped[int | None] = mapped_column(SmallInteger)
    numpmtoptlre: Mapped[int | None] = mapped_column(SmallInteger)
    nummtroptlre: Mapped[int | None] = mapped_column(SmallInteger)
    obstur: Mapped[str | None] = mapped_column(String(500, "Latin1_General_CS_AS"))
    staexucslmtr: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    obsadctur: Mapped[str | None] = mapped_column(TEXT(16, "Latin1_General_CS_AS"))
    codlindis: Mapped[str | None] = mapped_column(CHAR(3, "Latin1_General_CS_AS"))


class VINCULOPESSOAUSP(Base):
    __tablename__ = "VINCULOPESSOAUSP"
    __table_args__ = (
        PrimaryKeyConstraint("codpes", "numseqpes", "tipvin", name="inxvinculopessoausp1"),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    numseqpes: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    tipvin: Mapped[str] = mapped_column(CHAR(25, "Latin1_General_CS_AS"), primary_key=True)
    dtainivin: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    sitatl: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    dtainisitatl: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    stabcocadvin: Mapped[str] = mapped_column(CHAR(1, "Latin1_General_CS_AS"), nullable=False)
    dtafimvin: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codund: Mapped[int | None] = mapped_column(TINYINT)
    codset: Mapped[int | None] = mapped_column(SmallInteger)
    codclg: Mapped[int | None] = mapped_column(SmallInteger)
    sglclg: Mapped[str | None] = mapped_column(CHAR(12, "Latin1_General_CS_AS"))
    codfusclgund: Mapped[int | None] = mapped_column(SmallInteger)
    numviactiusp: Mapped[int | None] = mapped_column(TINYINT)
    codctlemi: Mapped[str | None] = mapped_column(CHAR(35, "Latin1_General_CS_AS"))
    dtaemicti: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    codfncsrvhpt: Mapped[int | None] = mapped_column(Integer)
    tiping: Mapped[str | None] = mapped_column(CHAR(20, "Latin1_General_CS_AS"))
    sitoco: Mapped[str | None] = mapped_column(String(80, "Latin1_General_CS_AS"))
    dtainisitoco: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimsitoco: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    nivesc: Mapped[int | None] = mapped_column(TINYINT)
    codesc: Mapped[int | None] = mapped_column(TINYINT)
    grufor: Mapped[int | None] = mapped_column(TINYINT)
    stavrfsat: Mapped[int | None] = mapped_column(TINYINT)
    codcurgrd: Mapped[int | None] = mapped_column(Integer)
    codhab: Mapped[int | None] = mapped_column(SmallInteger)
    codare: Mapped[int | None] = mapped_column(Integer)
    nivpgm: Mapped[str | None] = mapped_column(CHAR(2, "Latin1_General_CS_AS"))
    numseqpgm: Mapped[int | None] = mapped_column(TINYINT)
    codsel: Mapped[int | None] = mapped_column(Integer)
    nomcaa: Mapped[str | None] = mapped_column(CHAR(30, "Latin1_General_CS_AS"))
    codcla: Mapped[int | None] = mapped_column(Integer)
    nomabvcla: Mapped[str | None] = mapped_column(CHAR(18, "Latin1_General_CS_AS"))
    nivgrupvm: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    codfnc: Mapped[int | None] = mapped_column(Integer)
    nomabvfnc: Mapped[str | None] = mapped_column(String(20, "Latin1_General_CS_AS"))
    tipfnc: Mapped[str | None] = mapped_column(String(30, "Latin1_General_CS_AS"))
    dtainisitfun: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    tipjor: Mapped[str | None] = mapped_column(CHAR(10, "Latin1_General_CS_AS"))
    tipmer: Mapped[str | None] = mapped_column(CHAR(4, "Latin1_General_CS_AS"))
    tipcon: Mapped[str | None] = mapped_column(CHAR(10, "Latin1_General_CS_AS"))
    dtainidctati: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimdctati: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    codpestem: Mapped[int | None] = mapped_column(Integer)
    gruprt: Mapped[str | None] = mapped_column(CHAR(15, "Latin1_General_CS_AS"))
    stadpdfol: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stadpdpenalm: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stadpd_hu: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    stadpdcch: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    dtainicms: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    dtafimcms: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    idforicms: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    codorgcms: Mapped[int | None] = mapped_column(Integer)
    stapsuacu: Mapped[str | None] = mapped_column(CHAR(1, "Latin1_General_CS_AS"))
    codorgacu: Mapped[int | None] = mapped_column(Integer)
    dtaultalt: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[bytes | None] = mapped_column(TIMESTAMP)
    dtavalctiusp: Mapped[datetime.datetime | None] = mapped_column(SMALLDATETIME)
    nompes: Mapped[str | None] = mapped_column(String(120, "Latin1_General_CS_AS"))
    nompesfon: Mapped[str | None] = mapped_column(String(120, "Latin1_General_CS_AS"))
    sitctousp: Mapped[str | None] = mapped_column(String(15, "Latin1_General_CS_AS"))
    nommdlceu: Mapped[str | None] = mapped_column(String(80, "Latin1_General_CS_AS"))
    codundfis: Mapped[int | None] = mapped_column(TINYINT)
    numseqendusp: Mapped[int | None] = mapped_column(TINYINT)
