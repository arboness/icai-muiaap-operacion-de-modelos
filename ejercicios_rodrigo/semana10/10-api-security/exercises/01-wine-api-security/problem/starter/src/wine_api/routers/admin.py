from fastapi import APIRouter, Depends

from wine_api.dependencies import RequestIdDep, SettingsDep
from wine_api.rate_limit import RateLimiterDep
from wine_api.routers import SECURITY_RESPONSES
from wine_api.schemas import ClientUsage, UsageResponse
from wine_api.security import require_scope

router = APIRouter(
    prefix="/v1/admin",
    tags=["admin"],
    dependencies=[Depends(require_scope("admin"))],
    responses={**SECURITY_RESPONSES},
)


@router.get(
    "/usage",
    summary="Consultar el consumo de cuota de cada cliente",
    response_description="Peticiones en la ventana actual y límite por cliente.",
)
def read_usage(
    settings: SettingsDep, limiter: RateLimiterDep, request_id: RequestIdDep
) -> UsageResponse:
    """Devuelve, por cliente configurado y ordenado por nombre, cuántas
    peticiones lleva en la ventana actual del rate limit y su límite por minuto.

    Requiere una API key con scope `admin` (cliente `ops`). Solo expone el
    **nombre** de cada cliente: nunca sus claves. No consume cuota, para poder
    diagnosticar a un cliente bloqueado.
    """

    clients = [
        ClientUsage(
            client=name,
            requests_in_window=limiter.usage(name),
            limit=settings.clients[name].rate_limit_per_minute,
        )
        for name in sorted(settings.clients)
    ]
    return UsageResponse(clients=clients, request_id=request_id)
