# Simulacro de examen 2 - ¿Se devolverá este pedido?

Operación de Modelos (MUIAAp) · Comillas ICAI

Duración: **2 horas**, individual. Puedes consultar la documentación oficial
(uv, Pydantic, FastAPI, httpx, Streamlit) y tus prácticas anteriores.

## Contexto

Una tienda online quiere detectar, en el momento de la compra, los pedidos
con muchas probabilidades de acabar devueltos (para revisar tallas, ofrecer
ayuda o ajustar el descuento). El equipo de datos ha entrenado un modelo (con
datos **sintéticos**) y otro equipo ha hecho la interfaz en Streamlit. A ti te
toca dejar el proyecto bien configurado, escribir el contrato y la carga del
modelo, exponerlo como API protegida y conectar la interfaz.

```
Streamlit (HECHO)  ->  cliente_api.py (C4)  ->  POST /predict   ->  FastAPI (C1-C3)
                                                GET  /modelo          |
                                                X-Token               v
                              PedidoEntrada (B1) -> cargar_modelo (B3) -> predecir (B4) -> PrediccionSalida (B2)
```

Es un dominio **nuevo**, pero todo lo que necesitas lo has practicado en las
prácticas 1-10. Los comentarios `TODO` del proyecto son escuetos: el detalle
está en este enunciado. **Ojo con las diferencias** respecto al simulacro
anterior: la cabecera de autenticación, la comprobación de versión del modelo
y la ruta extra `GET /modelo`.

## Arranque

```bash
uv sync
uv run python -m devoluciones.train   # entrena y guarda models/modelo_devoluciones.joblib
uv run pytest                         # al empezar: casi todo en rojo
uv run python scripts/nota.py         # nota orientativa por bloques
```

`models/` no está en el repositorio: los tests generan el modelo si falta.

## Bloque A - Proyecto y entorno (2 puntos)

**A1. `pyproject.toml`** tiene cuatro problemas. Arréglalos con comandos de
`uv` siempre que sea posible:

- falta el servidor ASGI para poder arrancar la API con `uv run uvicorn ...`;
- `pytest` y `ruff` están declarados como dependencias del proyecto, pero solo
  se usan para desarrollar: deben ir al grupo `dev`;
- no existe el comando `uv run entrenar`, que debe ejecutar
  `devoluciones.train:main`;
- el equipo ha decidido que la versión mínima de Python es la 3.12
  (`requires-python = ">=3.12"`), en línea con `.python-version`.

**A2. Qué se versiona y qué no:**

- `.gitignore` debe excluir también los modelos generados (`models/`) y el
  fichero de secretos (`.env`);
- crea `.env.example` con las tres variables que usa el proyecto, `API_KEY`,
  `API_URL` y `MODEL_PATH`, con valores de ejemplo (nunca una clave real).

Tests: `tests/test_a_proyecto.py`.

## Bloque B - Contrato y modelo (4 puntos)

### B1. `PedidoEntrada` (`src/devoluciones/schemas.py`)

| Campo | Tipo | Regla |
|---|---|---|
| `importe_eur` | decimal | mayor que 0 y como máximo 10000 |
| `num_articulos` | entero | de 1 a 50 |
| `categoria` | texto | `moda`, `electronica` u `hogar`; se aceptan mayúsculas y espacios (`" MODA "` → `"moda"`) |
| `dias_entrega` | entero | de 0 a 30 |
| `descuento_pct` | entero | de 0 a 90 |
| `es_cliente_nuevo` | booleano | |

- No se admiten campos que no estén en la tabla.
- **Regla entre campos:** el importe debe ser **al menos** 1 € por artículo
  (`importe_eur >= num_articulos * MIN_EUR_POR_ARTICULO`). Mensaje:
  `El importe no llega a 1 euro por articulo`.

### B2. `PrediccionSalida`

| Campo | Tipo | Regla |
|---|---|---|
| `probabilidad_devolucion` | decimal | entre 0 y 1 |
| `riesgo` | texto | `bajo`, `medio` o `alto` |
| `version_modelo` | texto | |

`InfoModelo` (respuesta de `GET /modelo`) ya está hecho.

### B3. `cargar_modelo()` (`src/devoluciones/model/cargador.py`)

El modelo se guarda como **un solo `joblib` con un diccionario**:

```python
{"modelo": <Pipeline de sklearn>, "variables": [...], "version": "2.1.0"}
```

- Se carga **una sola vez** y se reutiliza (la misma llamada devuelve el mismo
  objeto).
- Si el fichero no existe: `FileNotFoundError` con un mensaje que diga cómo
  generarlo (`uv run entrenar`).
- `ModeloIncompatible` si:
  - el contenido no es un diccionario con las tres claves;
  - sus `variables` no son exactamente `VARIABLES` (mismo orden);
  - su `version` no es `VERSION_MODELO` (un modelo antiguo no debe servirse
    con el código nuevo).
- Devuelve un `ModeloCargado` (ya definido) con `modelo`, `version` y
  `variables`.

### B4. Inferencia (`src/devoluciones/inference.py`)

- `clasificar_riesgo(p)`: `bajo` si p < 0,30; `medio` si p < 0,60; `alto` en el
  resto. Usa las constantes.
- `predecir(entrada, modelo=None)`: si no recibe `modelo`, usa
  `cargar_modelo()`. La probabilidad de devolución es
  `predict_proba(fila)[0][1]`, redondeada a 4 decimales. La fila se construye
  con `preparar_fila()` (ya hecha).

Tests: `tests/test_b_contrato.py` y `tests/test_b_modelo.py`.

## Bloque C - API e integración (4 puntos)

### C1. `obtener_modelo()` (`app/dependencies.py`)

Si el modelo no se puede cargar (no existe **o** es incompatible), responde
**503** con `{"detail": "Modelo no disponible"}`. Nunca incluyas el texto de
la excepción.

### C2. `verificar_token()` (`app/security.py`)

Esta vez la cabecera se llama **`X-Token`** y debe coincidir con la variable
de entorno `API_KEY` (la lee `app/config.obtener_api_key()`, ya hecha). Si no
hay clave configurada, si falta la cabecera o si no coincide: **401** con
`{"detail": "Token invalido o ausente"}`. Usa una comparación segura. La clave
correcta enviada en otra cabecera (p. ej. `X-API-Key`) **no** vale.

### C3. Rutas protegidas (`app/routers/predict.py`)

- Todas las rutas del router exigen el token; `/health` (ya hecho) sigue siendo
  público.
- `POST /predict`: cuerpo `PedidoEntrada`, respuesta `PrediccionSalida` y
  modelo recibido con `ModeloDep`.
- `GET /modelo`: respuesta `InfoModelo` con la versión y las variables del
  modelo cargado.
- Documenta los códigos 401 y 503 en `responses` de **ambas** rutas.
- Sin un token válido, el modelo **no** debe llegar a cargarse.

### C4. Cliente del frontend (`frontend/cliente_api.py`)

`frontend/app.py` está hecho y **no se toca**: llama a
`cliente_api.consultar(valores)` y espera una `Respuesta`.

- `crear_cliente()`: `httpx.Client` con `base_url=API_URL`, la cabecera
  `X-Token` con `API_KEY` y `timeout=TIMEOUT_SEGUNDOS`.
- `consultar(valores, cliente=None)`: `POST /predict` con los valores en JSON.
  Si no recibe cliente, crea uno y lo cierra al terminar; si lo recibe, **no**
  lo cierra.

| Resultado | `Respuesta` |
|---|---|
| `200` | `ok=True`, `prediccion` validada con `PrediccionSalida` |
| `422` | `traducir_errores(json["detail"])` (ya hecha) |
| `401` | `MENSAJE_NO_AUTORIZADO` |
| `503` | `MENSAJE_MODELO_NO_DISPONIBLE` |
| La API no responde (`httpx.RequestError`) | `MENSAJE_API_NO_DISPONIBLE` |
| Cualquier otra cosa (500, 404, un 200 con JSON inválido o sin JSON...) | `MENSAJE_ERROR_INESPERADO` |

Tests: `tests/test_c_api.py` y `tests/test_c_frontend.py`.

## Comprobación final

```bash
uv run python scripts/nota.py
uv run ruff check .
cp .env.example .env
uv run uvicorn app.main:app --reload       # terminal 1
uv run streamlit run frontend/app.py       # terminal 2
```

Prueba en el navegador un pedido normal, uno de 3 € con 10 artículos y uno con
la API apagada. Prueba también `GET /modelo` desde `/docs` (*Try it out*,
rellenando el campo `x-token`) o con
`curl -H "X-Token: <tu clave>" http://localhost:8000/modelo`.

## Normas

- No modifiques los tests, `frontend/app.py` ni los ficheros marcados como
  **HECHO**.
- La nota de `scripts/nota.py` es **orientativa**: en el examen real también
  se valorará la claridad del código y que la aplicación funcione arrancada.
- Entrega: repositorio con el proyecto, sin `.venv/`, `models/` ni `.env`.

## Orden recomendado

A (15 min) → B1-B2 (25 min) → B3-B4 (25 min) → C1-C3 (30 min) → C4 (20 min) →
comprobación final (5 min).

El bloque A es independiente. El C **usa** lo que hagas en el B (los schemas
y `predecir()`), así que conviene terminar B1, B2 y B4 antes de ponerte con la
API. Si te atascas en B3, puedes seguir: los tests de la API inyectan un
modelo falso.

La solución de referencia está en `../solucion/`: no la abras hasta haberlo
intentado.
