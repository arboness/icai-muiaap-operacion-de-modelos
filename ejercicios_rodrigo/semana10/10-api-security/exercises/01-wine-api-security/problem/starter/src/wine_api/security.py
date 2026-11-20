"""Autenticación por API key y autorización por scopes.

- Autenticación (401): ¿quién llama? La clave de `X-API-Key` debe coincidir con
  la de algún cliente configurado.
- Autorización (403): ¿qué puede hacer? El cliente debe tener el scope que
  exige el router.

La clave nunca se devuelve ni se registra en los logs.
"""

import logging
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import Security
from fastapi.security import APIKeyHeader

from wine_api.dependencies import RequestIdDep, SettingsDep
from wine_api.errors import AuthenticationError, PermissionDeniedError
from wine_api.settings import Scope

logger = logging.getLogger("wine_api.security")

API_KEY_HEADER = "X-API-Key"

# auto_error=False: si falta la cabecera llega `None` y somos nosotros quienes
# lanzamos AuthenticationError, para conservar el sobre ErrorResponse.
api_key_header = APIKeyHeader(
    name=API_KEY_HEADER,
    auto_error=False,
    description="API key del cliente. La entrega el equipo que opera el servicio.",
)

ApiKeyDep = Annotated[str | None, Security(api_key_header)]


@dataclass(frozen=True)
class AuthenticatedClient:
    """Cliente ya autenticado. No guarda la clave: no la necesita nadie más."""

    name: str
    scopes: frozenset[str]
    rate_limit_per_minute: int


def authenticate_client(
    settings: SettingsDep, request_id: RequestIdDep, api_key: ApiKeyDep
) -> AuthenticatedClient:
    """Identifica al cliente por su API key o lanza `AuthenticationError`."""

    matched: str | None = None
    if api_key:
        presented = api_key.encode()
        # compare_digest tarda lo mismo acierte o falle en el primer carácter,
        # así que no filtra cuántos caracteres coinciden. Se recorren todos los
        # clientes sin cortar al primer acierto.
        for name, config in settings.clients.items():
            expected = config.key.get_secret_value().encode()
            if secrets.compare_digest(presented, expected):
                matched = name
    if matched is None:
        logger.warning(
            "Rejected request without a valid API key (request_id=%s, key_present=%s)",
            request_id,
            bool(api_key),
        )
        raise AuthenticationError()
    config = settings.clients[matched]
    return AuthenticatedClient(
        name=matched,
        scopes=frozenset(config.scopes),
        rate_limit_per_minute=config.rate_limit_per_minute,
    )


ClientDep = Annotated[AuthenticatedClient, Security(authenticate_client)]


def require_scope(scope: Scope) -> Callable[..., AuthenticatedClient]:
    """Crea una dependencia que exige `scope`; se declara en el `APIRouter`.

    Falta de scope es 403 y no 401: el cliente ya se ha identificado y volver a
    autenticarse con la misma clave no le daría acceso.
    """

    def check_scope(client: ClientDep, request_id: RequestIdDep) -> AuthenticatedClient:
        if scope not in client.scopes:
            logger.warning(
                "Client %s lacks scope %s (request_id=%s)",
                client.name,
                scope,
                request_id,
            )
            raise PermissionDeniedError()
        return client

    return check_scope
