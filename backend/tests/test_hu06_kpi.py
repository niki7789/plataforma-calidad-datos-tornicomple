"""HU06: indicadores de calidad por carga."""
from app.validacion import calcular_kpi, validar
from tests.helpers import tabla, buenas


def test_kpi_formula():
    k = calcular_kpi(150, 7, 1)
    assert k == {"total": 150, "validos": 143, "rechazados": 7, "pct_validos": 95.33, "tasa_errores": 4.67, "completitud": 99.33}


def test_kpi_carga_vacia_no_divide_por_cero():
    assert calcular_kpi(0, 0, 0)["pct_validos"] == 0.0


def test_kpi_del_motor_coincide_con_conteo_manual():
    f = buenas(20); f[0][1] = "99/99/2026"; f[1][2] = ""; f[2][3] = "-1"
    k = validar(tabla(f)).kpi
    assert (k["total"], k["rechazados"], k["validos"]) == (20, 3, 17)
    assert k["pct_validos"] == 85.0 and k["completitud"] == 95.0


def test_alertas_no_reducen_el_porcentaje_de_validos():
    f = buenas(20); f[4][5] = "9000000"
    assert validar(tabla(f)).kpi["pct_validos"] == 100.0
