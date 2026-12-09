"""Bloque C - API FastAPI (NO MODIFICAR)."""
import pytest
from conftest import CABECERAS, modelo_falso
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app.main import app
from devoluciones.data.features import VARIABLES
from devoluciones.model.cargador import ModeloIncompatible

cliente = TestClient(app, headers=CABECERAS)
anonimo = TestClient(app)


@pytest.fixture
def con_modelo_falso():
    app.dependency_overrides[dependencias.obtener_modelo] = modelo_falso
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def modelo_prohibido():
    """Sin token valido el modelo no debe llegar a cargarse."""

    def no_debe_llamarse():
        raise AssertionError("Sin token no se debe cargar el modelo")

    app.dependency_overrides[dependencias.obtener_modelo] = no_debe_llamarse
    yield
    app.dependency_overrides.clear()


def test_c0_health_publico():
    assert anonimo.get("/health").json() == {"status": "ok"}


# --- C1: 503 si no hay modelo -------------------------------------------------------------


@pytest.mark.parametrize(
    "error", [FileNotFoundError("C:/ruta/secreta/modelo.joblib"), ModeloIncompatible("C:/ruta/secreta")]
)
def test_c1_503_si_no_hay_modelo(monkeypatch, caso_ok, error):
    def sin_modelo():
        raise error

    monkeypatch.setattr(dependencias, "cargar_modelo", sin_modelo)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "Modelo no disponible"}


def test_c1_obtener_modelo_real(modelo_en_disco):
    assert dependencias.obtener_modelo().version == "2.1.0"


# --- C2: token ------------------------------------------------------------------------------


@pytest.mark.parametrize("metodo, ruta", [("post", "/predict"), ("get", "/modelo")])
def test_c2_sin_cabecera_401(modelo_prohibido, caso_ok, metodo, ruta):
    respuesta = anonimo.request(metodo, ruta, json=caso_ok if metodo == "post" else None)
    assert respuesta.status_code == 401
    assert respuesta.json() == {"detail": "Token invalido o ausente"}


def test_c2_token_incorrecto_401(modelo_prohibido, caso_ok):
    respuesta = anonimo.post("/predict", json=caso_ok, headers={"X-Token": "malo"})
    assert respuesta.status_code == 401


def test_c2_cabecera_equivocada_401(modelo_prohibido, caso_ok):
    """La clave correcta en otra cabecera (X-API-Key) no vale."""
    respuesta = anonimo.post("/predict", json=caso_ok, headers={"X-API-Key": "clave-de-test"})
    assert respuesta.status_code == 401


def test_c2_sin_api_key_configurada_401(monkeypatch, modelo_prohibido, caso_ok):
    monkeypatch.delenv("API_KEY", raising=False)
    assert cliente.post("/predict", json=caso_ok).status_code == 401


# --- C3: POST /predict y GET /modelo --------------------------------------------------------


def test_c3_predict_ok(con_modelo_falso, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "probabilidad_devolucion": 0.7,
        "riesgo": "alto",
        "version_modelo": "test",
    }


def test_c3_predict_con_el_modelo_real(modelo_en_disco, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json()["version_modelo"] == "2.1.0"


@pytest.mark.parametrize(
    "cambio, campo", [({"descuento_pct": 95}, "descuento_pct"), ({"cupon": "X"}, "cupon")]
)
def test_c3_422_por_campo(con_modelo_falso, caso_ok, cambio, campo):
    caso_ok.update(cambio)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert campo in respuesta.json()["detail"][0]["loc"]


def test_c3_422_regla_importe(con_modelo_falso, caso_ok):
    caso_ok.update(importe_eur=3, num_articulos=10)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert "1 euro por articulo" in respuesta.json()["detail"][0]["msg"]


def test_c3_info_modelo(con_modelo_falso):
    respuesta = cliente.get("/modelo")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"version": "test", "variables": VARIABLES}


def test_c3_openapi():
    rutas = anonimo.get("/openapi.json").json()["paths"]
    operacion = rutas["/predict"]["post"]
    assert operacion["tags"] == ["prediccion"]
    assert {"401", "503"} <= operacion["responses"].keys()
    esquema = operacion["requestBody"]["content"]["application/json"]["schema"]
    assert esquema["$ref"].endswith("/PedidoEntrada")
    respuesta_ok = operacion["responses"]["200"]["content"]["application/json"]["schema"]
    assert respuesta_ok["$ref"].endswith("/PrediccionSalida")
    info = rutas["/modelo"]["get"]
    assert {"401", "503"} <= info["responses"].keys()
