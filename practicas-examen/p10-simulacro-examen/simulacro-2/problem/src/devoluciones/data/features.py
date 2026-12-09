"""Variables del modelo y preparacion de la fila (HECHO)."""
import pandas as pd

NUMERICAS = ["importe_eur", "num_articulos", "dias_entrega", "descuento_pct", "es_cliente_nuevo"]
CATEGORICAS = ["categoria"]
# Orden exacto de columnas con el que se entreno el modelo
VARIABLES = NUMERICAS + CATEGORICAS


def preparar_fila(datos: dict) -> pd.DataFrame:
    """DataFrame de una fila con las columnas en el orden de VARIABLES."""
    return pd.DataFrame([[datos[v] for v in VARIABLES]], columns=VARIABLES)
