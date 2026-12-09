# devoluciones — SOLUCIÓN DE REFERENCIA

> Esta carpeta es la **solución** del simulacro 2. Intenta primero la versión
> de `../problem/` sin mirarla.

Riesgo de devolucion de pedidos: modelo, API FastAPI y frontend Streamlit.

```
pyproject.toml, .gitignore, .env.example      proyecto y entorno            (A)
src/devoluciones/
  config.py           rutas y version                                       (HECHO)
  data/features.py    variables y preparar_fila()                           (HECHO)
  train.py            entrenamiento con datos sinteticos                    (HECHO)
  schemas.py          PedidoEntrada y PrediccionSalida                      (B1, B2)
  model/cargador.py   cargar_modelo()                                       (B3)
  inference.py        clasificar_riesgo() y predecir()                      (B4)
app/
  main.py, config.py, routers/health.py                                     (HECHO)
  dependencies.py     obtener_modelo() con 503                              (C1)
  security.py         verificar_token()                                     (C2)
  routers/predict.py  POST /predict y GET /modelo                           (C3)
frontend/
  app.py              interfaz Streamlit                                    (HECHO, no tocar)
  cliente_api.py      cliente HTTP de la API                                (C4)
tests/                test_a_*, test_b_*, test_c_*                          (HECHO, no tocar)
```

```bash
uv sync
uv run entrenar
uv run python scripts/nota.py
```
