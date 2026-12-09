"""Autenticacion con la cabecera X-Token (C2)."""
import secrets
from typing import Annotated

from fastapi import Header, HTTPException, status

from app.config import obtener_api_key

MENSAJE_NO_AUTORIZADO = "Token invalido o ausente"


def verificar_token(x_token: Annotated[str | None, Header()] = None) -> None:
    """401 si no hay clave configurada, si falta la cabecera o si no coincide."""
    # TODO C2: 401 con detail=MENSAJE_NO_AUTORIZADO en los tres casos.
    #   Compara de forma segura.
    api_key = obtener_api_key()
    if api_key is None or x_token is None or not secrets.compare_digest(api_key, x_token):
        raise HTTPException(
            status_code=401,
            detail=MENSAJE_NO_AUTORIZADO
        )

