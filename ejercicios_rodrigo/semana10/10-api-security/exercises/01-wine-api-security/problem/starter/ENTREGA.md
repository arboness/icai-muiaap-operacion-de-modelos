# Entrega — Práctica S10 · Wine Quality API protegida (2.0.0)

## Evidencias

| Evidencia | Dónde |
| --- | --- |
| API 2.0.0, TODO resueltos | `src/wine_api/` (`grep -rn "TODO S10" src .env.example locustfile.py reports` no devuelve nada) |
| Suite completa | `uv run pytest -q` → **78 passed** (34 de regresión S9 + 44 de S10) |
| Contrato versionado | [`contracts/openapi.json`](contracts/openapi.json) regenerado con `uv run python -m wine_api.export_openapi` (versión `2.0.0`) |
| Calidad | `uv run ruff check .` y `uv run ruff format --check .` en verde |
| Secretos | [`.env.example`](.env.example) solo con valores `cambia-...`; `git check-ignore -v .env` → `.gitignore:9:.env` |
| Prueba de carga | [`reports/README.md`](reports/README.md) y `reports/s10_*.csv` |
| Captura de `/docs` | [`evidence/docs_s10.png`](evidence/docs_s10.png): botón **Authorize**, `POST /v1/predictions` desplegado con 401, 403 y 429 (y cabecera `Retry-After`) |

No se han modificado `predictor.py`, `request_id.py`, `export_openapi.py`,
`dependencies.py` ni ningún test respecto al starter.

## Decisiones

- **S10.1** — `ClientConfig` con `key: SecretStr`, `scopes: list[Scope]` y
  `rate_limit_per_minute > 0` (60 por defecto). `Settings` con prefijo
  `WINE_API_`, `clients` vacío por defecto (*fail closed*), CORS solo
  `http://localhost:8501` y un validador que rechaza `"*"` al arrancar.
- **S10.2** — `APIKeyHeader(auto_error=False)` para que el 401 use el sobre
  común; `compare_digest` sobre bytes recorriendo todos los clientes; mismo
  mensaje para clave ausente o incorrecta; `WWW-Authenticate: ApiKey`; el log
  registra `request_id` y si había clave, nunca su valor.
- **S10.3** — `require_scope()` es una factoría de dependencias; cada router
  declara su scope en `dependencies=[...]` del `APIRouter`. `GET
  /v1/admin/usage` devuelve nombre, uso y límite por cliente, ordenados, sin
  claves.
- **S10.4** — Ventana fija con lock y reloj inyectable; `Retry-After` redondeado
  hacia arriba (mínimo 1). `enforce_rate_limit` va después del scope: solo
  cuenta peticiones de clientes autenticados y autorizados, y añade
  `X-RateLimit-Limit` / `X-RateLimit-Remaining`.
- **S10.5** — `CORSMiddleware` como middleware más externo (el preflight no
  pasa por autenticación), orígenes de la configuración, solo `GET`/`POST`,
  cabeceras `Content-Type` y `X-API-Key`, sin credenciales, y expone
  `X-Request-Id`, `Retry-After` y `X-RateLimit-*`. `docs_enabled=False` pone
  `docs_url`, `redoc_url` y `openapi_url` a `None` (404).
- **S10.6** — Versión `2.0.0`, descripción de autenticación, scopes y cuota,
  tag `admin`, y 401/403 (y 429 con cabeceras) documentados con
  `ErrorResponse`.
- **S10.7** — `on_start` lee `LOCUST_API_KEY` del entorno; tarea `[422]` con
  `catch_response` que trata el 422 como éxito.

## Nota de versionado

La API pasa de `1.1.0` a **`2.0.0`** porque, aunque los payloads, el sobre de
error y `request_id` no cambian, exigir `X-API-Key` en `POST /v1/predictions`
es un cambio incompatible: cualquier cliente de 1.x que llamaba sin clave
ahora recibe `401`. Para seguir funcionando, el front de S7 tiene que enviar
la cabecera `X-API-Key` con la clave del cliente `front` en cada predicción,
tratar los nuevos códigos (`unauthorized`: revisar configuración;
`rate_limited`: esperar `Retry-After` y avisar al usuario) y su origen debe
estar en `WINE_API_CORS_ORIGINS` si llama desde el navegador. La clave nunca
iría en el código ni en el repositorio: el front la leería de una variable de
entorno o de `st.secrets` (`.streamlit/secrets.toml`, ignorado por Git) en
local, y de un gestor de secretos (secret de Docker/Compose, del CI o del
proveedor cloud) al desplegar. Como Streamlit llama a la API desde el
servidor de Python, la clave no llega al navegador del usuario.
