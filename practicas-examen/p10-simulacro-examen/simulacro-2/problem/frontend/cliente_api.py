"""Cliente HTTP que conecta el frontend con la API (C4).

Configuracion (entorno o .env): API_URL y API_KEY.
"""
import os
from dataclasses import dataclass, field

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from devoluciones.schemas import PrediccionSalida

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "")
TIMEOUT_SEGUNDOS = 5.0

# (HECHO)
ETIQUETAS = {
    "importe_eur": "Importe (€)",
    "num_articulos": "Número de artículos",
    "categoria": "Categoría",
    "dias_entrega": "Días de entrega",
    "descuento_pct": "Descuento (%)",
    "es_cliente_nuevo": "Cliente nuevo",
}
MENSAJE_API_NO_DISPONIBLE = "No se puede conectar con el servicio de predicción."
MENSAJE_NO_AUTORIZADO = "El frontend no está autorizado a usar la API (revisar API_KEY)."
MENSAJE_MODELO_NO_DISPONIBLE = "El modelo no está disponible en este momento."
MENSAJE_ERROR_INESPERADO = "Ha ocurrido un error inesperado."


@dataclass
class Respuesta:
    """Lo que recibe app.py (HECHO)."""

    ok: bool
    prediccion: PrediccionSalida | None = None
    errores: list[str] = field(default_factory=list)


def traducir_errores(detalle: list[dict]) -> list[str]:
    """`detail` de un 422 de FastAPI -> frases con la etiqueta del formulario (HECHO)."""
    mensajes = []
    for error in detalle:
        loc = error.get("loc", [])
        etiqueta = ETIQUETAS.get(loc[1] if len(loc) > 1 else None, "Pedido")
        mensajes.append(f"{etiqueta}: {error.get('msg', '').removeprefix('Value error, ')}")
    return mensajes


def crear_cliente() -> httpx.Client:
    """Cliente con URL base, cabecera X-Token y timeout."""
    # TODO C4a
    return httpx.Client(
        base_url=API_URL,
        headers = {
            "X-Token": API_KEY
        },
        timeout=TIMEOUT_SEGUNDOS
    )


def consultar(valores: dict, cliente: httpx.Client | None = None) -> Respuesta:
    """POST /predict y traduccion del resultado a una Respuesta."""
    # TODO C4b: usa el cliente que te pasen o crea uno (y cierralo tu solo
    #   si lo has creado tu). Traduce el resultado:
    #     200 -> prediccion | 422 -> traducir_errores | 401 | 503 |
    #     API que no responde | cualquier otra cosa
    #   con los mensajes definidos arriba.
    hay_cliente = True
    if not cliente:
        hay_cliente = False
        cliente = crear_cliente()
    try:
        try:
            res = cliente.post(url="/predict", json=valores)
        except httpx.RequestError:
            return Respuesta(
                ok= False,
                prediccion=None,
                errores=[MENSAJE_API_NO_DISPONIBLE]   
            )
            
        if res.status_code == 200:
            try:
                prediccion = PrediccionSalida(**res.json())
                return Respuesta(
                    ok=True,
                    prediccion=prediccion
                )
            except (ValidationError, TypeError, ValueError):
                return Respuesta(
                    ok=False,
                    prediccion=None,
                    errores=[MENSAJE_ERROR_INESPERADO]
                )
                
        if res.status_code == 422:
            return Respuesta(
                ok= False,
                prediccion=None,
                errores=traducir_errores(res.json()['detail'])
            )
            
        if res.status_code == 401:
            return Respuesta(
                ok= False,
                prediccion=None,
                errores=[MENSAJE_NO_AUTORIZADO]
                
            )
            
        if res.status_code == 503:
            return Respuesta(
                ok= False,
                prediccion=None,
                errores=[MENSAJE_MODELO_NO_DISPONIBLE]
                
            )
        
        return Respuesta(
            ok= False,
            prediccion=None,
            errores=[MENSAJE_ERROR_INESPERADO]
        )
        
    finally:
        if not hay_cliente:
            cliente.close()
