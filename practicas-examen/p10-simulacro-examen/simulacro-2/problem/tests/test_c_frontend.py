"""Bloque C - Integracion del frontend con la API (NO MODIFICAR)."""
import cliente_api
import httpx
import pytest
from conftest import CABECERAS, modelo_falso
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

import app.dependencies as dependencias
from app.main import app as api
from devoluciones.config import RAIZ

RESPUESTA_OK = {"probabilidad_devolucion": 0.1, "riesgo": "bajo", "version_modelo": "x"}


@pytest.fixture
def con_api():
    """TestClient autorizado contra la API real, con un modelo falso."""
    api.dependency_overrides[dependencias.obtener_modelo] = modelo_falso
    yield TestClient(api, headers=CABECERAS)
    api.dependency_overrides.clear()


def simulado(manejador):
    return httpx.Client(base_url="http://api", transport=httpx.MockTransport(manejador))


# --- C4: crear_cliente ---------------------------------------------------------------------


def test_c4_crear_cliente(monkeypatch):
    monkeypatch.setattr(cliente_api, "API_URL", "http://api.ejemplo:9000")
    monkeypatch.setattr(cliente_api, "API_KEY", "clave-front")
    with cliente_api.crear_cliente() as cliente:
        assert str(cliente.base_url).rstrip("/") == "http://api.ejemplo:9000"
        assert cliente.headers["x-token"] == "clave-front"
        assert cliente.timeout.read == cliente_api.TIMEOUT_SEGUNDOS


# --- C4: consultar -------------------------------------------------------------------------


def test_c4_prediccion(con_api, caso_ok):
    respuesta = cliente_api.consultar(caso_ok, con_api)
    assert respuesta.ok is True
    assert respuesta.prediccion.riesgo == "alto"
    assert respuesta.errores == []


def test_c4_422_con_etiqueta(con_api, caso_ok):
    caso_ok["dias_entrega"] = 40
    respuesta = cliente_api.consultar(caso_ok, con_api)
    assert respuesta.ok is False
    assert respuesta.errores == ["Días de entrega: Input should be less than or equal to 30"]


def test_c4_422_regla_importe(con_api, caso_ok):
    caso_ok.update(importe_eur=3, num_articulos=10)
    respuesta = cliente_api.consultar(caso_ok, con_api)
    assert respuesta.errores == ["Pedido: El importe no llega a 1 euro por articulo"]


def test_c4_401(caso_ok):
    respuesta = cliente_api.consultar(caso_ok, TestClient(api))
    assert respuesta.ok is False
    assert respuesta.errores == [cliente_api.MENSAJE_NO_AUTORIZADO]


def test_c4_503(caso_ok, monkeypatch):
    def sin_modelo():
        raise FileNotFoundError("no hay modelo")

    monkeypatch.setattr(dependencias, "cargar_modelo", sin_modelo)
    respuesta = cliente_api.consultar(caso_ok, TestClient(api, headers=CABECERAS))
    assert respuesta.errores == [cliente_api.MENSAJE_MODELO_NO_DISPONIBLE]


@pytest.mark.parametrize("fallo", [httpx.ConnectError, httpx.ReadTimeout])
def test_c4_api_caida(caso_ok, fallo):
    def manejador(peticion):
        raise fallo("sin respuesta", request=peticion)

    respuesta = cliente_api.consultar(caso_ok, simulado(manejador))
    assert respuesta.errores == [cliente_api.MENSAJE_API_NO_DISPONIBLE]


@pytest.mark.parametrize(
    "respuesta_api",
    [
        httpx.Response(500, json={}),
        httpx.Response(404, json={"detail": "Not Found"}),
        httpx.Response(200, json={"raro": 1}),
        httpx.Response(200, text="esto no es JSON"),
    ],
    ids=["500", "404", "200_json_invalido", "200_no_json"],
)
def test_c4_respuesta_inesperada(caso_ok, respuesta_api):
    respuesta = cliente_api.consultar(caso_ok, simulado(lambda p: respuesta_api))
    assert respuesta.ok is False
    assert respuesta.errores == [cliente_api.MENSAJE_ERROR_INESPERADO]


def test_c4_envia_post_a_predict_en_json(caso_ok):
    vistas = []

    def manejador(peticion):
        vistas.append(peticion)
        return httpx.Response(200, json=RESPUESTA_OK)

    cliente_api.consultar(caso_ok, simulado(manejador))
    assert vistas[0].method == "POST"
    assert vistas[0].url.path == "/predict"
    assert vistas[0].headers["content-type"] == "application/json"


def test_c4_cliente_ajeno_no_se_cierra(caso_ok):
    cliente = simulado(lambda p: httpx.Response(200, json=RESPUESTA_OK))
    cliente_api.consultar(caso_ok, cliente)
    assert not cliente.is_closed


def test_c4_sin_cliente_crea_uno_y_lo_cierra(caso_ok, monkeypatch):
    creados = []

    def crear():
        creados.append(simulado(lambda p: httpx.Response(200, json=RESPUESTA_OK)))
        return creados[-1]

    monkeypatch.setattr(cliente_api, "crear_cliente", crear)
    assert cliente_api.consultar(caso_ok).ok is True
    assert creados[0].is_closed


# --- Todo junto: la app Streamlit contra la API ------------------------------------------------


def test_c4_app_streamlit_contra_la_api(modelo_en_disco, monkeypatch):
    monkeypatch.setattr(cliente_api, "crear_cliente", lambda: TestClient(api, headers=CABECERAS))
    pagina = AppTest.from_file(str(RAIZ / "frontend" / "app.py"), default_timeout=30)
    pagina.run()
    pagina.button[0].click().run()
    assert not pagina.exception
    assert len(pagina.metric) == 1
    assert any("Modelo 2.1.0" in c.value for c in pagina.caption)
