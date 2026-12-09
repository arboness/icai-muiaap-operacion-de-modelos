"""Frontend Streamlit (HECHO, no tocar).

Arranque, desde la raiz del proyecto:  uv run streamlit run frontend/app.py
Necesita la API en marcha (uv run uvicorn app.main:app).
"""
import cliente_api
import streamlit as st

COLORES = {"bajo": "green", "medio": "orange", "alto": "red"}
TEXTOS = {"bajo": "RIESGO BAJO", "medio": "RIESGO MEDIO", "alto": "RIESGO ALTO"}

st.set_page_config(page_title="Riesgo de devolución", page_icon="🛒")
st.title("🛒 ¿Se devolverá este pedido?")
st.caption("Datos sintéticos · Simulacro de examen 2 · Operación de Modelos (MUIAAp)")

with st.form("pedido"):
    col1, col2 = st.columns(2)
    importe = col1.number_input("Importe (€)", min_value=0.0, max_value=50000.0, value=60.0)
    articulos = col2.number_input("Número de artículos", min_value=0, max_value=200, value=2)
    dias = col1.number_input("Días de entrega", min_value=0, max_value=100, value=2)
    descuento = col2.number_input("Descuento (%)", min_value=0, max_value=100, value=0)
    categoria = col1.selectbox("Categoría", ["moda", "electronica", "hogar"], index=2)
    nuevo = col2.checkbox("Cliente nuevo")
    enviado = st.form_submit_button("Calcular riesgo", type="primary")

if enviado:
    valores = {
        "importe_eur": importe,
        "num_articulos": articulos,
        "categoria": categoria,
        "dias_entrega": dias,
        "descuento_pct": descuento,
        "es_cliente_nuevo": nuevo,
    }
    with st.spinner("Consultando la API..."):
        respuesta = cliente_api.consultar(valores)

    if respuesta.ok:
        prediccion = respuesta.prediccion
        st.metric("Probabilidad de devolución", f"{prediccion.probabilidad_devolucion:.0%}")
        st.markdown(f"Estado: :{COLORES[prediccion.riesgo]}[**{TEXTOS[prediccion.riesgo]}**]")
        st.caption(f"Modelo {prediccion.version_modelo}")
    else:
        st.error("No se ha podido calcular el riesgo:")
        for mensaje in respuesta.errores:
            st.markdown(f"- {mensaje}")
