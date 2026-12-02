"""HU07 / HU08 / HU06: persistencia con SQLAlchemy sobre ferreteriatornicomple_db."""
from datetime import date, datetime, timedelta
from decimal import Decimal
import pandas as pd
from sqlalchemy import func, select
from .db import CalidadDato, Carga, KpiCalidad, Regla, Usuario, Venta
from .validacion import ResultadoValidacion


def _texto(v):
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)


def guardar_carga(sesion, id_usuario: int, nombre: str, res: ResultadoValidacion) -> int:
    """Guarda solo los registros válidos tras la confirmación (DEC-06) y todos los hallazgos con su valor original (DEC-07)."""
    carga = Carga(id_usuario=id_usuario, nombre_archivo=nombre[:255], total_registros=res.total)
    sesion.add(carga); sesion.flush()
    ventas = []
    for _, f in res.validos.iterrows():
        d, m, a = str(f["Fecha_Transaccion"]).strip().split("/")
        v = Venta(fecha_transaccion=date(int(a), int(m), int(d)), producto_descripcion=str(f["Producto_Descripcion"]).strip()[:255],
                  cantidad=int(round(float(f["Cantidad"]))), precio_unitario=Decimal(str(f["Precio_Unitario"]).strip()),
                  valor_total=Decimal(str(f["Valor_Total_Cobrado"]).strip()), id_carga=carga.id_carga)
        ventas.append((int(f["_fila"]), v)); sesion.add(v)
    sesion.flush()
    id_por_fila = {fila: v.id_venta for fila, v in ventas}            # las alertas quedan ligadas a su venta
    reglas = {r.codigo: r for r in sesion.scalars(select(Regla))}
    for _, h in res.hallazgos.iterrows():
        r = reglas[h["codigo"]]
        sesion.add(CalidadDato(id_carga=carga.id_carga, id_regla=r.id_regla, id_venta=id_por_fila.get(int(h["numero_fila"])),
                               tipo_error=r.nombre[:100], dimension_iso=r.dimension_iso, numero_fila=int(h["numero_fila"]),
                               campo=h["campo"], valor_original=_texto(h["valor_original"]), severidad=h["severidad"],
                               mensaje=h["mensaje"][:255]))
    k = res.kpi
    sesion.add(KpiCalidad(id_carga=carga.id_carga, total_registros=k["total"], registros_validos=k["validos"],
                          registros_con_error=k["rechazados"], pct_validos=k["pct_validos"],
                          tasa_errores=k["tasa_errores"], completitud=k["completitud"]))
    sesion.commit()
    return carga.id_carga


def historial(sesion, desde: date, hasta: date):
    q = (select(Carga.id_carga, Carga.fecha_carga, Carga.nombre_archivo, KpiCalidad.pct_validos, KpiCalidad.tasa_errores,
                KpiCalidad.completitud).join(KpiCalidad, KpiCalidad.id_carga == Carga.id_carga)
         .where(Carga.fecha_carga >= datetime.combine(desde, datetime.min.time()),
                Carga.fecha_carga < datetime.combine(hasta + timedelta(days=1), datetime.min.time()))
         .order_by(Carga.fecha_carga))
    filas = [dict(r._mapping) for r in sesion.execute(q)]
    if filas:
        n = len(filas)
        prom = lambda c: round(sum(float(f[c]) for f in filas) / n, 2)
        resumen = {"cargas": n, "pct_validos": prom("pct_validos"), "tasa_errores": prom("tasa_errores"), "completitud": prom("completitud")}
    else:
        resumen = {"cargas": 0, "pct_validos": 0, "tasa_errores": 0, "completitud": 0}
    return {"cargas": filas, "promedio": resumen}


def tablero(sesion):
    """Datos de la pantalla 3: indicadores de la última carga, hallazgos por dimensión y serie de las últimas cargas."""
    ultima = sesion.execute(select(Carga.id_carga, Carga.nombre_archivo, Carga.fecha_carga, KpiCalidad.total_registros,
                                   KpiCalidad.registros_validos, KpiCalidad.registros_con_error, KpiCalidad.pct_validos,
                                   KpiCalidad.tasa_errores, KpiCalidad.completitud)
                            .join(KpiCalidad, KpiCalidad.id_carga == Carga.id_carga).order_by(Carga.fecha_carga.desc()).limit(1)).first()
    if not ultima:
        return {"ultima": None, "por_dimension": [], "serie": []}
    dim = sesion.execute(select(CalidadDato.dimension_iso, func.count()).where(CalidadDato.id_carga == ultima.id_carga)
                         .group_by(CalidadDato.dimension_iso)).all()
    serie = sesion.execute(select(Carga.id_carga, KpiCalidad.pct_validos).join(KpiCalidad, KpiCalidad.id_carga == Carga.id_carga)
                           .order_by(Carga.fecha_carga.desc()).limit(10)).all()
    return {"ultima": dict(ultima._mapping), "por_dimension": [{"dimension": d, "hallazgos": n} for d, n in dim],
            "serie": [{"id_carga": i, "pct_validos": float(p)} for i, p in reversed(serie)]}


def listar_usuarios(sesion):
    return [{"id_usuario": u.id_usuario, "nombre": u.nombre, "email": u.email, "rol": u.rol, "activo": u.activo}
            for u in sesion.scalars(select(Usuario).order_by(Usuario.id_usuario))]
