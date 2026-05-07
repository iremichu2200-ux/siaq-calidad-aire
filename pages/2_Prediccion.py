import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Predicción",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0f172a,#1e293b); }

.pred-card {
    border-radius: 16px;
    padding: 28px 32px;
    text-align: center;
    border: 3px solid;
    margin: 16px 0;
}
.pred-buena    { border-color:#10B981; background:#052e1c; color:#6EE7B7; }
.pred-moderada { border-color:#F59E0B; background:#1c1408; color:#FCD34D; }
.pred-mala     { border-color:#F97316; background:#1c0f03; color:#FED7AA; }
.pred-muymala  { border-color:#EF4444; background:#1f0707; color:#FCA5A5; }
.pred-peligrosa{ border-color:#9333EA; background:#1a0533; color:#D8B4FE; }

.pred-titulo   { font-size: 2.2rem; font-weight: 800; margin: 8px 0; }
.pred-conf     { font-size: 1rem; opacity: .8; margin-top: 6px; }

.barra-label   { font-size: 11px; margin-bottom: 3px; color: #94a3b8; }
.cat-row       { margin: 6px 0; }

.recom-box {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 14px 18px;
    margin-top: 12px;
    font-size: 13px;
    color: #94a3b8;
    line-height: 1.7;
}
</style>
""", unsafe_allow_html=True)

# ── Cargar modelo ─────────────────────────────────────────────────────────────
@st.cache_resource
def cargar_modelo():
    pkl  = ROOT / "models" / "modelo_calidad_aire.pkl"
    meta = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    if not pkl.exists():
        return None, None, None
    artefacto = joblib.load(pkl)
    modelo  = artefacto.get("modelo")
    imputer = artefacto.get("imputer")
    info = {}
    if meta.exists():
        with open(meta, encoding="utf-8") as f:
            info = json.load(f)
    return modelo, imputer, info

modelo, imputer, info = cargar_modelo()

# ── Mapas de categoría ────────────────────────────────────────────────────────
CAT_CONFIG = {
    "Buena":     {"clase": "pred-buena",     "ico": "🟢", "emoji": "🌿",
                  "recom": "La calidad del aire es óptima. Condiciones ideales para actividades al aire libre."},
    "Moderada":  {"clase": "pred-moderada",  "ico": "🟡", "emoji": "🌤️",
                  "recom": "Calidad aceptable. Las personas muy sensibles podrían experimentar molestias leves."},
    "Mala":      {"clase": "pred-mala",      "ico": "🟠", "emoji": "⚠️",
                  "recom": "Riesgo para niños, adultos mayores y personas con asma. Reducir actividad al aire libre."},
    "Muy mala":  {"clase": "pred-muymala",   "ico": "🔴", "emoji": "🚨",
                  "recom": "Riesgo para toda la población. Evitar actividades al aire libre. Usar mascarilla N95."},
    "Peligrosa": {"clase": "pred-peligrosa", "ico": "⚫", "emoji": "☠️",
                  "recom": "Emergencia ambiental. Permanecer en interiores con ventanas cerradas."},
}

ORDEN_CATS = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]

COLORES_BARRA = {
    "Buena": "#10B981", "Moderada": "#F59E0B",
    "Mala": "#F97316",  "Muy mala": "#EF4444", "Peligrosa": "#9333EA",
}

FEATURES = [
    "pm10","co","no2","o3","so2",
    "temperatura","humedad","velocidad_viento","precipitacion","radiacion_solar",
    "mes","anio",
]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🔮 Predicción de calidad del aire")
st.caption(
    "Ingresa los valores de contaminantes y variables meteorológicas. "
    "El modelo de Regresión Logística predice la categoría de calidad del aire en tiempo real."
)

if modelo is None:
    st.error(
        "❌ Modelo no encontrado. Ejecuta primero el **Paso 06** en la página Pipeline: "
        "`scripts/05_entrenamiento_modelo.py`"
    )
    st.stop()

# ── Información del modelo ────────────────────────────────────────────────────
with st.expander("ℹ️ Información del modelo cargado", expanded=False):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Modelo",   info.get("mejor_modelo", "Regresión Logística"))
    c2.metric("F1-macro", f"{info.get('f1_macro', 0.7233):.4f}")
    c3.metric("Accuracy", f"{info.get('accuracy', 0.9725):.4f}")
    c4.metric("Versión",  info.get("version_script", "1.0.0"))

st.divider()

# ── Formulario ────────────────────────────────────────────────────────────────
col_form, col_result = st.columns([3, 2], gap="large")

with col_form:
    st.markdown("### 📝 Variables de entrada")

    # ── Contaminantes ──────────────────────────────────────────────────
    st.markdown("#### 🏭 Contaminantes atmosféricos")
    fc1, fc2 = st.columns(2)

    with fc1:
        pm10 = st.slider("PM10 (µg/m³)", 0.0, 300.0, 32.0, 0.5,
                          help="Material particulado grueso. PM2.5 se calcula desde PM10.")
        co   = st.slider("CO · Monóxido de carbono (ppm)", 0.0, 10.0, 0.8, 0.1)
        no2  = st.slider("NO₂ · Dióxido de nitrógeno (µg/m³)", 0.0, 200.0, 25.0, 1.0)

    with fc2:
        o3   = st.slider("O₃ · Ozono (µg/m³)", 0.0, 200.0, 40.0, 1.0)
        so2  = st.slider("SO₂ · Dióxido de azufre (µg/m³)", 0.0, 100.0, 4.0, 0.5)

    st.markdown("#### 🌤️ Variables meteorológicas")
    fm1, fm2 = st.columns(2)

    with fm1:
        temperatura    = st.slider("Temperatura (°C)", -5.0, 35.0, 17.0, 0.5)
        humedad        = st.slider("Humedad relativa (%)", 10.0, 100.0, 72.0, 1.0)
        velocidad_viento = st.slider("Velocidad del viento (m/s)", 0.0, 20.0, 3.5, 0.1)

    with fm2:
        precipitacion    = st.slider("Precipitación (mm)", 0.0, 50.0, 0.0, 0.5)
        radiacion_solar  = st.slider("Radiación solar (W/m²)", 0.0, 500.0, 220.0, 5.0)

    st.markdown("#### 📅 Fecha")
    fd1, fd2 = st.columns(2)
    with fd1:
        mes  = st.selectbox("Mes", list(range(1, 13)),
                             format_func=lambda m: ["Ene","Feb","Mar","Abr","May","Jun",
                                                    "Jul","Ago","Sep","Oct","Nov","Dic"][m-1],
                             index=4)
    with fd2:
        anio = st.selectbox("Año", [2021, 2022, 2023, 2024, 2025, 2026], index=2)

    st.markdown("")
    predecir = st.button("🔮 Predecir calidad del aire", use_container_width=True, type="primary")

# ── Resultado ─────────────────────────────────────────────────────────────────
with col_result:
    st.markdown("### 🎯 Resultado")

    if predecir or "ultima_pred" in st.session_state:

        # Construir vector de features
        X_input = np.array([[
            pm10, co, no2, o3, so2,
            temperatura, humedad, velocidad_viento, precipitacion, radiacion_solar,
            mes, anio,
        ]])

        # Imputar (aunque no haya nulos, mantener consistencia)
        if imputer is not None:
            X_imp = imputer.transform(X_input)
        else:
            X_imp = X_input

        # Predecir
        cat_pred  = modelo.predict(X_imp)[0]
        probas    = modelo.predict_proba(X_imp)[0]
        clases    = list(modelo.classes_) if hasattr(modelo, "classes_") else ORDEN_CATS
        confianza = float(probas.max())

        # Guardar en session_state para persistir al re-render
        if predecir:
            st.session_state.ultima_pred = {
                "cat": cat_pred, "probas": probas,
                "clases": clases, "confianza": confianza,
            }

        up = st.session_state.ultima_pred
        cat  = up["cat"]
        conf = up["confianza"]
        cfg  = CAT_CONFIG.get(cat, CAT_CONFIG["Moderada"])

        # Tarjeta de resultado
        st.markdown(f"""
<div class="pred-card {cfg['clase']}">
  <div style="font-size:3rem">{cfg['emoji']}</div>
  <div class="pred-titulo">{cfg['ico']} {cat.upper()}</div>
  <div class="pred-conf">Confianza del modelo: <strong>{conf:.1%}</strong></div>
</div>""", unsafe_allow_html=True)

        # Barras de probabilidad por categoría
        st.markdown("**Probabilidad por categoría:**")
        proba_dict = dict(zip(up["clases"], up["probas"]))

        for cat_name in ORDEN_CATS:
            prob = proba_dict.get(cat_name, 0.0)
            color = COLORES_BARRA.get(cat_name, "#6B7280")
            ancho = int(prob * 100)
            mark  = " ◀ predicha" if cat_name == cat else ""
            st.markdown(
                f'<div class="cat-row">'
                f'<div class="barra-label">{CAT_CONFIG[cat_name]["ico"]} {cat_name}{mark} · {prob:.1%}</div>'
                f'<div style="background:#1e293b;border-radius:6px;height:10px;overflow:hidden;">'
                f'  <div style="background:{color};width:{ancho}%;height:10px;'
                f'border-radius:6px;transition:width .5s;"></div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        # Recomendación
        st.markdown(
            f'<div class="recom-box">💡 <strong>Recomendación:</strong><br>{cfg["recom"]}</div>',
            unsafe_allow_html=True,
        )

        # Umbral EPA de referencia
        st.markdown("")
        st.markdown("**Referencia EPA para PM2.5:**")
        epa = pd.DataFrame({
            "Categoría": ["🟢 Buena","🟡 Moderada","🟠 Mala","🔴 Muy mala","⚫ Peligrosa"],
            "PM2.5 (µg/m³)": ["≤ 12","12–35.4","35.4–55.4","55.4–150.4","> 150.4"],
        })
        st.dataframe(epa, hide_index=True, use_container_width=True)

    else:
        st.markdown("""
<div style="background:#1e293b;border:1px dashed #334155;border-radius:12px;
padding:40px 24px;text-align:center;color:#475569;">
  <div style="font-size:3rem">🔮</div>
  <div style="margin-top:12px;font-size:14px;">
    Ajusta los valores en el formulario<br>y pulsa <strong>Predecir</strong>
  </div>
</div>""", unsafe_allow_html=True)

# ── Historial de predicciones de sesión ──────────────────────────────────────
if "historial" not in st.session_state:
    st.session_state.historial = []

if predecir and "ultima_pred" in st.session_state:
    up = st.session_state.ultima_pred
    st.session_state.historial.append({
        "Mes/Año": f"{mes:02d}/{anio}",
        "PM10": pm10, "CO": co, "Temp.": temperatura,
        "Humedad": humedad, "Viento": velocidad_viento,
        "Predicción": up["cat"],
        "Confianza": f"{up['confianza']:.1%}",
    })

if st.session_state.historial:
    st.divider()
    st.markdown("### 📜 Historial de la sesión")
    df_hist = pd.DataFrame(st.session_state.historial)
    st.dataframe(df_hist, hide_index=True, use_container_width=True)
    if st.button("🗑️ Limpiar historial"):
        st.session_state.historial = []
        if "ultima_pred" in st.session_state:
            del st.session_state.ultima_pred
        st.rerun()
