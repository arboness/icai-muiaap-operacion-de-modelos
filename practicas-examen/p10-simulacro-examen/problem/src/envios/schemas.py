"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

MAX_KM_NACIONAL = 1500


TipoTransportista = Literal['rapido', 'estandar', 'economico']
TipoNivel = Literal['a_tiempo', 'riesgo', 'retraso_probable']

class EnvioEntrada(BaseModel):
    """Datos de un envio."""
    model_config = ConfigDict(extra='forbid')

    # TODO B1: contrato de entrada (tabla del enunciado):
    #   - rechazar campos desconocidos;
    #   - los 6 campos con su tipo y sus rangos;
    #   - `transportista` normalizado (espacios y mayusculas) antes de validarlo;
    #   - regla entre campos: un envio NO internacional no puede superar
    #     MAX_KM_NACIONAL km. Mensaje: "Un envio nacional no puede superar 1500 km".
    
    distancia_km: float = Field(gt=0, le=5000)
    peso_kg: float = Field(gt=0, le=70)
    dias_prometidos: int = Field(ge=1, le=15)
    transportista: TipoTransportista = Field()
    es_internacional: bool = Field()
    envios_en_cola: int = Field(ge=0, le=1000)
    
    
    @field_validator('transportista', mode='before')
    @classmethod
    def transportista_validator(cls, value):
        if value:
            return value.strip().lower()
        return value
    
    
    @model_validator(mode='after')
    def validate_km(self):
        if self.distancia_km > MAX_KM_NACIONAL and not self.es_internacional:
            raise ValueError(f"Un envio nacional no puede superar {MAX_KM_NACIONAL} km")

        return self


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO B2: probabilidad_retraso (0 a 1), nivel ("a_tiempo", "riesgo" o
    #   "retraso_probable") y version_modelo (texto).
    probabilidad_retraso: float = Field(ge=0, le=1)
    nivel: TipoNivel = Field()
    version_modelo: str = Field()