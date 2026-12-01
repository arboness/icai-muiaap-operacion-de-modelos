"""Artefacto del modelo: una carpeta con model.joblib + manifest.json (TU).

El manifiesto describe el modelo (version, variables, metricas, version de
sklearn) para poder comprobar, ANTES de predecir, que el artefacto corresponde
con el codigo que lo va a usar.

    models/cancelacion/
      model.joblib
      manifest.json
"""
from dataclasses import dataclass
from datetime import datetime, timezone, UTC
import os
from pathlib import Path
from typing import Any

import joblib
import sklearn
from pydantic import BaseModel, ConfigDict, Field

from reservas.config import RUTA_ARTEFACTO, VERSION_MODELO
from reservas.data.features import VARIABLES

NOMBRE_MODELO = "model.joblib"
NOMBRE_MANIFIESTO = "manifest.json"


class ArtefactoIncompatible(ValueError):
    """El artefacto existe pero no corresponde con el codigo actual (HECHO)."""


class Manifiesto(BaseModel):
    """Contenido de manifest.json."""

    model_config = ConfigDict(extra="forbid")

    version_modelo: str = Field(
        description="Version del modelo guardado (p. ej. '1.0.0'); identifica el artefacto."
    )
    fecha_entrenamiento: datetime = Field(
        description="Momento del entrenamiento en UTC; en el JSON se guarda como texto ISO 8601."
    )
    variables: list[str] = Field(
        description="Nombres de las variables de entrada, en el mismo orden que espera el modelo."
    )
    metricas: dict[str, float] = Field(
        description="Metricas de evaluacion del modelo, nombre -> valor (p. ej. {'mae': 0.12})."
    )
    version_sklearn: str = Field(
        description="Version de scikit-learn con la que se entreno; el modelo debe cargarse con la misma."
    )


@dataclass(frozen=True)
class Artefacto:
    """Modelo cargado junto con su manifiesto (HECHO)."""

    modelo: Any
    manifiesto: Manifiesto


def guardar_artefacto(
    modelo, metricas: dict, carpeta: Path = RUTA_ARTEFACTO, version: str = VERSION_MODELO
) -> Path:
    """Guarda model.joblib y manifest.json en `carpeta` y devuelve la carpeta."""
    # TODO 2: crea la carpeta (con sus padres), guarda el modelo con joblib y
    #   escribe el manifiesto. La fecha es datetime.now(timezone.utc), las
    #   variables son VARIABLES y la version de sklearn es sklearn.__version__.
    #   Construye un Manifiesto y escribelo con model_dump_json(indent=2):
    #   asi el fichero siempre cumple el contrato.
    #   Comprobacion: tests/test_artefacto.py::test_guardar_* y test_contenido_del_manifiesto
    
    carpeta.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, carpeta / NOMBRE_MODELO)
    
    manifiesto = Manifiesto(version_modelo = version, fecha_entrenamiento=datetime.now(UTC),metricas=metricas, variables=VARIABLES, version_sklearn=sklearn.__version__)
    (carpeta / NOMBRE_MANIFIESTO).write_text(manifiesto.model_dump_json(indent=4, ensure_ascii=False), encoding='utf-8')

    return carpeta
    
def leer_manifiesto(carpeta: Path = RUTA_ARTEFACTO) -> Manifiesto:
    """Lee y valida manifest.json."""
    # TODO 3: si el fichero no existe, FileNotFoundError con un mensaje que diga
    #   como generarlo ("uv run entrenar"). Si existe, validalo con
    #   Manifiesto.model_validate_json (un manifiesto incompleto debe fallar
    #   con ValidationError, no mas tarde con un KeyError).
    #   Comprobacion: tests/test_artefacto.py::test_leer_manifiesto_*
    ruta = carpeta / NOMBRE_MANIFIESTO
    if not ruta.exists():
        raise FileNotFoundError("El artefacto no existe. Para generarlo, ejecute uv run entrenar desde la ríz del proyecto")

    manifiesto_json = (ruta).read_text(encoding='utf-8')
    
    manifiesto = Manifiesto.model_validate_json(manifiesto_json)
    
    return manifiesto


def cargar_artefacto(carpeta: Path = RUTA_ARTEFACTO) -> Artefacto:
    """Lee el manifiesto, comprueba que es compatible y carga el modelo."""
    # TODO 4: en este orden:
    #   1) lee el manifiesto;
    #   2) si sus variables no son exactamente VARIABLES (mismo orden), lanza
    #      ArtefactoIncompatible explicando la diferencia;
    #   3) si falta model.joblib, FileNotFoundError ("uv run entrenar");
    #   4) devuelve Artefacto(modelo=..., manifiesto=...).
    #   Comprobacion: tests/test_artefacto.py::test_ida_y_vuelta_* y test_cargar_*
    manifiesto = leer_manifiesto(carpeta)
    var_dif = []
    for i, variable in enumerate(VARIABLES):
        if manifiesto.variables[i] != variable:
            var_dif.append(manifiesto.variables[i])
    if len(var_dif) > 0:
        raise ArtefactoIncompatible(f"""Error al verificar las variables. 
                                    Las siguientes variables no se encuentran en la posición adecuada:
                                    {var_dif}.
                                    """)
    if not (carpeta / NOMBRE_MODELO).exists():
        raise FileNotFoundError("El artefacto no existe. Para generarlo, ejecute uv run entrenar desde la ríz del proyecto")
    
    modelo = joblib.load(carpeta / NOMBRE_MODELO)
    
    return Artefacto(modelo, manifiesto)
