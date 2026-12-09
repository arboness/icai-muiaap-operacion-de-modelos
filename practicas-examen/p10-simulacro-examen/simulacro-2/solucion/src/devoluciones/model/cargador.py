"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from functools import cache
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
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe el modelo en {ruta}. Generalo con: uv run entrenar")

    payload = joblib.load(ruta)
    if not isinstance(payload, dict) or not CLAVES_PAYLOAD <= payload.keys():
        raise ModeloIncompatible(f"El payload debe ser un dict con {sorted(CLAVES_PAYLOAD)}")
    if list(payload["variables"]) != VARIABLES:
        raise ModeloIncompatible("Las variables del modelo no coinciden con VARIABLES")
    if payload["version"] != VERSION_MODELO:
        raise ModeloIncompatible(
            f"Version del modelo {payload['version']!r}; se esperaba {VERSION_MODELO!r}"
        )

    return ModeloCargado(
        modelo=payload["modelo"], version=payload["version"], variables=list(payload["variables"])
    )
