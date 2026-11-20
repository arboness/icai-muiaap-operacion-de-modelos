"""Punto de entrada de la API: `fastapi dev` usa `wine_api.main:app`."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from wine_api.errors import install_error_handlers
from wine_api.predictor import Predictor, build_predictor
from wine_api.rate_limit import FixedWindowRateLimiter
from wine_api.request_id import request_id_middleware
from wine_api.routers import admin, health, predictions
from wine_api.settings import Settings

# 2.0.0: cambio mayor. Los payloads no cambian, pero exigir `X-API-Key` rompe a
# cualquier cliente de 1.x que llamaba sin clave.
API_VERSION = "2.0.0"

API_DESCRIPTION = """
Servicio de inferencia del proyecto **Wine Quality** de Operación de Modelos.

- Todas las respuestas incluyen `request_id` y la cabecera `X-Request-Id`.
- Todos los errores comparten el sobre `ErrorResponse`; programa contra
  `error.code`, no contra `error.message`.
- La predicción es determinista y docente: no es una garantía de calidad.

## Seguridad (2.0.0)

- **Autenticación:** envía tu API key en la cabecera `X-API-Key` (botón
  *Authorize*). Sin clave o con una clave incorrecta: `401 unauthorized`.
- **Autorización por scopes:** `predict` permite `POST /v1/predictions`;
  `admin` permite `GET /v1/admin/usage`. Clave válida sin el scope:
  `403 forbidden`.
- **Cuota:** cada cliente tiene un límite de peticiones por minuto (ventana
  fija). Las respuestas permitidas incluyen `X-RateLimit-Limit` y
  `X-RateLimit-Remaining`; al superarlo, `429 rate_limited` con `Retry-After`
  en segundos.
- `GET /health` es público y no consume cuota.
"""

OPENAPI_TAGS = [
    {"name": "health", "description": "Disponibilidad del servicio y del modelo."},
    {"name": "predictions", "description": "Inferencia de calidad de vino tinto."},
    {
        "name": "admin",
        "description": "Operación del servicio: consumo de cuota (scope `admin`).",
    },
]

# Cabeceras que el JavaScript del front necesita leer de las respuestas.
EXPOSED_HEADERS = [
    "X-Request-Id",
    "Retry-After",
    "X-RateLimit-Limit",
    "X-RateLimit-Remaining",
]


def create_app(
    predictor: Predictor | None = None,
    settings: Settings | None = None,
    rate_limiter: FixedWindowRateLimiter | None = None,
) -> FastAPI:
    """Crea la aplicación; los tests inyectan predictor, configuración y reloj."""

    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        app.state.predictor = predictor or build_predictor(settings.mode)
        yield

    # Ocultar la documentación solo reduce lo que se anuncia; la protección real
    # es la API key. Con docs_enabled=False las tres rutas responden 404.
    docs_enabled = settings.docs_enabled
    app = FastAPI(
        title="Wine Quality API",
        version=API_VERSION,
        summary="Predicción de la banda de calidad de vinos tintos.",
        description=API_DESCRIPTION,
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.settings = settings
    app.state.rate_limiter = rate_limiter or FixedWindowRateLimiter()

    app.middleware("http")(request_id_middleware)
    # CORS se añade el último, así es el middleware más externo: responde al
    # preflight OPTIONS (que el navegador envía sin X-API-Key) antes de llegar
    # a las rutas protegidas.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key"],
        allow_credentials=False,
        expose_headers=EXPOSED_HEADERS,
    )
    install_error_handlers(app)
    app.include_router(health.router)
    app.include_router(predictions.router)
    app.include_router(admin.router)
    return app


app = create_app()
