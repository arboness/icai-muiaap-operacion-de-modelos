"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass

import pytest

from devoluciones import train
from devoluciones.config import RUTA_MODELO
from devoluciones.data.features import VARIABLES
from devoluciones.model.cargador import ModeloCargado

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-Token": CLAVE_TEST}

CASO_OK = {
    "importe_eur": 60.0,
    "num_articulos": 2,
    "categoria": "hogar",
    "dias_entrega": 2,
    "descuento_pct": 0,
    "es_cliente_nuevo": False,
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def modelo_en_disco():
    """Garantiza que existe models/modelo_devoluciones.joblib (equivale a uv run entrenar)."""
    if not RUTA_MODELO.exists():
        modelo, _ = train.entrenar()
        train.guardar(modelo)
    return RUTA_MODELO


@pytest.fixture
def caso_ok():
    return dict(CASO_OK)


@dataclass
class ModeloFalso:
    """Doble de prueba: siempre devuelve la misma probabilidad."""

    probabilidad: float

    def predict_proba(self, fila):
        assert list(fila.columns) == VARIABLES, "La fila debe tener las columnas de VARIABLES"
        return [[1 - self.probabilidad, self.probabilidad]]


def modelo_falso(probabilidad: float = 0.7) -> ModeloCargado:
    return ModeloCargado(modelo=ModeloFalso(probabilidad), version="test", variables=list(VARIABLES))
