"""Motor de reglas: aplica R01 a R05, consolida hallazgos y separa válidos de rechazados."""
from dataclasses import dataclass
import pandas as pd
from . import reglas
from .kpi import calcular_kpi


@dataclass
class ResultadoValidacion:
    total: int
    hallazgos: pd.DataFrame
    filas_rechazadas: set
    validos: pd.DataFrame
    kpi: dict


def validar(df: pd.DataFrame, k: float = 1.5, umbral_fijo=None) -> ResultadoValidacion:
    h = pd.concat([reglas.r01_fecha(df), reglas.r02_duplicado(df), reglas.r03_vacios(df),
                   reglas.r04_atipicos(df, k, umbral_fijo), reglas.r05_numericos(df)], ignore_index=True)
    h = h.sort_values(["numero_fila", "codigo"]).reset_index(drop=True)
    rechazadas = set(h.loc[h["severidad"] == "ERROR", "numero_fila"])
    vacias = set(h.loc[h["codigo"] == "R03", "numero_fila"])
    validos = df[~df["_fila"].isin(rechazadas)]
    return ResultadoValidacion(len(df), h, rechazadas, validos,
                               calcular_kpi(len(df), len(rechazadas), len(vacias)))
