"""HU01: cargar un archivo .xlsx o .csv (criterios de aceptación)."""
from pathlib import Path
import time, pytest
from app.validacion import leer_archivo, ErrorArchivo, validar

D = Path(__file__).parent / "datos"


def test_lee_xlsx_con_filas_de_titulo_y_todo_como_texto():
    df = leer_archivo((D / "datos_sinteticos_5000.xlsx").read_bytes(), "ventas.xlsx")
    assert len(df) == 5000 and df["_fila"].iloc[0] == 5
    assert all(isinstance(v, str) for v in df["Fecha_Transaccion"].dropna().head(20))


def test_lee_csv():
    df = leer_archivo((D / "datos_sinteticos_5000.csv").read_bytes(), "ventas.csv")
    assert len(df) == 5000 and df["_fila"].iloc[0] == 2


def test_rechaza_formato_no_permitido():
    with pytest.raises(ErrorArchivo, match="Formato no permitido"):
        leer_archivo(b"x", "ventas.pdf")


def test_rechaza_archivo_corrupto():
    with pytest.raises(ErrorArchivo, match="No se pudo leer"):
        leer_archivo(b"esto no es un excel", "ventas.xlsx")


def test_rechaza_columnas_faltantes():
    with pytest.raises(ErrorArchivo, match="Faltan columnas"):
        leer_archivo(b"a,b\n1,2\n", "ventas.csv")


def test_rechaza_archivo_demasiado_grande():
    with pytest.raises(ErrorArchivo, match="10 MB"):
        leer_archivo(b"0" * (10 * 1024 * 1024 + 1), "ventas.csv")


def test_rnf04_5000_registros_en_menos_de_5_segundos():
    contenido = (D / "datos_sinteticos_5000.xlsx").read_bytes()
    t = time.perf_counter()
    validar(leer_archivo(contenido, "ventas.xlsx"))
    assert time.perf_counter() - t < 5
