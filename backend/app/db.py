"""Modelos SQLAlchemy 2.0 sobre la base ferreteriatornicomple_db (scripts database/01 y 02)."""
import os
from decimal import Decimal
from datetime import date, datetime
from sqlalchemy import ForeignKey, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"
    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    rol: Mapped[str]
    password_hash: Mapped[str]
    activo: Mapped[bool] = mapped_column(default=True)


class Carga(Base):
    __tablename__ = "cargas"
    id_carga: Mapped[int] = mapped_column(primary_key=True)
    id_usuario: Mapped[int] = mapped_column(ForeignKey("usuarios.id_usuario"))
    nombre_archivo: Mapped[str]
    fecha_carga: Mapped[datetime] = mapped_column(server_default=func.now())
    total_registros: Mapped[int]
    estado: Mapped[str] = mapped_column(default="PROCESADA")
    kpi: Mapped["KpiCalidad"] = relationship(back_populates="carga", uselist=False)


class KpiCalidad(Base):
    __tablename__ = "kpi_calidad"
    id_kpi: Mapped[int] = mapped_column(primary_key=True)
    id_carga: Mapped[int] = mapped_column(ForeignKey("cargas.id_carga"))
    total_registros: Mapped[int]
    registros_validos: Mapped[int]
    registros_con_error: Mapped[int]
    pct_validos: Mapped[float]
    tasa_errores: Mapped[float]
    completitud: Mapped[float]
    carga: Mapped[Carga] = relationship(back_populates="kpi")


class Venta(Base):
    __tablename__ = "ventas"
    id_venta: Mapped[int] = mapped_column(primary_key=True)
    fecha_transaccion: Mapped[date]
    producto_descripcion: Mapped[str]
    cantidad: Mapped[int | None]
    precio_unitario: Mapped[Decimal]
    valor_total: Mapped[Decimal]
    estado: Mapped[str] = mapped_column(default="VALIDADO")
    id_carga: Mapped[int] = mapped_column(ForeignKey("cargas.id_carga"))


class CalidadDato(Base):
    __tablename__ = "calidad_dato"
    id_calidad: Mapped[int] = mapped_column(primary_key=True)
    id_venta: Mapped[int | None] = mapped_column(ForeignKey("ventas.id_venta"))
    id_carga: Mapped[int] = mapped_column(ForeignKey("cargas.id_carga"))
    id_regla: Mapped[int] = mapped_column(ForeignKey("reglas.id_regla"))
    tipo_error: Mapped[str]
    dimension_iso: Mapped[str]
    numero_fila: Mapped[int]
    campo: Mapped[str]
    valor_original: Mapped[str | None]
    severidad: Mapped[str]
    mensaje: Mapped[str]


class Regla(Base):
    __tablename__ = "reglas"
    id_regla: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(unique=True)
    nombre: Mapped[str]
    dimension_iso: Mapped[str]


engine = create_engine(os.environ.get("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/ferreteriatornicomple_db"))
Sesion = sessionmaker(engine)
