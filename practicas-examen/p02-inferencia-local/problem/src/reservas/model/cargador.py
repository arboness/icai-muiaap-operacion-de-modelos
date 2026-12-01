"""Carga del modelo entrenado (TU)."""
from functools import cache
from pathlib import Path

import joblib

from reservas.config import RUTA_MODELO


# TODO: el modelo debe cargarse UNA sola vez y reutilizarse en las siguientes
#   llamadas (cargarlo en cada prediccion es lento). Investiga
#   functools.lru_cache y aplicalo como decorador a esta funcion.
#   Comprobacion: tests/test_cargador.py::test_el_modelo_se_carga_una_sola_vez
@cache
def cargar_modelo(ruta: Path = RUTA_MODELO):
    """Carga el joblib una sola vez y reutiliza el mismo objeto en las siguientes llamadas."""
    # TODO: si el fichero no existe, lanza FileNotFoundError con un mensaje que
    #   diga como generarlo ("uv run entrenar"). Si existe, cargalo con joblib.
    #   Comprobacion: tests/test_cargador.py::test_ruta_inexistente_da_un_error_claro
    if not ruta.exists():
        raise FileNotFoundError(f"No se ha podido entrenar. El archivo no existe. No se ha encontrado la siguiente ruta: {ruta}")
    return joblib.load(ruta)
    
