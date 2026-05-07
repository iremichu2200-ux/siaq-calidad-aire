import streamlit as st
import pandas as pd
from pathlib import Path
import json

# ── Configuración global ──────────────────────────────────────────────────────
ROOT = Path(__file__).parent

st.set_page_config(
    page_title="SIAQ · Dashboard",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS global ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label { color: #94a3b8; }

/* Metric cards */
[data-testid="stMetric"] {
    background: #1e293b;
    border-radius: 10px;
    padding: 16px;
    border: 1px solid #334155;
}
[data-testid="stMetricValue"] { color: #10B981 !important; font-size: 2rem !important; }
[data-testid="stMetricLabel"] { color: #94a3b8 !important; }
[data-testid="stMetricDelta"] { color: #6EE7B7 !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #059669, #10B981);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #047857, #059669);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(16,185,129,0.3);
}

/* Dividers */
hr { border-color: #334155; margin: 1.5rem 0; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown("## 🌿")
with col_title:
    st.markdown("# SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire")
    st.markdown("**Universidad Internacional del Ecuador · UIDE** &nbsp;|&nbsp; "
                "Maestría en Ciencia de Datos · IA &nbsp;|&nbsp; Mayo 2026")

st.divider()

# ── Métricas clave ─────────────────────────────────────────────────────────────
def cargar_metricas():
    metricas = {
        "registros": 910,
        "estaciones": 7,
        "f1_score": 0.7233,
        "predicciones": 910,
        "modelo": "Regresión Logística",
        "accuracy": 0.9725,
        "confianza": 0.9365,
    }
    # Intentar leer desde el CSV real
    dataset_path = ROOT / "data" / "processed" / "dataset_modelo.csv"
    if dataset_path.exists():
        try:
            df = pd.read_csv(dataset_path)
            metricas["registros"] = len(df)
            metricas["estaciones"] = df["estacion"].nunique() if "estacion" in df.columns else 7
        except Exception:
            pass
    # Intentar leer metadata del modelo
    meta_path = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    if meta_path.exists():
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            metricas["f1_score"]   = meta.get("f1_macro", 0.7233)
            metricas["accuracy"]   = meta.get("accuracy", 0.9725)
            metricas["modelo"]     = meta.get("mejor_modelo", "Regresión Logística")
        except Exception:
            pass
    # Intentar leer predicciones
    pred_path = ROOT / "data" / "processed" / "predicciones_generadas.csv"
    if pred_path.exists():
        try:
            df_pred = pd.read_csv(pred_path)
            metricas["predicciones"] = len(df_pred)
            if "confianza_prediccion" in df_pred.columns:
                metricas["confianza"] = round(df_pred["confianza_prediccion"].mean(), 4)
        except Exception:
            pass
    return metricas

m = cargar_metricas()

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Registros en BD", f"{m['registros']:,}", "Mediciones procesadas")
with c2:
    st.metric("F1-Score Macro", f"{m['f1_score']:.4f}", f"Modelo: {m['modelo'][:12]}")
with c3:
    st.metric("Predicciones", f"{m['predicciones']:,}", f"Confianza: {m['confianza']:.2%}")
with c4:
    st.metric("Estaciones REMMAQ", m["estaciones"], "Quito, Ecuador")

st.divider()

# ── Descripción del sistema ────────────────────────────────────────────────────
col_desc, col_nav = st.columns([3, 2])

with col_desc:
    st.markdown("### ¿Qué es SIAQ?")
    st.markdown("""
    **SIAQ** es un prototipo funcional académico que integra **Python**, **SQL Server** y
    técnicas de **aprendizaje automático** para predecir la categoría de calidad del aire
    en Quito a partir de datos históricos de contaminantes y variables meteorológicas.

    El sistema clasifica cada medición en 5 categorías según los umbrales **EPA PM2.5**:
    """)

    cat_data = {
        "Categoría": ["🟢 Buena", "🟡 Moderada", "🟠 Mala", "🔴 Muy mala", "⚫ Peligrosa"],
        "PM2.5 (µg/m³)": ["≤ 12.0", "12.01 – 35.4", "35.41 – 55.4", "55.41 – 150.4", "> 150.4"],
        "En dataset": ["18.0 %", "73.6 %", "8.4 %", "< 0.1 %", "0 %"],
    }
    st.dataframe(pd.DataFrame(cat_data), hide_index=True, use_container_width=True)

with col_nav:
    st.markdown("### Explorar el sistema")
    st.markdown("Navega por las secciones usando el **menú lateral** o los accesos rápidos:")
    st.page_link("pages/1_Pipeline.py",   label="⚙️  Ver pipeline de datos",         icon="⚙️")
    st.page_link("pages/2_Prediccion.py", label="🔮  Hacer una predicción",           icon="🔮")
    st.page_link("pages/3_Resultados.py", label="📊  Ver resultados del modelo",      icon="📊")
    st.page_link("pages/4_Explorador.py", label="🗺️  Explorar el dataset",            icon="🗺️")

    st.divider()
    st.markdown("### Estado del proyecto")
    fases = [
        ("Fases 0–8", "Pipeline completo", "✅"),
        ("Fase 9",    "QA y cierre",        "✅"),
        ("Dashboard", "Interfaz visual",    "🔄"),
    ]
    for fase, nombre, estado in fases:
        col_f, col_n, col_e = st.columns([2, 4, 1])
        col_f.caption(fase)
        col_n.caption(nombre)
        col_e.caption(estado)

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "SIAQ · Irene Michelle Lozano Bayas · UIDE 2026 · "
    "Python + SQL Server + Scikit-learn + Streamlit"
)
