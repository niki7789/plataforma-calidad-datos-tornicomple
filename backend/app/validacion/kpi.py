"""HU06 / RF06: indicadores de calidad de una carga."""


def calcular_kpi(total: int, rechazados: int, con_vacios: int) -> dict:
    if total <= 0:
        return {"total": 0, "validos": 0, "rechazados": 0, "pct_validos": 0.0, "tasa_errores": 0.0, "completitud": 0.0}
    pct = lambda n: round(100 * n / total, 2)
    return {"total": total, "validos": total - rechazados, "rechazados": rechazados,
            "pct_validos": pct(total - rechazados), "tasa_errores": pct(rechazados),
            "completitud": pct(total - con_vacios)}
