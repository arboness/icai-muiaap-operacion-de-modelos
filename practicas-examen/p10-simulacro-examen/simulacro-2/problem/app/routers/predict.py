"""POST /predict y GET /modelo: riesgo de devolucion de un pedido (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import MENSAJE_MODELO_NO_DISPONIBLE, ModeloDep
from app.security import MENSAJE_NO_AUTORIZADO, verificar_token
from devoluciones.inference import predecir
from devoluciones.schemas import InfoModelo, PedidoEntrada, PrediccionSalida

# TODO C3a: todas las rutas de este router exigen el token.
router = APIRouter(tags=["prediccion"], dependencies=[Depends(verificar_token)])


# TODO C3b: POST /predict
#   - cuerpo PedidoEntrada, respuesta PrediccionSalida, modelo con ModeloDep;
#   - documenta en `responses` los codigos 401 y 503.
@router.post("/predict",
             responses={
                 401: {"401": MENSAJE_NO_AUTORIZADO},
                 503: {"503": MENSAJE_MODELO_NO_DISPONIBLE}
             })

def predecir_post(body: PedidoEntrada, modelo: ModeloDep)->PrediccionSalida:
    return predecir(body, modelo)
    
@router.get("/modelo",
            responses={
                 401: {"401": MENSAJE_NO_AUTORIZADO},
                 503: {"503": MENSAJE_MODELO_NO_DISPONIBLE}
             })
def modelo_get(model: ModeloDep)->InfoModelo:
    if model:
        return InfoModelo(variables=model.variables, version=model.version)
# TODO C3c: GET /modelo
#   - respuesta InfoModelo con la version y las variables del modelo cargado;
#   - documenta tambien 401 y 503.
