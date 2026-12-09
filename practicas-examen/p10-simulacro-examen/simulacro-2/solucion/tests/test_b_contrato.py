"""Bloque B - Contratos Pydantic (NO MODIFICAR)."""
import pytest
from pydantic import ValidationError

from devoluciones.schemas import PedidoEntrada, PrediccionSalida

# --- B1: PedidoEntrada ----------------------------------------------------------------


def test_b1_pedido_valido(caso_ok):
    assert PedidoEntrada(**caso_ok).model_dump() == caso_ok


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("importe_eur", 0),
        ("importe_eur", 10000.01),
        ("num_articulos", 0),
        ("num_articulos", 51),
        ("dias_entrega", -1),
        ("dias_entrega", 31),
        ("descuento_pct", -5),
        ("descuento_pct", 91),
    ],
)
def test_b1_fuera_de_rango(caso_ok, campo, valor):
    caso_ok[campo] = valor
    with pytest.raises(ValidationError) as error:
        PedidoEntrada(**caso_ok)
    assert error.value.errors()[0]["loc"] == (campo,)


@pytest.mark.parametrize(
    "limite",
    [{"importe_eur": 10000}, {"num_articulos": 50, "importe_eur": 500}, {"dias_entrega": 0}, {"descuento_pct": 90}],
)
def test_b1_limites_validos(caso_ok, limite):
    caso_ok.update(limite)
    PedidoEntrada(**caso_ok)


def test_b1_campo_inventado(caso_ok):
    caso_ok["cupon"] = "BLACKFRIDAY"
    with pytest.raises(ValidationError, match="cupon"):
        PedidoEntrada(**caso_ok)


def test_b1_falta_un_campo(caso_ok):
    del caso_ok["categoria"]
    with pytest.raises(ValidationError, match="categoria"):
        PedidoEntrada(**caso_ok)


def test_b1_articulos_decimales(caso_ok):
    caso_ok["num_articulos"] = 2.5
    with pytest.raises(ValidationError):
        PedidoEntrada(**caso_ok)


@pytest.mark.parametrize("texto", [" MODA ", "Electronica", "hogar"])
def test_b1_categoria_normalizada(caso_ok, texto):
    caso_ok["categoria"] = texto
    assert PedidoEntrada(**caso_ok).categoria == texto.strip().lower()


def test_b1_categoria_desconocida(caso_ok):
    caso_ok["categoria"] = "juguetes"
    with pytest.raises(ValidationError):
        PedidoEntrada(**caso_ok)


def test_b1_menos_de_1_euro_por_articulo(caso_ok):
    caso_ok.update(importe_eur=4.5, num_articulos=5)
    with pytest.raises(ValidationError, match="1 euro por articulo"):
        PedidoEntrada(**caso_ok)


def test_b1_justo_1_euro_por_articulo(caso_ok):
    caso_ok.update(importe_eur=5, num_articulos=5)
    PedidoEntrada(**caso_ok)


# --- B2: PrediccionSalida ---------------------------------------------------------------


def test_b2_salida_valida():
    salida = PrediccionSalida(probabilidad_devolucion=0.5, riesgo="medio", version_modelo="2.1.0")
    assert salida.model_dump() == {
        "probabilidad_devolucion": 0.5,
        "riesgo": "medio",
        "version_modelo": "2.1.0",
    }


@pytest.mark.parametrize(
    "datos",
    [
        {"probabilidad_devolucion": -0.1, "riesgo": "bajo", "version_modelo": "1"},
        {"probabilidad_devolucion": 0.5, "riesgo": "altisimo", "version_modelo": "1"},
        {"probabilidad_devolucion": 0.5, "riesgo": "medio"},
    ],
)
def test_b2_salida_invalida(datos):
    with pytest.raises(ValidationError):
        PrediccionSalida(**datos)
