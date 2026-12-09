"""Autenticacion con la cabecera X-Token (C2)."""
import secrets
from typing import Annotated

from fastapi import Header, HTTPException, status

from app.config import obtener_api_key

MENSAJE_NO_AUTORIZADO = "Token invalido o ausente"


def verificar_token(x_token: Annotated[str | None, Header()] = None) -> None:
    """401 si no hay clave configurada, si falta la cabecera o si no coincide."""
    esperada = obtener_api_key()
    if not esperada or not x_token or not secrets.compare_digest(x_token, esperada):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MENSAJE_NO_AUTORIZADO,
            headers={"WWW-Authenticate": "X-Token"},
        )
