"""Routers de la API agrupados por recurso."""

from typing import Any

from wine_api.schemas import ErrorResponse

# Respuestas comunes a todo router protegido por API key y scope.
SECURITY_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {
        "model": ErrorResponse,
        "description": "Falta `X-API-Key` o no es válida (`WWW-Authenticate: ApiKey`).",
    },
    403: {
        "model": ErrorResponse,
        "description": "La API key es válida pero no tiene el scope necesario.",
    },
}
