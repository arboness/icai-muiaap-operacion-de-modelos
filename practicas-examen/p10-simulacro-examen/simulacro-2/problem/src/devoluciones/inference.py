"""Inferencia: de un PedidoEntrada validado a un PrediccionSalida validado (B4)."""
from devoluciones.data.features import preparar_fila
from devoluciones.model.cargador import ModeloCargado, cargar_modelo
from devoluciones.schemas import PedidoEntrada, PrediccionSalida

UMBRAL_MEDIO = 0.30
UMBRAL_ALTO = 0.60


def clasificar_riesgo(probabilidad: float) -> str:
    """Devuelve "bajo" si p < 0.30, "medio" si p < 0.60 y "alto" en el resto."""
    # TODO B4a
    if probabilidad < UMBRAL_MEDIO:
        return "bajo"
    if probabilidad < UMBRAL_ALTO:
        return "medio"
    
    return "alto"


def predecir(entrada: PedidoEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de devolucion y riesgo. Si no se pasa `modelo`, se carga el de disco."""
    # TODO B4b: usa preparar_fila(...) con los datos de la entrada y la
    #   probabilidad de la clase 1 (devuelto). Redondea a 4 decimales.
    
    if modelo is None:
        modelo = cargar_modelo()
    
    fila_preparada = preparar_fila(entrada.model_dump())
    probabilidad = round(modelo.modelo.predict_proba(fila_preparada)[0][1], 4)
    return PrediccionSalida(probabilidad_devolucion=probabilidad, riesgo=clasificar_riesgo(probabilidad), version_modelo=modelo.version)
