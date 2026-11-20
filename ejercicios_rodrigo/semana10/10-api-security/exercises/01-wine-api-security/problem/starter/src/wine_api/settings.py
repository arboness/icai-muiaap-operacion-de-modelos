"""Configuración y secretos del servicio, leídos del entorno o de `.env`.

Todas las variables llevan el prefijo `WINE_API_`. Como ejemplo ya está migrada
`WINE_API_MODE`, que en S9 se leía con `os.environ`. Los tipos complejos
(`WINE_API_CLIENTS`, `WINE_API_CORS_ORIGINS`) se escribirán en JSON.
"""

from typing import Literal

from pydantic import BaseModel, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Scope = Literal["predict", "admin"]


class ClientConfig(BaseModel):
    """Credencial, permisos y cuota de un cliente de la API."""

    # SecretStr: el valor se muestra como '**********' en repr, str y dumps;
    # solo se lee explícitamente con `get_secret_value()` al comparar.
    key: SecretStr
    scopes: list[Scope]
    rate_limit_per_minute: int = Field(default=60, gt=0)


class Settings(BaseSettings):
    """Configuración validada al arrancar: si algo es inválido, no arranca."""

    model_config = SettingsConfigDict(
        env_prefix="WINE_API_", env_file=".env", extra="ignore"
    )

    mode: Literal["ready", "unavailable"] = "ready"

    # Valores por defecto seguros: sin clientes nadie se autentica (fail
    # closed) y CORS solo admite el front local de Streamlit.
    clients: dict[str, ClientConfig] = Field(default_factory=dict)
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:8501"])
    docs_enabled: bool = True

    @field_validator("cors_origins")
    @classmethod
    def _reject_wildcard_origin(cls, origins: list[str]) -> list[str]:
        # Un error de configuración debe impedir arrancar: es mejor que el
        # despliegue falle a que la API quede abierta a cualquier origen.
        if "*" in origins:
            raise ValueError("cors_origins must list explicit origins, not '*'")
        return origins
