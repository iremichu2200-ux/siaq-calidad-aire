import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from utils.styles import (
    CATEGORY_COLORS,
    apply_theme,
    box,
    hero,
    probability_bar,
    section,
    sidebar_brand,
)


ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Predicción",
    page_icon="⌁",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
sidebar_brand("Predicción de calidad del aire")

FEATURES = [
    "pm10",
    "co",
    "no2",
    "o3",
    "so2",
    "temperatura",
    "humedad",
    "velocidad_viento",
    "precipitacion",
    "radiacion_solar",
    "mes",
    "anio",
]

ORDEN = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]
RECOMENDACIONES = {
    "Buena": "Condiciones favorables. Puedes realizar actividades al aire libre con normalidad.",
    "Moderada": "Calidad aceptable. Personas sensibles deberían moderar ejercicio intenso al aire libre.",
    "Mala": "Riesgo para grupos sensibles. Reduce exposición exterior prolongada.",
    "Muy mala": "Riesgo alto para la población. Evita actividades al aire libre y mantén espacios ventilados con cuidado.",
    "Peligrosa": "Emergencia ambiental. Permanece en interiores y busca atención médica si hay síntomas.",
}


@st.cache_resource
def cargar_modelo():
    """Carga el artefacto entrenado y su metadata sin recalcular el modelo."""
    modelo_path = ROOT / "models" / "modelo_calidad_aire.pkl"
    meta_path = ROOT / "models" / "metadata_modelo_calidad_aire.json"

    if not modelo_path.exists():
        return None, None, {}

    artefacto = joblib.load(modelo_path)
    modelo = artefacto.get("modelo")
    imputer = artefacto.get("imputer")

    metadata = {}
    if meta_path.exists():
        with open(meta_path, encoding="utf-8") as file:
            metadata = json.load(file)

    return modelo, imputer, metadata


def predecir_calidad(modelo, imputer, valores: list[float]) -> dict:
    """Ejecuta la predicción usando el mismo orden de variables del entrenamiento."""
    entrada = np.array([valores], dtype=float)
    entrada_transformada = imputer.transform(entrada) if imputer else entrada
    categoria = modelo.predict(entrada_transformada)[0]
    probabilidades = modelo.predict_proba(entrada_transformada)[0]
    clases = list(modelo.classes_) if hasattr(modelo, "classes_") else ORDEN
    confianza = float(probabilidades.max())
    return {
        "categoria": categoria,
        "probabilidades": dict(zip(clases, probabilidades)),
        "confianza": confianza,
    }


modelo, imputer, metadata = cargar_modelo()

hero(
    "Predicción de calidad del aire",
    """
    Ingresa valores de contaminantes y condiciones meteorológicas para obtener una
    estimación inmediata de la categoría de calidad del aire. La predicción usa el
    modelo entrenado y los mismos campos definidos en el pipeline.
    """,
    "Modelo interactivo",
)

if modelo is None:
    st.error("Modelo no encontrado. Ejecuta primero el paso de entrenamiento en Pipeline.")
    st.stop()

metric_cols = st.columns(4)
metric_cols[0].metric("Modelo", metadata.get("nombre_modelo", "Modelo SIAQ"))
metric_cols[1].metric("Accuracy", f"{metadata.get('accuracy', 0):.2%}")
metric_cols[2].metric("F1-score macro", f"{metadata.get('f1_macro', 0):.4f}")
metric_cols[3].metric("Registros train", f"{metadata.get('total_registros_train', 0):,}")

box(
    "info",
    """
    <strong>Lectura responsable:</strong> este prototipo tiene fines académicos.
    Sus resultados no reemplazan mediciones oficiales ni alertas emitidas por autoridades ambientales.
    """,
)

section("Valores de entrada", "1")
col_form, col_result = st.columns([1.25, 1], gap="large")

with col_form:
    with st.form("prediction_form"):
        st.markdown("#### Contaminantes atmosféricos")
        c1, c2 = st.columns(2)
        with c1:
            pm10 = st.slider("PM10 (µg/m³)", 0.0, 300.0, 32.0, 0.5)
            co = st.slider("CO (ppm)", 0.0, 10.0, 0.8, 0.1)
            no2 = st.slider("NO₂ (µg/m³)", 0.0, 200.0, 25.0, 1.0)
        with c2:
            o3 = st.slider("O₃ (µg/m³)", 0.0, 200.0, 40.0, 1.0)
            so2 = st.slider("SO₂ (µg/m³)", 0.0, 100.0, 4.0, 0.5)

        st.markdown("#### Condiciones meteorológicas")
        m1, m2 = st.columns(2)
        with m1:
            temperatura = st.slider("Temperatura (°C)", -5.0, 35.0, 17.0, 0.5)
            humedad = st.slider("Humedad relativa (%)", 10.0, 100.0, 72.0, 1.0)
            velocidad_viento = st.slider("Velocidad del viento (m/s)", 0.0, 20.0, 3.5, 0.1)
        with m2:
            precipitacion = st.slider("Precipitación (mm)", 0.0, 50.0, 0.0, 0.5)
            radiacion_solar = st.slider("Radiación solar (W/m²)", 0.0, 500.0, 220.0, 5.0)

        st.markdown("#### Fecha de referencia")
        f1, f2 = st.columns(2)
        with f1:
            mes = st.selectbox(
                "Mes",
                list(range(1, 13)),
                format_func=lambda valor: [
                    "Enero",
                    "Febrero",
                    "Marzo",
                    "Abril",
                    "Mayo",
                    "Junio",
                    "Julio",
                    "Agosto",
                    "Septiembre",
                    "Octubre",
                    "Noviembre",
                    "Diciembre",
                ][valor - 1],
                index=4,
            )
        with f2:
            anio = st.selectbox("Año", [2021, 2022, 2023, 2024, 2025, 2026], index=2)

        enviado = st.form_submit_button("Predecir calidad del aire", width='stretch')

valores = [
    pm10,
    co,
    no2,
    o3,
    so2,
    temperatura,
    humedad,
    velocidad_viento,
    precipitacion,
    radiacion_solar,
    mes,
    anio,
]

if enviado:
    st.session_state.ultima_pred = predecir_calidad(modelo, imputer, valores)
    historial = st.session_state.setdefault("historial_predicciones", [])
    historial.append(
        {
            "Mes/Año": f"{mes:02d}/{anio}",
            "PM10": f"{pm10:.1f}",
            "CO": f"{co:.1f}",
            "Temperatura": f"{temperatura:.1f} °C",
            "Humedad": f"{humedad:.0f}%",
            "Predicción": st.session_state.ultima_pred["categoria"],
            "Confianza": f"{st.session_state.ultima_pred['confianza']:.1%}",
        }
    )

with col_result:
    section("Resultado", "2")
    pred = st.session_state.get("ultima_pred")
    if not pred:
        box(
            "tip",
            """
            Ajusta los controles del formulario y presiona <strong>Predecir calidad del aire</strong>.
            El resultado aparecerá aquí con probabilidad por categoría.
            """,
        )
    else:
        categoria = pred["categoria"]
        color = CATEGORY_COLORS.get(categoria, "#64748b")
        recomendacion = RECOMENDACIONES.get(categoria, "Revisa las condiciones antes de exponerte al aire libre.")
        st.markdown(
            f"""
            <div class="result-card" style="border-color:{color};">
                <div style="color:{color};font-size:.82rem;font-weight:800;letter-spacing:.08em;">CATEGORÍA ESTIMADA</div>
                <div class="result-title" style="color:{color};">{categoria.upper()}</div>
                <div style="color:#667085;font-weight:700;">Confianza: {pred["confianza"]:.1%}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        barras = []
        for cat in ORDEN:
            valor = pred["probabilidades"].get(cat, 0.0)
            marca = "predicha" if cat == categoria else ""
            barras.append(probability_bar(cat, valor, CATEGORY_COLORS.get(cat, "#64748b"), marca))
        st.markdown("".join(barras), unsafe_allow_html=True)
        box("success", f"<strong>Recomendación:</strong> {recomendacion}")

section("Historial de esta sesión", "3")
historial = st.session_state.get("historial_predicciones", [])
if historial:
    st.dataframe(pd.DataFrame(historial), hide_index=True, width='stretch')
    if st.button("Limpiar historial"):
        st.session_state.historial_predicciones = []
        st.session_state.pop("ultima_pred", None)
        st.rerun()
else:
    st.caption("Aún no hay predicciones registradas en esta sesión.")
