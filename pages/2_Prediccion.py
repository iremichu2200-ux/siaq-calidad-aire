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

CSS = """
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
html, body, [class*="css"] { font-family: 'Poppins', sans-serif !important; }
.stApp { background: #f4f6f9; }
[data-testid="stSidebar"] { background: linear-gradient(160deg, #002d72 0%, #001a44 100%) !important; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span { color: #cbd5e0 !important; }
[data-testid="stSidebarNav"] a { color: white !important; }
.stButton > button {
    background: #910048 !important; color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    font-family: 'Poppins', sans-serif !important; transition: all 0.2s !important;
}
.stButton > button:hover { background: #7a003c !important; transform: translateY(-1px) !important; }

/* Slider override */
.stSlider [data-baseweb="slider"] div[role="slider"] { background: #910048 !important; }

/* Info boxes */
.info-box {
    background: #ebf4ff; border-left: 4px solid #002d72;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 12px 0;
    font-size: 0.87rem; color: #2a4365; line-height: 1.65;
}
.tip-box {
    background: #fffbeb; border-left: 4px solid #d69e2e;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 12px 0;
    font-size: 0.87rem; color: #744210; line-height: 1.65;
}

/* Grupos de sliders */
.slider-group {
    background: white; border-radius: 14px; border: 1px solid #e2e8f0;
    padding: 20px 22px; margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.slider-group-title {
    font-size: 0.88rem; font-weight: 700; color: #002d72;
    margin-bottom: 4px; display: flex; align-items: center; gap: 8px;
}
.slider-group-sub { font-size: 0.78rem; color: #718096; margin-bottom: 16px; }

/* Result card */
.result-card {
    border-radius: 18px; padding: 32px 24px;
    text-align: center; border: 3px solid;
    box-shadow: 0 4px 24px rgba(0,0,0,0.1);
    transition: all 0.3s;
}
.rc-buena     { border-color: #38a169; background: linear-gradient(135deg, #f0fff4, #c6f6d5); }
.rc-moderada  { border-color: #d69e2e; background: linear-gradient(135deg, #fffbeb, #fef3c7); }
.rc-mala      { border-color: #dd6b20; background: linear-gradient(135deg, #fffaf0, #fed7aa); }
.rc-muymala   { border-color: #e53e3e; background: linear-gradient(135deg, #fff5f5, #fed7d7); }
.rc-peligrosa { border-color: #805ad5; background: linear-gradient(135deg, #faf5ff, #e9d8fd); }

.rc-emoji { font-size: 3.5rem; margin-bottom: 8px; }
.rc-titulo { font-size: 2rem; font-weight: 800; margin: 8px 0; }
.rc-conf   { font-size: 0.9rem; opacity: .75; margin-top: 6px; }

.rc-txt-buena    { color: #22543d; }
.rc-txt-moderada { color: #78350f; }
.rc-txt-mala     { color: #7c2d12; }
.rc-txt-muymala  { color: #7f1d1d; }
.rc-txt-peligrosa{ color: #4c1d95; }

/* Barra probabilidad */
.bar-label { font-size: 11px; margin-bottom: 3px; color: #718096; }
.bar-wrap   { background: #e2e8f0; border-radius: 6px; height: 10px; overflow: hidden; margin-bottom: 10px; }
.bar-fill   { height: 10px; border-radius: 6px; transition: width .6s; }

/* Recomendación */
.recom-box {
    background: white; border: 1px solid #e2e8f0;
    border-radius: 12px; padding: 16px 18px; margin-top: 14px;
    font-size: 0.85rem; color: #4a5568; line-height: 1.7;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

/* Empty state */
.empty-state {
    background: white; border: 2px dashed #e2e8f0; border-radius: 16px;
    padding: 48px 24px; text-align: center; color: #a0aec0;
}

/* Section header */
.sec-head { display: flex; align-items: center; gap: 10px; margin: 24px 0 14px; padding-bottom: 10px; border-bottom: 2px solid #e2e8f0; }
.sec-head i { font-size: 1.1rem; color: #910048; }
.sec-head h3 { font-size: 1.1rem; font-weight: 700; color: #1a202c; margin: 0; }

/* ── CRITICAL FIXES: widget labels + selectbox light theme ── */
label,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] > div {
    color: #2d3748 !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
}
[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #1a202c !important;
    border: 1.5px solid #cbd5e0 !important;
    border-radius: 8px !important;
}
[data-baseweb="select"] svg { fill: #718096 !important; }
[data-baseweb="select"] span { color: #1a202c !important; }
[data-baseweb="popover"], [data-baseweb="menu"] { background: #ffffff !important; }
ul[role="listbox"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 8px !important;
}
li[role="option"] { background: #ffffff !important; color: #1a202c !important; }
li[role="option"]:hover { background: #fce4ee !important; color: #910048 !important; }

</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:24px 10px 18px;">
        <div style="font-size:3rem;margin-bottom:8px">🌬️</div>
        <div style="font-size:1.1rem;font-weight:700;color:white;letter-spacing:1px">SIAQ</div>
        <div style="font-size:0.72rem;color:#94a3b8;margin-top:6px;line-height:1.6">
            Sistema de Calidad del Aire
        </div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.12);margin:0 12px 18px;"></div>
    """, unsafe_allow_html=True)
    st.caption("🏛️ **UIDE · Maestría en Ciencia de Datos**")

# ── Cargar modelo ─────────────────────────────────────────────────────────────
@st.cache_resource
def cargar_modelo():
    pkl  = ROOT / "models" / "modelo_calidad_aire.pkl"
    meta = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    if not pkl.exists():
        return None, None, {}
    arte   = joblib.load(pkl)
    modelo = arte.get("modelo")
    imput  = arte.get("imputer")
    info   = json.load(open(meta, encoding="utf-8")) if meta.exists() else {}
    return modelo, imput, info

modelo, imputer, info = cargar_modelo()

ORDEN   = ["Buena","Moderada","Mala","Muy mala","Peligrosa"]
COLORES = {"Buena":"#38a169","Moderada":"#d69e2e","Mala":"#dd6b20","Muy mala":"#e53e3e","Peligrosa":"#805ad5"}
CLASES  = {
    "Buena":     {"cls":"rc-buena",    "txt":"rc-txt-buena",    "emoji":"🌿","ico":"🟢",
                  "recom":"El aire está en condiciones óptimas. ¡Perfecto para salir a caminar, correr o practicar deporte al aire libre!"},
    "Moderada":  {"cls":"rc-moderada", "txt":"rc-txt-moderada", "emoji":"🌤️","ico":"🟡",
                  "recom":"Calidad aceptable para la mayoría. Si tienes asma o eres muy sensible, podrías sentir ligeras molestias. Modera el ejercicio intenso."},
    "Mala":      {"cls":"rc-mala",     "txt":"rc-txt-mala",     "emoji":"⚠️","ico":"🟠",
                  "recom":"Riesgo para niños, adultos mayores y personas con enfermedades respiratorias. Reduce las actividades al aire libre."},
    "Muy mala":  {"cls":"rc-muymala",  "txt":"rc-txt-muymala",  "emoji":"🚨","ico":"🔴",
                  "recom":"Toda la población puede verse afectada. Evita salir. Usa mascarilla N95 si debes hacerlo. Cierra ventanas."},
    "Peligrosa": {"cls":"rc-peligrosa","txt":"rc-txt-peligrosa","emoji":"☠️","ico":"⚫",
                  "recom":"Emergencia ambiental. Permanece en interiores con ventanas y puertas cerradas. Busca atención médica si sientes síntomas."},
}
FEATURES = ["pm10","co","no2","o3","so2","temperatura","humedad","velocidad_viento","precipitacion","radiacion_solar","mes","anio"]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🔮 Predicción de Calidad del Aire")
st.markdown(
    "<p style='color:#718096;font-size:0.92rem;margin-top:-8px'>"
    "Ingresa los valores medidos y el sistema predecirá la calidad del aire al instante</p>",
    unsafe_allow_html=True,
)

if modelo is None:
    st.error("❌ Modelo no encontrado. Ejecuta primero el **Paso 06 (Entrenamiento)** en la página Pipeline.")
    st.stop()

st.markdown("""
<div class="info-box">
  ℹ️
  <strong>¿Cómo funciona la predicción?</strong><br>
  Igual que un médico que mira tus síntomas para diagnosticar una enfermedad, el sistema
  analiza los valores de contaminantes y condiciones meteorológicas para "diagnosticar"
  la calidad del aire. Cuanto más precisos sean los valores que ingresas, mejor será la predicción.
</div>
""", unsafe_allow_html=True)

# Modelo info
with st.expander("ℹ️ Información del modelo activo", expanded=False):
    ci1, ci2, ci3, ci4 = st.columns(4)
    ci1.metric("Algoritmo",     info.get("nombre_modelo","Reg. Logística"))
    ci2.metric("Precisión",     f"{info.get('accuracy',0):.2%}")
    ci3.metric("F1-Score",      f"{info.get('f1_macro',0):.4f}")
    ci4.metric("Entrenado con", f"{info.get('total_registros_train',728):,} registros")

st.divider()

# ── Layout form / result ──────────────────────────────────────────────────────
col_form, col_res = st.columns([3, 2], gap="large")

with col_form:
    st.markdown("""
    <div class="sec-head">
      🎛️
      <h3>Ingresa los valores</h3>
    </div>
    """, unsafe_allow_html=True)

    # ── Contaminantes ──────────────────────────────────────────────────────────
    st.markdown("""
    <div class="slider-group-title" style="margin-bottom:4px;">
      🏭
      Contaminantes atmosféricos
    </div>
    <div class="slider-group-sub">
      Son los gases y partículas producidos por vehículos, fábricas y actividad humana.
      Valores más altos = mayor contaminación.
    </div>
    """, unsafe_allow_html=True)

    fc1, fc2 = st.columns(2)
    with fc1:
        pm10 = st.slider("PM10 — Partículas de polvo (µg/m³)", 0.0, 300.0, 32.0, 0.5,
            help="Partículas gruesas visibles como polvo y smog. PM2.5 se calcula a partir de este valor. Normal en Quito: 20-60 µg/m³")
        co   = st.slider("CO — Monóxido de carbono (ppm)", 0.0, 10.0, 0.8, 0.1,
            help="Gas tóxico inodoro producido por vehículos. Valores normales < 4 ppm.")
        no2  = st.slider("NO₂ — Dióxido de nitrógeno (µg/m³)", 0.0, 200.0, 25.0, 1.0,
            help="Gas café-rojizo de vehículos y fábricas. Irrita el sistema respiratorio.")
    with fc2:
        o3   = st.slider("O₃ — Ozono troposférico (µg/m³)", 0.0, 200.0, 40.0, 1.0,
            help="Formado por reacción solar con otros gases. Dañino en la superficie, protector en la estratósfera.")
        so2  = st.slider("SO₂ — Dióxido de azufre (µg/m³)", 0.0, 100.0, 4.0, 0.5,
            help="Gas de olor a huevo podrido. Proviene de volcanes y combustibles fósiles.")

    st.divider()

    # ── Meteorología ───────────────────────────────────────────────────────────
    st.markdown("""
    <div class="slider-group-title" style="margin-bottom:4px;">
      🌤️
      Condiciones meteorológicas
    </div>
    <div class="slider-group-sub">
      El clima afecta directamente la dispersión de contaminantes.
      El viento y la lluvia ayudan a limpiar el aire; la humedad y temperatura influyen en su concentración.
    </div>
    """, unsafe_allow_html=True)

    fm1, fm2 = st.columns(2)
    with fm1:
        temperatura     = st.slider("🌡️ Temperatura (°C)", -5.0, 35.0, 17.0, 0.5,
            help="Temperatura del aire. En Quito oscila entre 8°C y 25°C típicamente.")
        humedad         = st.slider("💧 Humedad relativa (%)", 10.0, 100.0, 72.0, 1.0,
            help="Porcentaje de vapor de agua. Alta humedad puede concentrar contaminantes.")
        velocidad_viento= st.slider("🌬️ Velocidad del viento (m/s)", 0.0, 20.0, 3.5, 0.1,
            help="El viento dispersa los contaminantes. Más viento = aire más limpio generalmente.")
    with fm2:
        precipitacion   = st.slider("🌧️ Precipitación (mm)", 0.0, 50.0, 0.0, 0.5,
            help="Lluvia del día. La lluvia 'lava' el aire, reduciendo la concentración de partículas.")
        radiacion_solar = st.slider("☀️ Radiación solar (W/m²)", 0.0, 500.0, 220.0, 5.0,
            help="Energía solar. Alta radiación favorece la formación de ozono troposférico.")

    st.divider()

    # ── Fecha ──────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="slider-group-title" style="margin-bottom:4px;">
      📅
      Fecha de medición
    </div>
    <div class="slider-group-sub">La estacionalidad influye en la calidad del aire (invierno vs. verano).</div>
    """, unsafe_allow_html=True)

    fd1, fd2 = st.columns(2)
    with fd1:
        mes  = st.selectbox("Mes",list(range(1,13)),
            format_func=lambda m: ["Enero","Febrero","Marzo","Abril","Mayo","Junio",
                                   "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"][m-1],
            index=4)
    with fd2:
        anio = st.selectbox("Año",[2021,2022,2023,2024,2025,2026],index=2)

    st.markdown("")
    predecir = st.button("🔮 Predecir la calidad del aire ahora", use_container_width=True, type="primary")

# ── Resultado ─────────────────────────────────────────────────────────────────
with col_res:
    st.markdown("""
    <div class="sec-head">
      🎯
      <h3>Resultado de la predicción</h3>
    </div>
    """, unsafe_allow_html=True)

    if predecir or "ultima_pred" in st.session_state:
        X = np.array([[pm10,co,no2,o3,so2,temperatura,humedad,velocidad_viento,precipitacion,radiacion_solar,mes,anio]])
        X_imp = imputer.transform(X) if imputer else X
        cat_pred  = modelo.predict(X_imp)[0]
        probas    = modelo.predict_proba(X_imp)[0]
        clases    = list(modelo.classes_) if hasattr(modelo,"classes_") else ORDEN
        confianza = float(probas.max())

        if predecir:
            st.session_state.ultima_pred = {"cat":cat_pred,"probas":probas,"clases":clases,"confianza":confianza}

        up  = st.session_state.ultima_pred
        cat = up["cat"]
        cfg = CLASES.get(cat, CLASES["Moderada"])
        conf= up["confianza"]

        # Tarjeta de resultado
        st.markdown(f"""
<div class="result-card {cfg['cls']}">
  <div class="rc-emoji">{cfg['emoji']}</div>
  <div class="rc-titulo {cfg['txt']}">{cfg['ico']} {cat.upper()}</div>
  <div class="rc-conf" style="color:{COLORES.get(cat,'#718096')}">
    Confianza del modelo: <strong>{conf:.1%}</strong>
  </div>
</div>""", unsafe_allow_html=True)

        # Barras de probabilidad
        st.markdown("<div style='margin-top:18px;font-size:0.85rem;font-weight:700;color:#1a202c'>Probabilidad por categoría:</div>", unsafe_allow_html=True)
        proba_dict = dict(zip(up["clases"], up["probas"]))
        for cat_n in ORDEN:
            prob  = proba_dict.get(cat_n, 0.0)
            color = COLORES.get(cat_n, "#6b7280")
            ancho = int(prob * 100)
            marca = " ◀ predicha" if cat_n == cat else ""
            st.markdown(
                f'<div class="bar-label">{CLASES[cat_n]["ico"]} <strong>{cat_n}</strong>{marca} · {prob:.1%}</div>'
                f'<div class="bar-wrap"><div class="bar-fill" style="background:{color};width:{ancho}%"></div></div>',
                unsafe_allow_html=True,
            )

        # Recomendación
        st.markdown(f"""
<div class="recom-box">
  <strong>🛡️
  Recomendación de salud:</strong><br>
  {cfg['recom']}
</div>""", unsafe_allow_html=True)

    else:
        st.markdown("""
<div class="empty-state">
  <div style="font-size:3rem;margin-bottom:16px">🔮</div>
  <div style="font-size:1rem;font-weight:700;color:#4a5568;margin-bottom:8px">
    ¡Tu predicción aparecerá aquí!
  </div>
  <div style="font-size:0.83rem;line-height:1.6">
    Ajusta los valores en el formulario de la izquierda<br>
    y pulsa el botón <strong>Predecir</strong>
  </div>
</div>""", unsafe_allow_html=True)

# ── Historial ─────────────────────────────────────────────────────────────────
if "historial" not in st.session_state:
    st.session_state.historial = []

if predecir and "ultima_pred" in st.session_state:
    up = st.session_state.ultima_pred
    st.session_state.historial.append({
        "Mes/Año": f"{mes:02d}/{anio}",
        "PM10": f"{pm10:.1f}","CO": f"{co:.1f}",
        "Temp.": f"{temperatura:.1f}°C","Humedad": f"{humedad:.0f}%",
        "Predicción": up["cat"], "Confianza": f"{up['confianza']:.1%}",
    })

if st.session_state.historial:
    st.divider()
    st.markdown("""
    <div class="sec-head">
      🕐
      <h3>Historial de predicciones de esta sesión</h3>
    </div>
    """, unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(st.session_state.historial), hide_index=True, use_container_width=True)
    if st.button("🗑️ Limpiar historial"):
        st.session_state.historial = []
        if "ultima_pred" in st.session_state:
            del st.session_state.ultima_pred
        st.rerun()
