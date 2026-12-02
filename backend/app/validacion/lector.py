"""HU01 / RF01: lectura de archivos .xlsx o .csv. Todo se lee como texto (DEC-02)."""
from io import BytesIO
from pathlib import Path
import pandas as pd

COLUMNAS = ["ID_Registro", "Fecha_Transaccion", "Producto_Descripcion", "Cantidad",
            "Precio_Unitario", "Valor_Total_Cobrado"]
EXTENSIONES = {".xlsx", ".csv"}
MAX_BYTES = 10 * 1024 * 1024


class ErrorArchivo(ValueError):
    """El archivo no se puede procesar; el mensaje se muestra al usuario."""


def leer_archivo(contenido: bytes, nombre: str, hoja: str = "Registro_Ventas") -> pd.DataFrame:
    ext = Path(nombre).suffix.lower()
    if ext not in EXTENSIONES:
        raise ErrorArchivo("Formato no permitido: use un archivo .xlsx o .csv.")
    if len(contenido) > MAX_BYTES:
        raise ErrorArchivo("El archivo supera el tamaño máximo de 10 MB.")
    try:
        if ext == ".csv":
            df = pd.read_csv(BytesIO(contenido), dtype=str)
            primera_fila = 2                      # fila 1 = encabezado
        else:
            crudo = pd.read_excel(BytesIO(contenido), sheet_name=hoja, header=None, dtype=str, engine="openpyxl")
            idx = next((i for i in range(min(len(crudo), 20)) if "Fecha_Transaccion" in set(crudo.iloc[i].astype(str))), None)
            if idx is None:
                raise ErrorArchivo("No se encontró la fila de encabezados (Fecha_Transaccion).")
            df = crudo.iloc[idx + 1:].copy()
            df.columns = [str(c).strip() for c in crudo.iloc[idx]]
            df = df.reset_index(drop=True)
            primera_fila = idx + 2                # filas de Excel empiezan en 1
    except ErrorArchivo:
        raise
    except Exception as e:                        # archivo corrupto, hoja inexistente, etc.
        raise ErrorArchivo(f"No se pudo leer el archivo: {e}") from e
    faltan = [c for c in COLUMNAS if c not in df.columns]
    if faltan:
        raise ErrorArchivo("Faltan columnas obligatorias: " + ", ".join(faltan))
    df = df[COLUMNAS].dropna(how="all").copy()
    df.insert(0, "_fila", df.index + primera_fila)
    return df
