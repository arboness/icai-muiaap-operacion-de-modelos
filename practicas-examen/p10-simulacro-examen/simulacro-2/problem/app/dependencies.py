"""Dependencia que entrega el modelo a las rutas (C1)."""
from typing import Annotated

from fastapi import Depends, HTTPException, status

from devoluciones.model.cargador import ModeloCargado, ModeloIncompatible, cargar_modelo

MENSAJE_MODELO_NO_DISPONIBLE = "Modelo no disponible"


def obtener_modelo() -> ModeloCargado:
    """Modelo cargado, o 503 si no se puede cargar."""
    # TODO C1: si el modelo no esta disponible (no existe o es incompatible),
    #   responde 503 con {"detail": "Modelo no disponible"} sin filtrar
    #   detalles internos.
    try:
        modelo = cargar_modelo()
    except (ModeloIncompatible, FileNotFoundError) as e:
        raise HTTPException(
            status_code=503,
            detail=MENSAJE_MODELO_NO_DISPONIBLE
        )
    
    return modelo


# (HECHO) Tipo para pedir el modelo en una ruta: def ruta(modelo: ModeloDep)
ModeloDep = Annotated[ModeloCargado, Depends(obtener_modelo)]
