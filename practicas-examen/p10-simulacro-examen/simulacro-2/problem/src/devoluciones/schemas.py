"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MIN_EUR_POR_ARTICULO = 1.0



# | Campo | Tipo | Regla |
# |---|---|---|
# | `importe_eur` | decimal | mayor que 0 y como máximo 10000 |
# | `num_articulos` | entero | de 1 a 50 |
# | `categoria` | texto | `moda`, `electronica` u `hogar`; se aceptan mayúsculas y espacios (`" MODA "` → `"moda"`) |
# | `dias_entrega` | entero | de 0 a 30 |
# | `descuento_pct` | entero | de 0 a 90 |
# | `es_cliente_nuevo` | booleano | |

# - No se admiten campos que no estén en la tabla.
# - **Regla entre campos:** el importe debe ser **al menos** 1 € por artículo
#   (`importe_eur >= num_articulos * MIN_EUR_POR_ARTICULO`). Mensaje:
#   `El importe no llega a 1 euro por articulo`.

TipoCategoria = Literal["moda", "electronica", "hogar"]

class PedidoEntrada(BaseModel):
    """Datos de un pedido."""
    model_config = ConfigDict(extra='forbid')
    # TODO B1: contrato de entrada (tabla del enunciado):
    #   - rechazar campos desconocidos;
    #   - los 6 campos con su tipo y sus rangos;
    #   - `categoria` normalizada (espacios y mayusculas) antes de validarla;
    #   - regla entre campos: el importe debe ser al menos
    #     num_articulos * MIN_EUR_POR_ARTICULO.
    #     Mensaje: "El importe no llega a 1 euro por articulo".
    importe_eur: float = Field(gt=0, le=10000)
    num_articulos: int = Field(ge=1, le=50)
    categoria: TipoCategoria = Field()
    dias_entrega: int = Field(ge=0, le=30)
    descuento_pct: int = Field(ge=0, le=90)
    es_cliente_nuevo: bool = Field()

    @field_validator('categoria', mode='before')
    @classmethod
    def validate_categoria(cls, value):
        return value.strip().lower()

    @model_validator(mode="after")
    def validate_importe(self):
        if self.num_articulos * MIN_EUR_POR_ARTICULO > self.importe_eur:
            raise ValueError("El importe no llega a 1 euro por articulo")
        return self
    
    
class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO B2: probabilidad_devolucion (0 a 1), riesgo ("bajo", "medio" o
    #   "alto") y version_modelo (texto).
    probabilidad_devolucion: float = Field(ge=0, le=1)
    riesgo: Literal['bajo', 'medio', 'alto'] = Field()
    version_modelo: str = Field(min_length=1)
    


class InfoModelo(BaseModel):
    """Respuesta de GET /modelo (HECHO)."""

    version: str
    variables: list[str]
