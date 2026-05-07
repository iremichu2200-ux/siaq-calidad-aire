import streamlit as st
import pandas as pd
from pathlib import Path
import json

ROOT = Path(__file__).parent

st.set_page_config(
    page_title="SIAQ · Calidad del Aire Quito",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
html, body, [class*="css"] { font-family: 'Poppins', sans-serif !important; }
.stApp { background: #f4f6f9; }

[data-testid="stSidebar"] { background: linear-gradient(160deg, #002d72 0%, #001a44 100%) !important; }
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span { color: #cbd5e0 !important; }
[data-testid="stSidebarNav"] a { color: white !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,0.1) !important; }

[data-testid="stMetric"] {
    background: white; border-radius: 12px; padding: 20px;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    border-left: 4px solid #910048;
}
[data-testid="stMetricValue"] { color: #910048 !important; font-size: 1.8rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #718096 !important; font-size: 0.85rem !important; }
[data-testid="stMetricDelta"] { color: #38a169 !important; }

.stButton > button {
    background: #910048 !important; color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    font-family: 'Poppins', sans-serif !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #7a003c !important;
    box-shadow: 0 4px 12px rgba(145,0,72,0.35) !important;
    transform: translateY(-1px) !important;
}

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #002d72 0%, #4a0026 60%, #910048 100%);
    border-radius: 20px; padding: 52px 44px; color: white;
    margin-bottom: 32px; position: relative; overflow: hidden;
}
.hero::before {
    content: ""; position: absolute; top: -50px; right: -50px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(255,204,0,0.2) 0%, transparent 70%);
    border-radius: 50%;
}
.hero::after {
    content: ""; position: absolute; bottom: -60px; left: -30px;
    width: 280px; height: 280px;
    background: radial-gradient(circle, rgba(255,255,255,0.05) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(255,204,0,0.2); border: 1px solid rgba(255,204,0,0.5);
    color: #FFCC00; padding: 5px 14px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 700; letter-spacing: 1.5px;
    text-transform: uppercase; margin-bottom: 18px;
}
.hero-title { font-size: 2.3rem; font-weight: 800; margin: 0 0 12px; line-height: 1.15; }
.hero-sub { font-size: 1rem; opacity: 0.88; line-height: 1.65; margin-bottom: 28px; max-width: 600px; }
.hero-stats {
    display: flex; gap: 28px; flex-wrap: wrap;
    border-top: 1px solid rgba(255,255,255,0.15);
    padding-top: 24px; margin-top: 8px;
}
.hero-stat { text-align: center; }
.hero-stat-val { font-size: 1.6rem; font-weight: 800; color: #FFCC00; }
.hero-stat-lbl { font-size: 0.72rem; opacity: 0.75; text-transform: uppercase; letter-spacing: 1px; }

/* ── Feature cards ── */
.feat-card {
    background: white; border-radius: 14px; padding: 26px 22px;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    height: 100%; transition: box-shadow 0.25s, transform 0.25s;
}
.feat-card:hover { box-shadow: 0 8px 24px rgba(0,0,0,0.1); transform: translateY(-2px); }
.feat-icon {
    width: 54px; height: 54px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.3rem; margin-bottom: 16px;
}
.fi-red  { background: #fce4ee; color: #910048; }
.fi-blue { background: #e8eef8; color: #002d72; }
.fi-gold { background: #fff8e1; color: #b7791f; }
.fi-green{ background: #e6fffa; color: #285e61; }
.feat-title { font-size: 1rem; font-weight: 700; color: #1a202c; margin-bottom: 8px; }
.feat-text  { font-size: 0.84rem; color: #718096; line-height: 1.65; }

/* ── Process steps ── */
.process-wrap { display: flex; margin: 20px 0; gap: 0; }
.ps {
    flex: 1; background: white; border: 1px solid #e2e8f0;
    padding: 20px 14px; text-align: center;
    position: relative; box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.ps:first-child { border-radius: 14px 0 0 14px; }
.ps:last-child  { border-radius: 0 14px 14px 0; }
.ps-num {
    width: 30px; height: 30px; background: #910048; color: white;
    border-radius: 50%; display: flex; align-items: center; justify-content: center;
    font-size: 0.8rem; font-weight: 700; margin: 0 auto 10px;
}
.ps-arrow {
    position: absolute; right: -13px; top: 50%; transform: translateY(-50%);
    width: 26px; height: 26px; background: white; border: 1px solid #e2e8f0;
    border-radius: 50%; display: flex; align-items: center; justify-content: center;
    color: #910048; font-size: 0.65rem; z-index: 2;
}
.ps:last-child .ps-arrow { display: none; }
.ps-ico  { font-size: 1.5rem; margin-bottom: 8px; }
.ps-name { font-size: 0.82rem; font-weight: 700; color: #1a202c; }
.ps-desc { font-size: 0.72rem; color: #718096; margin-top: 4px; line-height: 1.45; }

/* ── Nav cards ── */
.nav-card {
    background: white; border-radius: 14px; padding: 28px 16px;
    border: 2px solid #e2e8f0; text-align: center;
    transition: all 0.25s; cursor: pointer;
}
.nav-card:hover { border-color: #910048; box-shadow: 0 8px 24px rgba(145,0,72,0.14); transform: translateY(-4px); }
.nc-ico   { font-size: 2.2rem; margin-bottom: 14px; }
.nc-title { font-size: 0.95rem; font-weight: 700; color: #1a202c; margin-bottom: 8px; }
.nc-desc  { font-size: 0.78rem; color: #718096; line-height: 1.55; }

/* ── Info / Tip boxes ── */
.info-box {
    background: #ebf4ff; border-left: 4px solid #002d72;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 16px 0;
    font-size: 0.87rem; color: #2a4365; line-height: 1.65;
}
.tip-box {
    background: #fffbeb; border-left: 4px solid #d69e2e;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 16px 0;
    font-size: 0.87rem; color: #744210; line-height: 1.65;
}

/* ── Category pills ── */
.pill-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.pill-table td { padding: 10px 14px; border-bottom: 1px solid #f0f0f0; }
.pill-table tr:last-child td { border-bottom: none; }
.pill-table tr:hover td { background: #f9f9f9; }
.pill { display: inline-block; padding: 3px 12px; border-radius: 20px; font-weight: 600; font-size: 0.78rem; }
.p-buena    { background: #c6f6d5; color: #22543d; }
.p-moderada { background: #fef3c7; color: #78350f; }
.p-mala     { background: #fed7aa; color: #7c2d12; }
.p-muymala  { background: #fee2e2; color: #7f1d1d; }
.p-peligrosa{ background: #ede9fe; color: #4c1d95; }

/* ── Section heading ── */
.sec-head {
    display: flex; align-items: center; gap: 10px;
    margin: 36px 0 18px; padding-bottom: 10px;
    border-bottom: 2px solid #e2e8f0;
}
.sec-head i { font-size: 1.15rem; color: #910048; }
.sec-head h3 { font-size: 1.15rem; font-weight: 700; color: #1a202c; margin: 0; }

/* ── Footer ── */
.uide-footer {
    background: linear-gradient(90deg, #002d72, #910048);
    color: rgba(255,255,255,0.85); padding: 22px 28px;
    border-radius: 12px; font-size: 0.8rem; text-align: center;
    margin-top: 36px; line-height: 1.9;
}
.uide-footer strong { color: #FFCC00; }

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
        <div style="font-size:1.15rem;font-weight:700;color:white;letter-spacing:1px">SIAQ</div>
        <div style="font-size:0.72rem;color:#94a3b8;margin-top:6px;line-height:1.6">
            Sistema Inteligente de<br>Análisis de Calidad del Aire
        </div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.12);margin:0 12px 18px;"></div>
    """, unsafe_allow_html=True)
    st.caption("🏛️ **Universidad Internacional del Ecuador**")
    st.caption("Maestría en Ciencia de Datos e IA")
    st.caption("Irene Michelle Lozano Bayas · 2026")

# ── Cargar métricas ───────────────────────────────────────────────────────────
def cargar_metricas():
    m = {"registros": 910, "estaciones": 7, "f1_score": 0.7233,
         "predicciones": 910, "modelo": "Regresión Logística",
         "accuracy": 0.9725, "confianza": 0.9365}
    try:
        df = pd.read_csv(ROOT / "data" / "processed" / "dataset_modelo.csv")
        m["registros"] = len(df)
        m["estaciones"] = df["estacion"].nunique() if "estacion" in df.columns else 7
    except Exception:
        pass
    try:
        meta = json.load(open(ROOT / "models" / "metadata_modelo_calidad_aire.json", encoding="utf-8"))
        m["f1_score"] = meta.get("f1_macro", 0.7233)
        m["accuracy"] = meta.get("accuracy", 0.9725)
        m["modelo"]   = meta.get("mejor_modelo", "Regresión Logística")
    except Exception:
        pass
    try:
        dp = pd.read_csv(ROOT / "data" / "processed" / "predicciones_generadas.csv")
        m["predicciones"] = len(dp)
        if "confianza_prediccion" in dp.columns:
            m["confianza"] = round(dp["confianza_prediccion"].mean(), 4)
    except Exception:
        pass
    return m

m = cargar_metricas()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <div class="hero-badge">🌬️ &nbsp; Proyecto Académico UIDE 2026</div>
  <div class="hero-title">¿El aire de Quito es<br>seguro para respirar hoy?</div>
  <div class="hero-sub">
    <strong>SIAQ</strong> es un sistema de inteligencia artificial que analiza datos de
    contaminantes atmosféricos y predice automáticamente la <em>calidad del aire</em>
    en las estaciones de monitoreo de Quito, Ecuador.
  </div>
  <div class="hero-stats">
    <div class="hero-stat">
      <div class="hero-stat-val">{m['registros']:,}</div>
      <div class="hero-stat-lbl">Mediciones analizadas</div>
    </div>
    <div class="hero-stat">
      <div class="hero-stat-val">{m['estaciones']}</div>
      <div class="hero-stat-lbl">Estaciones REMMAQ</div>
    </div>
    <div class="hero-stat">
      <div class="hero-stat-val">{m['accuracy']:.1%}</div>
      <div class="hero-stat-lbl">Precisión del modelo</div>
    </div>
    <div class="hero-stat">
      <div class="hero-stat-val">{m['predicciones']:,}</div>
      <div class="hero-stat-lbl">Predicciones generadas</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── ¿Qué es SIAQ? ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  ❓
  <h3>¿Qué hace SIAQ?</h3>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

cards = [
    ("fi-red",   "fa-smog",                "Mide la contaminación",
     "Recopila mediciones reales de gases y partículas (PM10, CO, NO₂, O₃, SO₂) de 7 estaciones distribuidas en Quito."),
    ("fi-blue",  "fa-brain",               "Aprende de los datos",
     "Usa algoritmos de aprendizaje automático (Machine Learning) para reconocer patrones y aprender cuándo el aire es peligroso."),
    ("fi-gold",  "fa-wand-magic-sparkles", "Predice la calidad",
     "Con solo ingresar los valores del día, el sistema predice en segundos si el aire es Bueno, Moderado, Malo o Peligroso."),
    ("fi-green", "fa-shield-halved",       "Protege tu salud",
     "Muestra recomendaciones claras para que puedas tomar decisiones: salir a correr, evitar actividades al aire libre, etc."),
]

for col, (ico_cls, ico, title, text) in zip([col1, col2, col3, col4], cards):
    with col:
        st.markdown(f"""
        <div class="feat-card">
          <div class="feat-icon {ico_cls}"></div>
          <div class="feat-title">{title}</div>
          <div class="feat-text">{text}</div>
        </div>
        """, unsafe_allow_html=True)

# ── ¿Por qué importa? ─────────────────────────────────────────────────────────
st.markdown("""
<div class="info-box">
  ℹ️
  <strong>¿Por qué es importante conocer la calidad del aire?</strong><br>
  La contaminación atmosférica causa más de 7 millones de muertes al año a nivel mundial (OMS).
  En Quito, el tráfico vehicular y la actividad industrial generan gases y partículas que afectan
  especialmente a niños, adultos mayores y personas con asma o enfermedades cardíacas.
  Conocer el estado del aire nos permite protegernos.
</div>
""", unsafe_allow_html=True)

# ── Cómo clasifica ────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  📊
  <h3>¿Cómo se clasifica la calidad del aire?</h3>
</div>
""", unsafe_allow_html=True)

col_tabla, col_explica = st.columns([1, 1])

with col_tabla:
    st.markdown("""
    <p style="font-size:0.85rem;color:#718096;margin-bottom:12px">
    El sistema usa los estándares <strong>EPA (EE.UU.)</strong> basados en la concentración de
    PM2.5, la partícula más dañina para la salud:
    </p>
    <table class="pill-table">
      <tr>
        <td><span class="pill p-buena">🟢 Buena</span></td>
        <td style="color:#718096">PM2.5 ≤ 12 µg/m³</td>
        <td style="color:#718096">Ideal para actividades al aire libre</td>
      </tr>
      <tr>
        <td><span class="pill p-moderada">🟡 Moderada</span></td>
        <td style="color:#718096">12 – 35.4 µg/m³</td>
        <td style="color:#718096">Aceptable, precaución si eres sensible</td>
      </tr>
      <tr>
        <td><span class="pill p-mala">🟠 Mala</span></td>
        <td style="color:#718096">35.4 – 55.4 µg/m³</td>
        <td style="color:#718096">Niños y adultos mayores en riesgo</td>
      </tr>
      <tr>
        <td><span class="pill p-muymala">🔴 Muy mala</span></td>
        <td style="color:#718096">55.4 – 150.4 µg/m³</td>
        <td style="color:#718096">Riesgo general, evitar salir</td>
      </tr>
      <tr>
        <td><span class="pill p-peligrosa">⚫ Peligrosa</span></td>
        <td style="color:#718096">> 150.4 µg/m³</td>
        <td style="color:#718096">Emergencia ambiental</td>
      </tr>
    </table>
    """, unsafe_allow_html=True)

with col_explica:
    st.markdown("""
    <div class="tip-box">
      💡
      <strong>¿Qué es PM2.5?</strong><br>
      Son partículas tan pequeñas que no puedes verlas a simple vista (2.5 micrómetros de diámetro,
      30 veces más pequeñas que un cabello humano). Entran directo a los pulmones y al torrente
      sanguíneo, causando problemas respiratorios y cardíacos.
    </div>
    <div class="tip-box" style="margin-top:12px">
      🔍
      <strong>¿Cómo se mide?</strong><br>
      Las estaciones REMMAQ de Quito usan sensores automáticos que miden continuamente
      la concentración de partículas y gases en el aire, reportando en µg/m³ (microgramos
      por metro cúbico).
    </div>
    """, unsafe_allow_html=True)

# ── Cómo funciona ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  ⚙️
  <h3>¿Cómo funciona el sistema paso a paso?</h3>
</div>
<p style="font-size:0.87rem;color:#718096;margin-bottom:16px">
Imagina SIAQ como una cadena de montaje: cada etapa transforma los datos en información útil.
</p>
<div class="process-wrap">
  <div class="ps">
    <div class="ps-num">1</div>
    <div class="ps-ico">📥</div>
    <div class="ps-name">Recolección</div>
    <div class="ps-desc">Se leen los datos de medición de las 7 estaciones de Quito</div>
    <div class="ps-arrow">›</div>
  </div>
  <div class="ps">
    <div class="ps-num">2</div>
    <div class="ps-ico">🧹</div>
    <div class="ps-name">Limpieza</div>
    <div class="ps-desc">Se corrigen errores y se rellenan datos faltantes</div>
    <div class="ps-arrow">›</div>
  </div>
  <div class="ps">
    <div class="ps-num">3</div>
    <div class="ps-ico">🗃️</div>
    <div class="ps-name">Almacenamiento</div>
    <div class="ps-desc">Los datos limpios se guardan en una base de datos SQL</div>
    <div class="ps-arrow">›</div>
  </div>
  <div class="ps">
    <div class="ps-num">4</div>
    <div class="ps-ico">🤖</div>
    <div class="ps-name">Aprendizaje</div>
    <div class="ps-desc">El modelo de IA aprende de los datos históricos</div>
    <div class="ps-arrow">›</div>
  </div>
  <div class="ps">
    <div class="ps-num">5</div>
    <div class="ps-ico">🔮</div>
    <div class="ps-name">Predicción</div>
    <div class="ps-desc">El sistema predice la calidad del aire automáticamente</div>
    <div class="ps-arrow"></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Métricas ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head" style="margin-top:36px">
  📈
  <h3>Estado actual del sistema</h3>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Mediciones procesadas",  f"{m['registros']:,}",     "Período 2021–2023")
c2.metric("Precisión del modelo",   f"{m['accuracy']:.2%}",    f"Algoritmo: {m['modelo'][:14]}")
c3.metric("Predicciones generadas", f"{m['predicciones']:,}",  f"Confianza: {m['confianza']:.1%}")
c4.metric("Estaciones monitoreadas",str(m['estaciones']),      "Red REMMAQ Quito")

# ── Navegación ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head" style="margin-top:36px">
  🗺️
  <h3>Explora el sistema</h3>
</div>
<p style="font-size:0.87rem;color:#718096;margin-bottom:20px">
  Navega por las secciones usando el <strong>menú lateral</strong> o los accesos rápidos:
</p>
""", unsafe_allow_html=True)

nc1, nc2, nc3, nc4 = st.columns(4)
nav = [
    (nc1, "pages/1_Pipeline.py",   "⚙️", "Ver el Pipeline",
     "Observa en tiempo real cómo fluyen los datos desde la recolección hasta las predicciones."),
    (nc2, "pages/2_Prediccion.py", "🔮", "Hacer una Predicción",
     "Ingresa valores de contaminantes y obtén al instante la calidad del aire predicha."),
    (nc3, "pages/3_Resultados.py", "📊", "Ver Resultados",
     "Analiza qué tan bien predice el modelo y compara predicciones con la realidad."),
    (nc4, "pages/4_Explorador.py", "🗺️", "Explorar Datos",
     "Filtra y visualiza las mediciones históricas de las estaciones de Quito."),
]
for col, page, ico, title, desc in nav:
    with col:
        st.markdown(f"""
        <div class="nav-card">
          <div class="nc-ico">{ico}</div>
          <div class="nc-title">{title}</div>
          <div class="nc-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)
        st.page_link(page, label=f"Abrir →", use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="uide-footer">
  <strong>SIAQ</strong> · Sistema Inteligente de Análisis Predictivo de la Calidad del Aire ·
  <strong>Irene Michelle Lozano Bayas</strong><br>
  Universidad Internacional del Ecuador (UIDE) · Maestría en Ciencia de Datos y Máquinas de Aprendizaje con mención en IA ·
  Tutora: <strong>Mgtr. Karla Mora</strong> · Mayo 2026
</div>
""", unsafe_allow_html=True)
