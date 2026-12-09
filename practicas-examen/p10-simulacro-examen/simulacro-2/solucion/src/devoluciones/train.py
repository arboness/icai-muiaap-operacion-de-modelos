"""Entrenamiento del modelo con datos SINTETICOS (HECHO). Uso: uv run entrenar

Guarda en RUTA_MODELO un unico joblib con un diccionario (payload):
    {"modelo": Pipeline, "variables": [...], "version": "2.1.0"}
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from devoluciones.config import RUTA_MODELO, SEMILLA, VERSION_MODELO
from devoluciones.data.features import CATEGORICAS, NUMERICAS, VARIABLES


def generar_datos(n: int = 4000, semilla: int = SEMILLA) -> tuple[pd.DataFrame, np.ndarray]:
    """Pedidos inventados: la relacion con la devolucion es ficticia."""
    rng = np.random.default_rng(semilla)
    articulos = rng.integers(1, 51, n)
    importe = np.minimum(articulos * rng.uniform(1, 120, n), 10000)
    dias = rng.integers(0, 31, n)
    descuento = rng.integers(0, 91, n)
    nuevo = rng.random(n) < 0.35
    categoria = rng.choice(["moda", "electronica", "hogar"], n, p=[0.5, 0.3, 0.2])
    efecto = np.select([categoria == "moda", categoria == "hogar"], [1.0, -0.7], 0.0)
    z = (
        -2.0
        + 0.0004 * importe
        + 0.03 * articulos
        + 0.07 * dias
        + 0.02 * descuento
        + 0.6 * nuevo
        + efecto
    )
    devuelto = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    datos = pd.DataFrame(
        {
            "importe_eur": importe.round(2),
            "num_articulos": articulos,
            "dias_entrega": dias,
            "descuento_pct": descuento,
            "es_cliente_nuevo": nuevo,
            "categoria": categoria,
        }
    )
    return datos[VARIABLES], devuelto


def entrenar():
    X, y = generar_datos()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEMILLA, stratify=y
    )
    modelo = Pipeline(
        [
            (
                "preprocesado",
                ColumnTransformer(
                    [
                        ("num", "passthrough", NUMERICAS),
                        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
                    ]
                ),
            ),
            (
                "clasificador",
                RandomForestClassifier(
                    n_estimators=150, max_depth=6, random_state=SEMILLA, n_jobs=1
                ),
            ),
        ]
    )
    modelo.fit(X_train, y_train)
    auc = roc_auc_score(y_test, modelo.predict_proba(X_test)[:, 1])
    return modelo, {"roc_auc": round(float(auc), 4)}


def guardar(modelo, ruta=RUTA_MODELO) -> Path:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"modelo": modelo, "variables": VARIABLES, "version": VERSION_MODELO}, ruta)
    return ruta


def main():
    modelo, metricas = entrenar()
    print("Metricas:", metricas)
    print("Modelo guardado en", guardar(modelo))


if __name__ == "__main__":
    main()
