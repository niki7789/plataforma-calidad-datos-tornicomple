"""Reglas de validación R01 a R05 (HU02 a HU05). Vectorizadas con Pandas (sin bucles por fila)."""
import pandas as pd

OBLIGATORIOS = {"Fecha_Transaccion": "la fecha", "Producto_Descripcion": "el producto",
                "Cantidad": "la cantidad", "Precio_Unitario": "el precio unitario", "Valor_Total_Cobrado": "el valor total"}
MIN_REGISTROS_IQR = 8


def _vacio(s: pd.Series) -> pd.Series:
    return s.isna() | (s.astype(str).str.strip() == "")


def _hallazgos(df, mascara, codigo, campo, severidad, mensaje):
    sub = df[mascara]
    return pd.DataFrame({"numero_fila": sub["_fila"].values, "id_registro": sub["ID_Registro"].values,
                         "codigo": codigo, "campo": campo, "valor_original": sub[campo].values if campo in sub else None,
                         "severidad": severidad, "mensaje": mensaje})


def r01_fecha(df):
    f = df["Fecha_Transaccion"].astype(str).str.strip()
    ok = pd.to_datetime(f, format="%d/%m/%Y", errors="coerce").notna()
    return _hallazgos(df, ~_vacio(df["Fecha_Transaccion"]) & ~ok, "R01", "Fecha_Transaccion", "ERROR",
                      "La fecha no existe o no tiene el formato DD/MM/AAAA.")


def r02_duplicado(df):
    cols = ["Fecha_Transaccion", "Producto_Descripcion", "Cantidad", "Valor_Total_Cobrado"]
    m = df.duplicated(subset=cols, keep=False) & ~_vacio(df["Producto_Descripcion"])
    return _hallazgos(df, m, "R02", "Producto_Descripcion", "ERROR",
                      "Registro duplicado: misma fecha, producto, cantidad y valor.")


def r03_vacios(df):
    partes = [_hallazgos(df, _vacio(df[c]), "R03", c, "ERROR", f"Falta {txt}.") for c, txt in OBLIGATORIOS.items()]
    return pd.concat(partes, ignore_index=True)


def r04_atipicos(df, k=1.5, umbral_fijo=None):
    v = pd.to_numeric(df["Valor_Total_Cobrado"], errors="coerce")
    if v.notna().sum() < MIN_REGISTROS_IQR:          # pocos datos: solo umbral fijo (DEC-01)
        m = (v > umbral_fijo) if umbral_fijo else pd.Series(False, index=df.index)
    else:
        q1, q3 = v.quantile(0.25), v.quantile(0.75)
        iqr = q3 - q1
        m = (v < q1 - k * iqr) | (v > q3 + k * iqr)
        if umbral_fijo:
            m = m | (v > umbral_fijo)
    return _hallazgos(df, m.fillna(False), "R04", "Valor_Total_Cobrado", "ALERTA",
                      "Valor atípico: se aleja del comportamiento habitual; revise si es correcto.")


def r05_numericos(df):
    partes = []
    for c in ("Cantidad", "Precio_Unitario"):
        n = pd.to_numeric(df[c], errors="coerce")
        hay = ~_vacio(df[c])
        partes.append(_hallazgos(df, hay & n.isna(), "R05", c, "ERROR", "El valor no es numérico."))
        partes.append(_hallazgos(df, n.notna() & (n <= 0), "R05", c, "ERROR", "Debe ser mayor que cero."))
    return pd.concat(partes, ignore_index=True)
