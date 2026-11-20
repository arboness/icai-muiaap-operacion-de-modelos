# S10.7 — Informe de carga

## Cómo se ha medido

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi run --port 8000` (1 proceso, sin `--reload`) |
| Comando de Locust | `LOCUST_API_KEY=<clave-front> uvx --python 3.13 --from locust==2.46.7 locust -f locustfile.py --headless -u 20 -r 5 -t 1m --host http://127.0.0.1:8000 --csv reports/s10` |
| Cliente usado | `front` (scope `predict`) |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | Intel Core i7-11370H @ 3.30 GHz, Windows 11 Education |
| Fecha | 2026-11-20, 11:13–11:14 UTC |

Nota: Locust se lanzó con `uvx` (misma versión 2.46.7 del `uv.lock`) en lugar de
`uv run --group load` porque, en esta ruta del repositorio, Windows no puede
cargar la DLL de gevent desde el `.venv` del proyecto (ruta demasiado larga,
`ImportError: DLL load failed ... demasiado largo`).

Archivos generados por Locust y versionados junto a este informe:
`s10_stats.csv`, `s10_failures.csv`, `s10_stats_history.csv` y
`s10_exceptions.csv` (vacío).

## Resultados

Valores de `s10_stats.csv` y `s10_failures.csv`:

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 674 | 12.31 | 9 | 24 | 573 | 85.0 % |
| `/v1/predictions [422]` | 90 | 1.64 | 9 | 27 | 72 (todos 429) | — |
| `GET /health` | 93 | 1.70 | 6 | 14 | 0 | — |
| Aggregated | 857 | 15.65 | 9 | 24 | 645 | — |

`% 429` = 573 fallos `429` / 674 peticiones de `POST /v1/predictions` × 100 =
85.0 %. Todos los fallos registrados son `429`: no hubo 401, 5xx ni errores de
conexión.

## Análisis

- **Cuota frente a demanda.** Con 20 usuarios y `wait_time` de 0,5–2 s, Locust
  pidió unas 764 llamadas a `/v1/predictions` en un minuto (~13,9/s), y el
  límite deja pasar 60 por minuto. Pasaron 101 válidas + 18 inválidas = 119:
  dos ventanas fijas (59 + 60), porque una petición de comprobación hecha con
  `curl` justo antes abrió la primera ventana y la segunda se abrió durante la
  prueba. 645/764 ≈ 84 % de rechazo, que cuadra con el 85 % medido.
- **Las inválidas también gastan cuota.** La tarea `[422]` recibe `429` en el
  80 % de los casos: las dependencias del router (scope y límite) se resuelven
  antes de que FastAPI rechace el cuerpo, así que un cliente que envía basura
  también consume su cuota. Es lo deseable frente a abuso.
- **Latencia.** `GET /health` (sin autenticación ni rate limit): p50 6 ms,
  p95 14 ms. `POST /v1/predictions`: p50 9 ms, p95 24 ms. La diferencia de
  ~3 ms en mediana incluye validación del cuerpo, `compare_digest`, el
  contador con lock y el predictor; responder un 429 es tan barato como
  responder un 200 con este modelo determinista.
- **Dos workers.** Con `fastapi run --workers 2` y el contador en memoria, cada
  proceso tendría su propia ventana: el cliente obtendría hasta 2 × 60 por
  minuto según cómo reparta el sistema operativo las conexiones, y
  `/v1/admin/usage` mostraría solo el contador del proceso que responde. Para
  un límite global habría que llevar el estado a Redis o aplicar la cuota en
  el API gateway.
- **Medir capacidad y no la política.** Usaría un cliente dedicado de carga
  (p. ej. `loadtest`, scope `predict`) con un `rate_limit_per_minute` muy
  superior a la demanda (p. ej. 1 000 000) y un `.env` propio del entorno de
  pruebas, subiendo usuarios hasta que crezcan p95 o los errores 5xx.
