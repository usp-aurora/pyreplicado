from typing import Optional
import datetime
import decimal

from sqlalchemy import CHAR, DECIMAL, DateTime, Integer, Numeric, PrimaryKeyConstraint, SmallInteger, String, TEXT
from sqlalchemy.dialects.mssql import SMALLDATETIME, TIMESTAMP, TINYINT
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass


class CAMPUS(Base):
    __tablename__ = 'CAMPUS'
    __table_args__ = (
        PrimaryKeyConstraint('codcam', 'numpticam', name='inxcampus1'),
    )

    codcam: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    numpticam: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codloc: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), nullable=False)
    nomcam: Mapped[str] = mapped_column(String(60, 'Latin1_General_CS_AS'), nullable=False)
    nomofccam: Mapped[str] = mapped_column(String(100, 'Latin1_General_CS_AS'), nullable=False)
    stacam: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    sglpticam: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    aretrn: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(15, 2))
    nomofccamigl: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomofccamepa: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomofccamfcs: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    areresegi: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(15, 2))


class COLEGIADO(Base):
    __tablename__ = 'COLEGIADO'
    __table_args__ = (
        PrimaryKeyConstraint('codclg', 'sglclg', name='inxcolegiado1'),
    )

    codclg: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    sglclg: Mapped[str] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'), primary_key=True)
    tipclg: Mapped[str] = mapped_column(CHAR(20, 'Latin1_General_CS_AS'), nullable=False)
    nomclg: Mapped[str] = mapped_column(String(180, 'Latin1_General_CS_AS'), nullable=False)
    dtacri: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    dtainival: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    codclgspe: Mapped[Optional[int]] = mapped_column(SmallInteger)
    sglclgspe: Mapped[Optional[str]] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'))
    bselgl: Mapped[Optional[str]] = mapped_column(String(60, 'Latin1_General_CS_AS'))
    numpro: Mapped[Optional[str]] = mapped_column(CHAR(11, 'Latin1_General_CS_AS'))
    dtaexo: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    epfatb: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    codema: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    nomabvclg: Mapped[Optional[str]] = mapped_column(String(20, 'Latin1_General_CS_AS'))
    codundrsp: Mapped[Optional[int]] = mapped_column(TINYINT)
    numtelref: Mapped[Optional[str]] = mapped_column(CHAR(10, 'Latin1_General_CS_AS'))
    idframcod: Mapped[Optional[str]] = mapped_column(String(10, 'Latin1_General_CS_AS'))
    numfaxref: Mapped[Optional[str]] = mapped_column(CHAR(8, 'Latin1_General_CS_AS'))
    codlocddd: Mapped[Optional[decimal.Decimal]] = mapped_column(Numeric(5, 0))
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    artttm: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    numcde_co: Mapped[Optional[int]] = mapped_column(SmallInteger)
    urlsieref: Mapped[Optional[str]] = mapped_column(String(255, 'Latin1_General_CS_AS'))
    staprp: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    nomabvclgigl: Mapped[Optional[str]] = mapped_column(String(60, 'Latin1_General_CS_AS'))
    nomabvclgepa: Mapped[Optional[str]] = mapped_column(String(60, 'Latin1_General_CS_AS'))
    nomabvclgfcs: Mapped[Optional[str]] = mapped_column(String(60, 'Latin1_General_CS_AS'))
    nomclgigl: Mapped[Optional[str]] = mapped_column(String(180, 'Latin1_General_CS_AS'))
    nomclgepa: Mapped[Optional[str]] = mapped_column(String(180, 'Latin1_General_CS_AS'))
    nomclgfcs: Mapped[Optional[str]] = mapped_column(String(180, 'Latin1_General_CS_AS'))
    stadplfoausp: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))


class CURRICULOGR(Base):
    __tablename__ = 'CURRICULOGR'
    __table_args__ = (
        PrimaryKeyConstraint('codcrl', name='inxcurriculogr1'),
    )

    codcrl: Mapped[str] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'), primary_key=True)
    codcur: Mapped[int] = mapped_column(Integer, nullable=False)
    codhab: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dtainicrl: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimcrl: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    duridlcur: Mapped[Optional[int]] = mapped_column(TINYINT)
    durmaxcurusp: Mapped[Optional[int]] = mapped_column(TINYINT)
    durmincurusp: Mapped[Optional[int]] = mapped_column(TINYINT)
    cgaoptcpltrb: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgahorobgaul: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgahorobgtrb: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgaoptcplaul: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgaoptlreaul: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgahortot: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgahorobgeto: Mapped[Optional[int]] = mapped_column(SmallInteger)
    durmaxcfe: Mapped[Optional[int]] = mapped_column(TINYINT)
    durmincfe: Mapped[Optional[int]] = mapped_column(TINYINT)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    cgaoptlretrb: Mapped[Optional[int]] = mapped_column(SmallInteger)
    obscrl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    numpro: Mapped[Optional[str]] = mapped_column(CHAR(11, 'Latin1_General_CS_AS'))
    sitcrl: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    cgahorobgaac: Mapped[Optional[int]] = mapped_column(SmallInteger)
    pctaac: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))
    staadaavlcev: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    cgahortotatvext: Mapped[Optional[int]] = mapped_column(SmallInteger)
    totcgahoraexcrl: Mapped[Optional[int]] = mapped_column(SmallInteger)
    totcgahoraexopt: Mapped[Optional[int]] = mapped_column(SmallInteger)


class CURSOGR(Base):
    __tablename__ = 'CURSOGR'
    __table_args__ = (
        PrimaryKeyConstraint('codcur', name='inxcursogr1'),
    )

    codcur: Mapped[int] = mapped_column(Integer, primary_key=True)
    codclg: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    sglclg: Mapped[str] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'), nullable=False)
    dtaatvcur: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    tipcur: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    nomcur: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomabv: Mapped[Optional[str]] = mapped_column(String(50, 'Latin1_General_CS_AS'))
    dtaprpcur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtacricur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtadtvcur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaapr1: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaapr2: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaapr3: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaapr4: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaapr5: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtaaprcee: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    bselglcee: Mapped[Optional[str]] = mapped_column(String(10, 'Latin1_General_CS_AS'))
    dtaaprmec: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    bselglmec: Mapped[Optional[str]] = mapped_column(String(10, 'Latin1_General_CS_AS'))
    staarecurbio: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staarecurhum: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staarecurexa: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    objcur: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    totvag: Mapped[Optional[int]] = mapped_column(SmallInteger)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    nomcurdpl: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    dtainival: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    staensdtc: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    nomcurigl: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomcurepa: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomcurfcs: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomcurdpligl: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomcurdplepa: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomcurdplfcs: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    staprjpegcur: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    stapsudtzcrl: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    urldtzcrl: Mapped[Optional[str]] = mapped_column(String(255, 'Latin1_General_CS_AS'))
    jussemdtzcrl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    numseqendclg: Mapped[Optional[int]] = mapped_column(TINYINT)


class DISCIPLINAGR(Base):
    __tablename__ = 'DISCIPLINAGR'
    __table_args__ = (
        PrimaryKeyConstraint('coddis', 'verdis', name='inxdisciplinagr1'),
    )

    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    nomdis: Mapped[str] = mapped_column(String(240, 'Latin1_General_CS_AS'), nullable=False)
    creaul: Mapped[Optional[int]] = mapped_column(TINYINT)
    cretrb: Mapped[Optional[int]] = mapped_column(TINYINT)
    dtaatvdis: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtadtvdis: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    durdis: Mapped[Optional[int]] = mapped_column(TINYINT)
    objdis: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    numvagdis: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numvagdiscpl: Mapped[Optional[int]] = mapped_column(TINYINT)
    pgmdis: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    pgmrsudis: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    tipdis: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    cgahoreto: Mapped[Optional[int]] = mapped_column(SmallInteger)
    staarecln: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    nomdisord: Mapped[Optional[str]] = mapped_column(String(240, 'Latin1_General_CS_AS'))
    cgahorlcn: Mapped[Optional[int]] = mapped_column(SmallInteger)
    staofesgdavl: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    stapmdcfthor: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    cgaacdciecul: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpro: Mapped[Optional[str]] = mapped_column(CHAR(11, 'Latin1_General_CS_AS'))
    nomdisepa: Mapped[Optional[str]] = mapped_column(String(240, 'Latin1_General_CS_AS'))
    objdisepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    pgmdisepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    pgmrsudisepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    nomdisigl: Mapped[Optional[str]] = mapped_column(String(240, 'Latin1_General_CS_AS'))
    objdisigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    pgmdisigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    pgmrsudisigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    sitdis: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    codlinegr: Mapped[Optional[str]] = mapped_column(CHAR(3, 'Latin1_General_CS_AS'))
    stapsuatvani: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    ptccmseiaani: Mapped[Optional[str]] = mapped_column(String(30, 'Latin1_General_CS_AS'))
    dtainivalprp: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimvalprp: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    cgahoratvext: Mapped[Optional[int]] = mapped_column(SmallInteger)
    grpavoatvext: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    objatvext: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    dscatvext: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    idcavlatvext: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    grpavoatvextigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    objatvextigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    dscatvextigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    idcavlatvextigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    grpavoatvextepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    objatvextepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    dscatvextepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    idcavlatvextepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    mtdens: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    mtdensigl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    mtdensepa: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    stavgmdid: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staetr: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dscatvpvs: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    staecvatvext: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))


class ENDUSP(Base):
    __tablename__ = 'ENDUSP'
    __table_args__ = (
        PrimaryKeyConstraint('codund', 'codundfis', 'numseqendusp', name='inxendusp1'),
    )

    codund: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codundfis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    numseqendusp: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codloc: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), nullable=False)
    epflgr: Mapped[str] = mapped_column(String(80, 'Latin1_General_CS_AS'), nullable=False)
    codendptl: Mapped[str] = mapped_column(CHAR(9, 'Latin1_General_CS_AS'), nullable=False)
    starefund: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    starefundfis: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    idfcxaptl: Mapped[Optional[str]] = mapped_column(CHAR(6, 'Latin1_General_CS_AS'))
    nombro: Mapped[Optional[str]] = mapped_column(String(30, 'Latin1_General_CS_AS'))
    nomedf: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    numlgr: Mapped[Optional[str]] = mapped_column(CHAR(8, 'Latin1_General_CS_AS'))
    cpllgr: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    codcam: Mapped[Optional[int]] = mapped_column(TINYINT)
    numpticam: Mapped[Optional[int]] = mapped_column(TINYINT)
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    dtadtv: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    stapddtci: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))


class GRADECURRICULAR(Base):
    __tablename__ = 'GRADECURRICULAR'
    __table_args__ = (
        PrimaryKeyConstraint('codcrl', 'coddis', 'verdis', name='inxgradecurricular1'),
    )

    codcrl: Mapped[str] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'), primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    numsemidl: Mapped[int] = mapped_column(TINYINT, nullable=False)
    tipobg: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    dtaincdis: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    jusaltgdecrl: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    cicdisgdecrl: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    totstu: Mapped[Optional[int]] = mapped_column(SmallInteger)


class HISTESCOLARGR(Base):
    __tablename__ = 'HISTESCOLARGR'
    __table_args__ = (
        PrimaryKeyConstraint('codpes', 'codpgm', 'coddis', 'verdis', 'codtur', name='inxhistescolargr1'),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    codpgm: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    dtacrihst: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    stamtr: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    notfim: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(4, 2))
    notfim2: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(4, 2))
    frqfim: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))
    rstfim: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    dtavalfim: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtavalfim2: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    discrl: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    primtralu: Mapped[Optional[int]] = mapped_column(TINYINT)
    stacrihstesc: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    aplori: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    numseqtur: Mapped[Optional[int]] = mapped_column(TINYINT)
    aplorifrqnot: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtlstamtr: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    primtr: Mapped[Optional[int]] = mapped_column(TINYINT)
    clsesmalutur: Mapped[Optional[int]] = mapped_column(SmallInteger)
    stainsavlcev: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtavalavlcev: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    notavlcev: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(4, 2))
    jusalthstesc: Mapped[Optional[str]] = mapped_column(String(500, 'Latin1_General_CS_AS'))


class MINISTRANTE(Base):
    __tablename__ = 'MINISTRANTE'
    __table_args__ = (
        PrimaryKeyConstraint('codpes', 'coddis', 'verdis', 'codtur', 'codperhor', 'diasmnocp', 'dtainiocp', 'dtainiaul', name='inxministrante1'),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    codperhor: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), primary_key=True)
    diasmnocp: Mapped[str] = mapped_column(CHAR(3, 'Latin1_General_CS_AS'), primary_key=True)
    dtainiocp: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, primary_key=True)
    dtainiaul: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, primary_key=True)
    stamis: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    dtafimaul: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)


class PERIODOHORARIO(Base):
    __tablename__ = 'PERIODOHORARIO'
    __table_args__ = (
        PrimaryKeyConstraint('codperhor', name='inxperiodohorario1'),
    )

    codperhor: Mapped[decimal.Decimal] = mapped_column(Numeric(5, 0), primary_key=True)
    horent: Mapped[str] = mapped_column(CHAR(5, 'Latin1_General_CS_AS'), nullable=False)
    horsai: Mapped[str] = mapped_column(CHAR(5, 'Latin1_General_CS_AS'), nullable=False)
    horiniitv: Mapped[Optional[str]] = mapped_column(CHAR(5, 'Latin1_General_CS_AS'))
    horfimitv: Mapped[Optional[str]] = mapped_column(CHAR(5, 'Latin1_General_CS_AS'))
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)


class REQUISITOGR(Base):
    __tablename__ = 'REQUISITOGR'
    __table_args__ = (
        PrimaryKeyConstraint('coddis', 'verdis', 'codcur', 'codhab', 'numgrpreq', 'coddisreq', 'verdisreq', name='inxrequisitogr1'),
    )

    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codcur: Mapped[int] = mapped_column(Integer, primary_key=True)
    codhab: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    numgrpreq: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    coddisreq: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdisreq: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    tipreq: Mapped[str] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'), nullable=False)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    stamtrrcp: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtaultaltsta: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtacad: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpescad: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpesalt: Mapped[Optional[int]] = mapped_column(Integer)


class TURMAGR(Base):
    __tablename__ = 'TURMAGR'
    __table_args__ = (
        PrimaryKeyConstraint('coddis', 'verdis', 'codtur', name='inxturmagr1'),
    )

    coddis: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    verdis: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    codtur: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), primary_key=True)
    tiptur: Mapped[str] = mapped_column(CHAR(20, 'Latin1_General_CS_AS'), nullable=False)
    numvagtur: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dtainitur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimtur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    statur: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    cgahorteo: Mapped[Optional[int]] = mapped_column(SmallInteger)
    cgahorpra: Mapped[Optional[int]] = mapped_column(SmallInteger)
    tipmtr: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staofesgdavl: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staturati: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtacritur: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    numvagturcpl: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numvagopt: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numvagecr: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numins: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numinscpl: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numinsopt: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numinsecr: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpmtobg: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpmtcpl: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpmtopt: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpmtecr: Mapped[Optional[int]] = mapped_column(SmallInteger)
    nummtr: Mapped[Optional[int]] = mapped_column(SmallInteger)
    nummtrturcpl: Mapped[Optional[int]] = mapped_column(SmallInteger)
    nummtropt: Mapped[Optional[int]] = mapped_column(SmallInteger)
    nummtrecr: Mapped[Optional[int]] = mapped_column(SmallInteger)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    numvagoptlre: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numinsoptlre: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numpmtoptlre: Mapped[Optional[int]] = mapped_column(SmallInteger)
    nummtroptlre: Mapped[Optional[int]] = mapped_column(SmallInteger)
    obstur: Mapped[Optional[str]] = mapped_column(String(500, 'Latin1_General_CS_AS'))
    staexucslmtr: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    obsadctur: Mapped[Optional[str]] = mapped_column(TEXT(16, 'Latin1_General_CS_AS'))
    codlindis: Mapped[Optional[str]] = mapped_column(CHAR(3, 'Latin1_General_CS_AS'))


class UNIDADE(Base):
    __tablename__ = 'UNIDADE'
    __table_args__ = (
        PrimaryKeyConstraint('codund', name='inxunidade1'),
    )

    codund: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    tipund: Mapped[str] = mapped_column(String(35, 'Latin1_General_CS_AS'), nullable=False)
    codcam: Mapped[int] = mapped_column(TINYINT, nullable=False)
    numpro: Mapped[str] = mapped_column(CHAR(11, 'Latin1_General_CS_AS'), nullable=False)
    sglund: Mapped[str] = mapped_column(CHAR(7, 'Latin1_General_CS_AS'), nullable=False)
    nomund: Mapped[str] = mapped_column(String(80, 'Latin1_General_CS_AS'), nullable=False)
    nomabvund: Mapped[str] = mapped_column(String(30, 'Latin1_General_CS_AS'), nullable=False)
    sglusp: Mapped[str] = mapped_column(CHAR(3, 'Latin1_General_CS_AS'), nullable=False)
    numpticam: Mapped[int] = mapped_column(TINYINT, nullable=False)
    staareexa: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staarehum: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    staarebio: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtaatvund: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtadtvund: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    staundvin: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtacriund: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    dtainival: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpubadm: Mapped[Optional[int]] = mapped_column(Integer)
    codema: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    artttm: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    nomundigl: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomundepa: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomundfcs: Mapped[Optional[str]] = mapped_column(String(100, 'Latin1_General_CS_AS'))
    nomabvundigl: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    nomabvundepa: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    nomabvundfcs: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))


class VINCULOPESSOAUSP(Base):
    __tablename__ = 'VINCULOPESSOAUSP'
    __table_args__ = (
        PrimaryKeyConstraint('codpes', 'numseqpes', 'tipvin', name='inxvinculopessoausp1'),
    )

    codpes: Mapped[int] = mapped_column(Integer, primary_key=True)
    numseqpes: Mapped[int] = mapped_column(TINYINT, primary_key=True)
    tipvin: Mapped[str] = mapped_column(CHAR(25, 'Latin1_General_CS_AS'), primary_key=True)
    dtainivin: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    sitatl: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    dtainisitatl: Mapped[datetime.datetime] = mapped_column(SMALLDATETIME, nullable=False)
    stabcocadvin: Mapped[str] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'), nullable=False)
    dtafimvin: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codund: Mapped[Optional[int]] = mapped_column(TINYINT)
    codset: Mapped[Optional[int]] = mapped_column(SmallInteger)
    codclg: Mapped[Optional[int]] = mapped_column(SmallInteger)
    sglclg: Mapped[Optional[str]] = mapped_column(CHAR(12, 'Latin1_General_CS_AS'))
    codfusclgund: Mapped[Optional[int]] = mapped_column(SmallInteger)
    numviactiusp: Mapped[Optional[int]] = mapped_column(TINYINT)
    codctlemi: Mapped[Optional[str]] = mapped_column(CHAR(35, 'Latin1_General_CS_AS'))
    dtaemicti: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    codfncsrvhpt: Mapped[Optional[int]] = mapped_column(Integer)
    tiping: Mapped[Optional[str]] = mapped_column(CHAR(20, 'Latin1_General_CS_AS'))
    sitoco: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    dtainisitoco: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimsitoco: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    nivesc: Mapped[Optional[int]] = mapped_column(TINYINT)
    codesc: Mapped[Optional[int]] = mapped_column(TINYINT)
    grufor: Mapped[Optional[int]] = mapped_column(TINYINT)
    stavrfsat: Mapped[Optional[int]] = mapped_column(TINYINT)
    codcurgrd: Mapped[Optional[int]] = mapped_column(Integer)
    codhab: Mapped[Optional[int]] = mapped_column(SmallInteger)
    codare: Mapped[Optional[int]] = mapped_column(Integer)
    nivpgm: Mapped[Optional[str]] = mapped_column(CHAR(2, 'Latin1_General_CS_AS'))
    numseqpgm: Mapped[Optional[int]] = mapped_column(TINYINT)
    codsel: Mapped[Optional[int]] = mapped_column(Integer)
    nomcaa: Mapped[Optional[str]] = mapped_column(CHAR(30, 'Latin1_General_CS_AS'))
    codcla: Mapped[Optional[int]] = mapped_column(Integer)
    nomabvcla: Mapped[Optional[str]] = mapped_column(CHAR(18, 'Latin1_General_CS_AS'))
    nivgrupvm: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    codfnc: Mapped[Optional[int]] = mapped_column(Integer)
    nomabvfnc: Mapped[Optional[str]] = mapped_column(String(20, 'Latin1_General_CS_AS'))
    tipfnc: Mapped[Optional[str]] = mapped_column(String(30, 'Latin1_General_CS_AS'))
    dtainisitfun: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    tipjor: Mapped[Optional[str]] = mapped_column(CHAR(10, 'Latin1_General_CS_AS'))
    tipmer: Mapped[Optional[str]] = mapped_column(CHAR(4, 'Latin1_General_CS_AS'))
    tipcon: Mapped[Optional[str]] = mapped_column(CHAR(10, 'Latin1_General_CS_AS'))
    dtainidctati: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimdctati: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    codpestem: Mapped[Optional[int]] = mapped_column(Integer)
    gruprt: Mapped[Optional[str]] = mapped_column(CHAR(15, 'Latin1_General_CS_AS'))
    stadpdfol: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    stadpdpenalm: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    stadpd_hu: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    stadpdcch: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    dtainicms: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    dtafimcms: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    idforicms: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    codorgcms: Mapped[Optional[int]] = mapped_column(Integer)
    stapsuacu: Mapped[Optional[str]] = mapped_column(CHAR(1, 'Latin1_General_CS_AS'))
    codorgacu: Mapped[Optional[int]] = mapped_column(Integer)
    dtaultalt: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    timestamp: Mapped[Optional[bytes]] = mapped_column(TIMESTAMP)
    dtavalctiusp: Mapped[Optional[datetime.datetime]] = mapped_column(SMALLDATETIME)
    nompes: Mapped[Optional[str]] = mapped_column(String(120, 'Latin1_General_CS_AS'))
    nompesfon: Mapped[Optional[str]] = mapped_column(String(120, 'Latin1_General_CS_AS'))
    sitctousp: Mapped[Optional[str]] = mapped_column(String(15, 'Latin1_General_CS_AS'))
    nommdlceu: Mapped[Optional[str]] = mapped_column(String(80, 'Latin1_General_CS_AS'))
    codundfis: Mapped[Optional[int]] = mapped_column(TINYINT)
    numseqendusp: Mapped[Optional[int]] = mapped_column(TINYINT)
