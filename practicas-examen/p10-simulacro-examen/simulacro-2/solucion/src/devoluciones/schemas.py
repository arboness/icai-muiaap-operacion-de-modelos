"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MIN_EUR_POR_ARTICULO = 1.0


class PedidoEntrada(BaseModel):
    """Datos de un pedido."""

    model_config = ConfigDict(extra="forbid")

    importe_eur: float = Field(gt=0, le=10000)
    num_articulos: int = Field(ge=1, le=50)
    categoria: Literal["moda", "electronica", "hogar"]
    dias_entrega: int = Field(ge=0, le=30)
    descuento_pct: int = Field(ge=0, le=90)
    es_cliente_nuevo: bool

    @field_validator("categoria", mode="before")
    @classmethod
    def normalizar_categoria(cls, valor):
        return valor.strip().lower() if isinstance(valor, str) else valor

    @model_validator(mode="after")
    def importe_minimo_por_articulo(self):
        if self.importe_eur < self.num_articulos * MIN_EUR_POR_ARTICULO:
            raise ValueError("El importe no llega a 1 euro por articulo")
        return self


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    probabilidad_devolucion: float = Field(ge=0, le=1)
    riesgo: Literal["bajo", "medio", "alto"]
    version_modelo: str


class InfoModelo(BaseModel):
    """Respuesta de GET /modelo (HECHO)."""

    version: str
    variables: list[str]
