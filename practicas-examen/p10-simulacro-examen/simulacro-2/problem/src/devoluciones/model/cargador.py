"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from functools import cache, lru_cache
from pathlib import Path
from typing import Any

import joblib

from devoluciones.config import RUTA_MODELO, VERSION_MODELO
from devoluciones.data.features import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str
    variables: list[str]

@cache
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B3:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo
    #     ("uv run entrenar");
    #   - ModeloIncompatible si el payload no es un dict con CLAVES_PAYLOAD,
    #     si sus variables no son exactamente VARIABLES o si su version no es
    #     VERSION_MODELO;
    #   - devuelve ModeloCargado(modelo=..., version=..., variables=...).
    
    if not ruta.exists():
        raise FileNotFoundError("El modelo no existe. Se puede generar con uv run entrenar desde la raíz del proyecto.")
    
    joblib_dict = joblib.load(ruta)
    
    if not isinstance(joblib_dict, dict):
        raise ModeloIncompatible("Error. El joblib no es un diccionario.")
    
    
    claves = joblib_dict.keys()
    
    if claves != CLAVES_PAYLOAD:
        raise ModeloIncompatible(f"Error. Claves no coincidentes con {CLAVES_PAYLOAD}.")
    
    if (version:=joblib_dict.get('version')) != VERSION_MODELO:
        raise ModeloIncompatible("Error. Versión del modelo incompatible.")
    
    variables = joblib_dict.get('variables')
    
    if len(variables) != len(VARIABLES):
        raise ModeloIncompatible("Error. Se recibieron distinto número de variables.")

    for i, var in enumerate(VARIABLES):
        if var != variables[i]:
            raise ModeloIncompatible(f"Error. La variable {variables[i]} no coincide con {var}.")
    
    
    return ModeloCargado(modelo=joblib_dict.get('modelo'), version=version, variables=variables)