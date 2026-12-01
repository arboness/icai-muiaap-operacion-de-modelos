"""GET /health: comprobar que la API esta viva (TU)."""
from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["salud"])

@router.get("")
def health()->dict[str, str]:
    return {"status": "ok"}
# TODO 2: ruta GET /health que devuelva {"status": "ok"}. Anota el tipo de
#   retorno (dict[str, str]) y escribe un docstring: FastAPI lo muestra en /docs.
#   Comprobacion: tests/test_api.py::test_health
