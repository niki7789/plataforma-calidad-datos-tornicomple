import pandas as pd
COLS = ["ID_Registro", "Fecha_Transaccion", "Producto_Descripcion", "Cantidad", "Precio_Unitario", "Valor_Total_Cobrado"]


def tabla(filas):
    """Crea un DataFrame de texto como el que entrega el lector."""
    df = pd.DataFrame(filas, columns=COLS, dtype=object)
    df.insert(0, "_fila", range(5, 5 + len(df)))
    return df


def buenas(n=10):
    return [[f"REG-{i:04d}", f"{(i % 27) + 1:02d}/03/2026", f"Producto {i}", "2", "1000", str(2000 + i * 10)] for i in range(n)]
