"""HU02 a HU05: reglas R01 a R05 sobre casos pequeños y sobre los errores sembrados."""
from pathlib import Path
import pandas as pd
from app.validacion import leer_archivo, validar
from tests.helpers import tabla, buenas

D = Path(__file__).parent / "datos"


def codigos(res, codigo):
    h = res.hallazgos
    return h[h["codigo"] == codigo]


def test_hu02_fecha_inexistente_y_formato_incorrecto():
    f = buenas(); f[0][1] = "31/02/2026"; f[1][1] = "2026-03-05"; f[2][1] = "texto"
    h = codigos(validar(tabla(f)), "R01")
    assert set(h["numero_fila"]) == {5, 6, 7} and set(h["severidad"]) == {"ERROR"}
    assert h.iloc[0]["valor_original"] == "31/02/2026"            # se conserva el valor original


def test_hu02_fechas_correctas_no_generan_hallazgo():
    assert codigos(validar(tabla(buenas())), "R01").empty


def test_hu03_duplicado_exacto_se_reporta_en_ambas_filas():
    f = buenas(); f.append(list(f[3])); f[-1][0] = "REG-9999"
    h = codigos(validar(tabla(f)), "R02")
    assert set(h["numero_fila"]) == {8, 15}


def test_hu03_registros_distintos_no_son_duplicados():
    assert codigos(validar(tabla(buenas())), "R02").empty


def test_hu04_campos_vacios_por_campo():
    f = buenas(); f[0][2] = ""; f[1][3] = None; f[2][5] = "  "
    h = codigos(validar(tabla(f)), "R03")
    assert set(zip(h["numero_fila"], h["campo"])) == {(5, "Producto_Descripcion"), (6, "Cantidad"), (7, "Valor_Total_Cobrado")}


def test_hu04_cantidad_negativa_o_cero_y_no_numerica():
    f = buenas(); f[0][3] = "-5"; f[1][4] = "0"; f[2][3] = "abc"
    h = codigos(validar(tabla(f)), "R05")
    assert set(h["numero_fila"]) == {5, 6, 7}


def test_hu05_atipico_es_alerta_y_no_rechaza_el_registro():
    f = buenas(20); f[4][5] = "9000000"
    res = validar(tabla(f))
    h = codigos(res, "R04")
    assert list(h["numero_fila"]) == [9] and h.iloc[0]["severidad"] == "ALERTA"
    assert 9 not in res.filas_rechazadas


def test_hu05_k_configurable():
    f = buenas(20); f[4][5] = "2250"          # cerca del resto
    assert codigos(validar(tabla(f), k=1.5), "R04").empty
    assert not codigos(validar(tabla(f), k=0.1), "R04").empty


def test_hu05_pocos_registros_solo_umbral_fijo():
    f = buenas(5); f[0][5] = "9000000"
    assert codigos(validar(tabla(f)), "R04").empty
    assert list(codigos(validar(tabla(f), umbral_fijo=2000000), "R04")["numero_fila"]) == [5]


def test_errores_sembrados_se_detectan_al_100_por_ciento():
    df = leer_archivo((D / "datos_sinteticos_5000.xlsx").read_bytes(), "v.xlsx")
    h = validar(df).hallazgos
    et = pd.read_csv(D / "etiquetas_errores_sembrados.csv")
    regla = {"fecha_invalida": "R01", "fecha_formato_iso": "R01", "producto_vacio": "R03",
             "cantidad_negativa": "R05", "valor_atipico": "R04", "duplicado": "R02"}
    for tipo, cod in regla.items():
        ids = set(et.loc[et["error_sembrado"] == tipo, "ID_Registro"])
        hallados = set(h.loc[h["codigo"] == cod, "id_registro"])
        assert ids <= hallados, f"{tipo}: faltan {len(ids - hallados)} de {len(ids)}"
