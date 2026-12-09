"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from envios.config import RUTA_MODELO
from envios.data.features import VARIABLES
CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str

@lru_cache
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B3:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo
    #     ("uv run entrenar");
    #   - si el payload no es un dict con CLAVES_PAYLOAD, o sus variables no son
    #     exactamente VARIABLES: ModeloIncompatible;
    #   - devuelve ModeloCargado(modelo=..., version=...).
    
    if not ruta.exists():
        raise FileNotFoundError("El modelo no existe. Para generarlo, ejecuta uv run entrenar en la terminal.")
    
    modelo = joblib.load(ruta)
    if not isinstance(modelo, dict):
        raise ModeloIncompatible("Se esperaba un diccionario.")
    if not set(modelo.keys()) == CLAVES_PAYLOAD:
        raise ModeloIncompatible(f"Se esperaban: {CLAVES_PAYLOAD}.")
    if len(VARIABLES) != len(modelo['variables']):
       raise ModeloIncompatible(f'El número de variables no es el correcto. Se esperaban: {len(VARIABLES)}. Se recibieron: {len(modelo['variables'])}.') 
    
    for i, var in enumerate(modelo['variables']):
        if var != VARIABLES[i]:
            raise ModeloIncompatible(f'No se esperaba la variable "{var}".')
    
    return ModeloCargado(modelo=modelo['modelo'], version=modelo['version'])   
        
