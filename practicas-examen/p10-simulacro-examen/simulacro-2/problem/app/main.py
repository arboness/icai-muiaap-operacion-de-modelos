"""Punto de entrada de la API (HECHO).

Arranque, desde la raiz del proyecto:  uv run uvicorn app.main:app --reload
"""
from fastapi import FastAPI

from app.routers import health, predict

app = FastAPI(
    title="API de riesgo de devolucion de pedidos",
    description="Predice si un pedido online se devolvera (datos sinteticos).",
    version="2.1.0",
)

app.include_router(health.router)
app.include_router(predict.router)
