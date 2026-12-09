"""Bloque B - Carga del modelo e inferencia (NO MODIFICAR)."""
import joblib
import pytest
from conftest import modelo_falso

from devoluciones import inference
from devoluciones.config import VERSION_MODELO
from devoluciones.data.features import VARIABLES
from devoluciones.model import cargador
from devoluciones.schemas import PedidoEntrada, PrediccionSalida

PEDIDO_ARRIESGADO = {
    "importe_eur": 3000.0,
    "num_articulos": 40,
    "categoria": "moda",
    "dias_entrega": 25,
    "descuento_pct": 80,
    "es_cliente_nuevo": True,
}

# --- B3: cargar_modelo --------------------------------------------------------------------


def test_b3_carga_el_modelo_de_disco(modelo_en_disco):
    cargado = cargador.cargar_modelo()
    assert isinstance(cargado, cargador.ModeloCargado)
    assert hasattr(cargado.modelo, "predict_proba")
    assert cargado.version == VERSION_MODELO
    assert cargado.variables == VARIABLES


def test_b3_se_carga_una_sola_vez(modelo_en_disco):
    assert cargador.cargar_modelo() is cargador.cargar_modelo()


def test_b3_fichero_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="uv run entrenar"):
        cargador.cargar_modelo(tmp_path / "no_existe.joblib")


@pytest.mark.parametrize(
    "payload",
    [
        "no soy un dict",
        {"modelo": object(), "variables": list(VARIABLES)},
        {"modelo": object(), "variables": VARIABLES[:-1], "version": VERSION_MODELO},
        {"modelo": object(), "variables": list(VARIABLES), "version": "0.9.0"},
    ],
    ids=["no_es_dict", "falta_version", "faltan_variables", "version_distinta"],
)
def test_b3_payload_incompatible(tmp_path, payload):
    ruta = tmp_path / "modelo.joblib"
    joblib.dump(payload, ruta)
    with pytest.raises(cargador.ModeloIncompatible):
        cargador.cargar_modelo(ruta)


def test_b3_modelo_incompatible_es_value_error():
    assert issubclass(cargador.ModeloIncompatible, ValueError)


# --- B4: inferencia -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "probabilidad, riesgo",
    [
        (0.0, "bajo"),
        (0.2999, "bajo"),
        (0.30, "medio"),
        (0.5999, "medio"),
        (0.60, "alto"),
        (1.0, "alto"),
    ],
)
def test_b4_clasificar_riesgo(probabilidad, riesgo):
    assert inference.clasificar_riesgo(probabilidad) == riesgo


def test_b4_predecir_con_modelo_inyectado(caso_ok):
    resultado = inference.predecir(PedidoEntrada(**caso_ok), modelo_falso(0.123456))
    assert isinstance(resultado, PrediccionSalida)
    assert resultado.model_dump() == {
        "probabilidad_devolucion": 0.1235,
        "riesgo": "bajo",
        "version_modelo": "test",
    }


def test_b4_predecir_con_el_modelo_real(modelo_en_disco, caso_ok):
    seguro = inference.predecir(PedidoEntrada(**caso_ok))
    arriesgado = inference.predecir(PedidoEntrada(**PEDIDO_ARRIESGADO))
    assert seguro.version_modelo == VERSION_MODELO
    assert arriesgado.probabilidad_devolucion > seguro.probabilidad_devolucion
    assert arriesgado.riesgo == "alto"
