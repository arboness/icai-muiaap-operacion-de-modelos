"""POST /predict y GET /modelo: riesgo de devolucion de un pedido (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_token
from devoluciones.inference import predecir
from devoluciones.schemas import InfoModelo, PedidoEntrada, PrediccionSalida

ERRORES = {
    401: {"description": "Token invalido o ausente"},
    503: {"description": "Modelo no disponible"},
}

router = APIRouter(tags=["prediccion"], dependencies=[Depends(verificar_token)])


@router.post("/predict", response_model=PrediccionSalida, responses=ERRORES)
def predict(pedido: PedidoEntrada, modelo: ModeloDep) -> PrediccionSalida:
    """Probabilidad de que el pedido se devuelva y nivel de riesgo."""
    return predecir(pedido, modelo)


@router.get("/modelo", response_model=InfoModelo, responses=ERRORES)
def info_modelo(modelo: ModeloDep) -> InfoModelo:
    """Version y variables del modelo en servicio."""
    return InfoModelo(version=modelo.version, variables=modelo.variables)
