"""Bloque A - Proyecto y entorno (NO MODIFICAR)."""
import tomllib

from conftest import CLAVE_TEST

from devoluciones.config import RAIZ


def pyproject():
    with open(RAIZ / "pyproject.toml", "rb") as fichero:
        return tomllib.load(fichero)


def nombres(lista):
    return " ".join(lista)


# --- A1: pyproject.toml ---------------------------------------------------------------


def test_a1_dependencias_para_servir_la_api():
    dependencias = nombres(pyproject()["project"]["dependencies"])
    assert "fastapi" in dependencias
    assert "uvicorn" in dependencias


def test_a1_herramientas_de_desarrollo():
    datos = pyproject()
    produccion = nombres(datos["project"]["dependencies"])
    desarrollo = nombres(datos["dependency-groups"]["dev"])
    for herramienta in ["pytest", "ruff"]:
        assert herramienta not in produccion, f"{herramienta} no debe ir en dependencies"
        assert herramienta in desarrollo, f"{herramienta} debe ir en el grupo dev"


def test_a1_comando_entrenar():
    assert pyproject()["project"]["scripts"].get("entrenar") == "devoluciones.train:main"


def test_a1_python_minimo():
    assert pyproject()["project"]["requires-python"] == ">=3.12"


# --- A2: que se versiona y que no ------------------------------------------------------


def test_a2_gitignore():
    lineas = [linea.strip() for linea in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()]
    for patron in [".venv", "models/", ".env"]:
        assert patron in lineas, f"Falta {patron} en .gitignore"


def test_a2_env_example():
    contenido = (RAIZ / ".env.example").read_text(encoding="utf-8")
    for variable in ["API_KEY=", "API_URL=", "MODEL_PATH="]:
        assert variable in contenido, f"Falta {variable} en .env.example"
    assert CLAVE_TEST not in contenido
