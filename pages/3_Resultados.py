import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Resultados del Modelo",
    page_icon="📊",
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

[data-testid="stMetric"] {
    background: white; border-radius: 12px; padding: 20px;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    border-left: 4px solid #910048;
}
[data-testid="stMetricValue"] { color: #910048 !important; font-size: 1.8rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #718096 !important; font-size: 0.85rem !important; }
[data-testid="stMetricDelta"] { color: #38a169 !important; }

.stButton > button {
    background: #910048 !important; color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    font-family: 'Poppins', sans-serif !important;
}

/* Info/Tip */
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
.success-box {
    background: #f0fff4; border-left: 4px solid #38a169;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 12px 0;
    font-size: 0.87rem; color: #22543d; line-height: 1.65;
}

/* Section header */
.sec-head { display: flex; align-items: center; gap: 10px; margin: 28px 0 16px; padding-bottom: 10px; border-bottom: 2px solid #e2e8f0; }
.sec-head i { font-size: 1.1rem; color: #910048; }
.sec-head h3 { font-size: 1.1rem; font-weight: 700; color: #1a202c; margin: 0; }

/* Chart cards */
.chart-card {
    background: white; border-radius: 14px; border: 1px solid #e2e8f0;
    padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.chart-title { font-size: 0.92rem; font-weight: 700; color: #1a202c; margin-bottom: 4px; }
.chart-sub   { font-size: 0.78rem; color: #718096; margin-bottom: 14px; line-height: 1.5; }

/* Acc bar */
.acc-item { margin: 10px 0; }
.acc-lbl  { font-size: 0.82rem; color: #4a5568; margin-bottom: 4px; display: flex; justify-content: space-between; }
.acc-bar  { background: #e2e8f0; border-radius: 6px; height: 12px; overflow: hidden; }
.acc-fill { height: 12px; border-radius: 6px; transition: width 0.5s; }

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
        <div style="font-size:0.72rem;color:#94a3b8;margin-top:6px;line-height:1.6">Sistema de Calidad del Aire</div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.12);margin:0 12px 18px;"></div>
    """, unsafe_allow_html=True)
    st.caption("🏛️ **UIDE · Maestría en Ciencia de Datos**")

# ── Cargar datos ──────────────────────────────────────────────────────────────
@st.cache_data
def cargar():
    info, df_pred, modelo = {}, pd.DataFrame(), None
    mp = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    pp = ROOT / "data"   / "processed" / "predicciones_generadas.csv"
    pk = ROOT / "models" / "modelo_calidad_aire.pkl"
    if mp.exists():
        info = json.load(open(mp, encoding="utf-8"))
    if pp.exists():
        df_pred = pd.read_csv(pp)
    if pk.exists():
        arte   = joblib.load(pk)
        modelo = arte.get("modelo")
    return info, df_pred, modelo

info, df_pred, modelo = cargar()

ORDEN   = ["Buena","Moderada","Mala","Muy mala","Peligrosa"]
COLORES = ["#38a169","#d69e2e","#dd6b20","#e53e3e","#805ad5"]
COLOR_D = dict(zip(ORDEN, COLORES))

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 📊 Resultados del Modelo de IA")
st.markdown(
    "<p style='color:#718096;font-size:0.92rem;margin-top:-8px'>"
    "¿Qué tan bien predice el sistema? Análisis detallado del modelo de aprendizaje automático</p>",
    unsafe_allow_html=True,
)

if not info:
    st.warning("⚠️ Metadata del modelo no encontrada. Ejecuta el **Paso 06** en la página Pipeline.")
    st.stop()

st.markdown("""
<div class="info-box">
  ℹ️
  <strong>¿Cómo interpretar estos resultados?</strong><br>
  Después de entrenar el modelo con datos históricos, lo probamos con datos que <em>nunca había visto antes</em>
  (el 20% del dataset). Estas métricas muestran qué tan bien predice el modelo en esos datos de prueba.
  Un modelo perfecto tendría 100% en todas las métricas (en la práctica, 97% ya es excelente).
</div>
""", unsafe_allow_html=True)

# ── Métricas ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  🏆
  <h3>¿Qué tan bien acierta el modelo?</h3>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Precisión general",   f"{info.get('accuracy',0):.2%}",
          help="De cada 100 predicciones, cuántas acertó correctamente")
c2.metric("F1-Score (balance)",  f"{info.get('f1_macro',0):.4f}",
          help="Medida equilibrada entre precisión y cobertura para todas las categorías")
c3.metric("Precisión por clase", f"{info.get('precision_macro',0):.4f}",
          help="De las predicciones positivas, cuántas eran realmente correctas")
c4.metric("Cobertura",           f"{info.get('recall_macro',0):.4f}",
          help="De los casos reales de cada categoría, cuántos detectó el modelo")
c5.metric("Datos de prueba",     f"{info.get('total_registros_test',0):,}",
          help="Registros usados para evaluar (no vistos durante el entrenamiento)")

# Explicaciones simples
col_e1, col_e2 = st.columns(2)
with col_e1:
    acc = info.get('accuracy', 0)
    stars = "⭐⭐⭐⭐⭐" if acc >= 0.95 else "⭐⭐⭐⭐" if acc >= 0.85 else "⭐⭐⭐"
    st.markdown(f"""
    <div class="success-box">
      <strong>{stars} Precisión: {acc:.1%}</strong><br>
      El modelo predice correctamente la categoría de calidad del aire en
      <strong>{acc:.1%}</strong> de los casos. En la práctica, de cada 100 mediciones,
      solo falla en aproximadamente {int((1-acc)*100)}.
    </div>
    """, unsafe_allow_html=True)

with col_e2:
    f1 = info.get('f1_macro', 0)
    st.markdown(f"""
    <div class="tip-box">
      💡
      <strong>¿Por qué el F1-Score es {f1:.2f} y no 1.0?</strong><br>
      Las categorías raras (como "Muy mala" con solo 1 registro) son difíciles de predecir
      con pocos ejemplos. El F1-Score penaliza esto, pero la precisión general sigue siendo muy alta.
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ── Distribución vs Predicciones ──────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  🥧
  <h3>¿Cómo se distribuyen los datos?</h3>
</div>
""", unsafe_allow_html=True)

col_d, col_p = st.columns(2)

with col_d:
    st.markdown("""
    <div class="chart-card">
      <div class="chart-title">Datos reales del dataset</div>
      <div class="chart-sub">¿Cuántos días de cada categoría hay en los datos históricos?</div>
    """, unsafe_allow_html=True)
    dist = info.get("distribucion_clases", {})
    cats   = [c for c in ORDEN if c in dist]
    counts = [dist[c] for c in cats]
    cols_b = [COLOR_D[c] for c in cats]
    fig = go.Figure(go.Bar(
        x=cats, y=counts, marker_color=cols_b, text=counts, textposition="outside",
        hovertemplate="<b>%{x}</b><br>%{y} registros (%{customdata:.1%})<extra></extra>",
        customdata=[c/sum(counts) for c in counts],
    ))
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
        showlegend=False, xaxis=dict(gridcolor="#f0f0f0"),
        yaxis=dict(gridcolor="#f0f0f0", title="Registros"),
        margin=dict(t=10,b=10,l=10,r=10), height=280,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_p:
    st.markdown("""
    <div class="chart-card">
      <div class="chart-title">Predicciones generadas</div>
      <div class="chart-sub">¿Qué predijo el modelo para los 910 registros históricos?</div>
    """, unsafe_allow_html=True)
    if not df_pred.empty and "categoria_predicha" in df_pred.columns:
        vc = df_pred["categoria_predicha"].value_counts()
        cp = [c for c in ORDEN if c in vc.index]
        vp = [vc[c] for c in cp]
        cl = [COLOR_D[c] for c in cp]
        fig2 = go.Figure(go.Pie(
            labels=cp, values=vp, marker=dict(colors=cl), hole=0.45,
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value} predicciones<br>%{percent}<extra></extra>",
        ))
        fig2.update_layout(
            plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=280,
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Ejecuta el Paso 07 en Pipeline para generar predicciones.")
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# ── Predicción vs Real ────────────────────────────────────────────────────────
if not df_pred.empty and {"categoria_real","categoria_predicha"}.issubset(df_pred.columns):
    st.markdown("""
    <div class="sec-head">
      ⚖️
      <h3>¿Dónde acierta y dónde se equivoca?</h3>
    </div>
    <div class="info-box">
      ℹ️
      <strong>Cómo leer la matriz de confusión:</strong> Los cuadros de la <em>diagonal</em>
      (esquina superior izquierda a inferior derecha) son los <strong>aciertos</strong>.
      Los cuadros fuera de la diagonal son errores: qué categoría predijo el modelo cuando en realidad era otra.
    </div>
    """, unsafe_allow_html=True)

    col_cm, col_acc = st.columns([2, 1])

    with col_cm:
        cats_cm = [c for c in ORDEN if c in df_pred["categoria_real"].unique()]
        cm = pd.crosstab(df_pred["categoria_real"], df_pred["categoria_predicha"],
                         rownames=["Real"], colnames=["Predicha"]
                        ).reindex(index=cats_cm, columns=cats_cm, fill_value=0)
        fig_cm = go.Figure(go.Heatmap(
            z=cm.values, x=cm.columns.tolist(), y=cm.index.tolist(),
            colorscale=[[0,"#f7fafc"],[0.3,"#bee3f8"],[0.7,"#3182ce"],[1,"#002d72"]],
            text=cm.values, texttemplate="%{text}",
            showscale=True,
            hovertemplate="Real: <b>%{y}</b><br>Predicha: <b>%{x}</b><br>Casos: %{z}<extra></extra>",
        ))
        fig_cm.update_layout(
            title=dict(text="Matriz de confusión (aciertos en la diagonal)", font=dict(size=13)),
            plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            xaxis_title="Categoría predicha", yaxis_title="Categoría real",
            margin=dict(t=40,b=20,l=20,r=20), height=360,
        )
        st.plotly_chart(fig_cm, use_container_width=True)

    with col_acc:
        st.markdown("<p style='font-size:0.88rem;font-weight:700;color:#1a202c;margin-bottom:12px'>Tasa de aciertos por categoría</p>", unsafe_allow_html=True)
        for cat in cats_cm:
            sub = df_pred[df_pred["categoria_real"] == cat]
            acc = (sub["categoria_predicha"] == cat).mean() if len(sub) else 0
            color = COLOR_D.get(cat, "#6b7280")
            icono = "✅" if acc >= 0.9 else "🟡" if acc >= 0.7 else "⚠️"
            st.markdown(f"""
            <div class="acc-item">
              <div class="acc-lbl">
                <span>{icono} {cat} <span style="font-size:0.72rem;color:#718096">({len(sub)} casos)</span></span>
                <strong style="color:{color}">{acc:.1%}</strong>
              </div>
              <div class="acc-bar"><div class="acc-fill" style="background:{color};width:{acc*100:.0f}%"></div></div>
            </div>""", unsafe_allow_html=True)

    st.divider()

# ── Confianza del modelo ──────────────────────────────────────────────────────
if not df_pred.empty and "confianza_prediccion" in df_pred.columns:
    st.markdown("""
    <div class="sec-head">
      🎯
      <h3>¿Con qué seguridad predice?</h3>
    </div>
    <div class="tip-box">
      💡
      <strong>¿Qué es la confianza?</strong> Cuando el modelo predice "Moderada",
      también indica qué tan seguro está: 95% significa "casi certero", 51% significa "apenas decidió".
      Una confianza alta indica que el modelo reconoció claramente el patrón.
    </div>
    """, unsafe_allow_html=True)

    col_h, col_bx = st.columns(2)
    with col_h:
        fig_h = px.histogram(df_pred, x="confianza_prediccion", nbins=40,
            color_discrete_sequence=["#910048"],
            labels={"confianza_prediccion":"Confianza del modelo"},
            title="¿Cómo se distribuye la confianza?")
        fig_h.update_layout(
            plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            showlegend=False, margin=dict(t=40,b=10,l=10,r=10), height=280,
            xaxis=dict(gridcolor="#f0f0f0", tickformat=".0%"),
            yaxis=dict(gridcolor="#f0f0f0"),
        )
        st.plotly_chart(fig_h, use_container_width=True)

    with col_bx:
        cats_box = [c for c in ORDEN if c in df_pred["categoria_predicha"].unique()]
        fig_bx = go.Figure()
        for cat in cats_box:
            sub = df_pred[df_pred["categoria_predicha"]==cat]["confianza_prediccion"]
            fig_bx.add_trace(go.Box(
                y=sub, name=cat, marker_color=COLOR_D.get(cat,"#6b7280"),
                boxpoints="outliers", line_width=2,
            ))
        fig_bx.update_layout(
            title="Confianza por categoría predicha",
            plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            showlegend=False, margin=dict(t=40,b=10,l=10,r=10), height=280,
            yaxis=dict(gridcolor="#f0f0f0", tickformat=".0%"),
        )
        st.plotly_chart(fig_bx, use_container_width=True)

    st.divider()

# ── Desempeño por estación ────────────────────────────────────────────────────
if not df_pred.empty and "estacion" in df_pred.columns:
    st.markdown("""
    <div class="sec-head">
      📍
      <h3>Precisión por estación de monitoreo</h3>
    </div>
    """, unsafe_allow_html=True)

    est_stats = (
        df_pred.assign(acierto=df_pred["categoria_real"]==df_pred["categoria_predicha"])
        .groupby("estacion")
        .agg(total=("acierto","count"), aciertos=("acierto","sum"),
             conf_media=("confianza_prediccion","mean"))
        .assign(accuracy=lambda d: d["aciertos"]/d["total"])
        .reset_index().sort_values("accuracy", ascending=False)
    )

    fig_est = go.Figure(go.Bar(
        x=est_stats["estacion"], y=est_stats["accuracy"],
        marker_color=["#38a169" if a>=0.95 else "#d69e2e" if a>=0.85 else "#e53e3e" for a in est_stats["accuracy"]],
        text=[f"{a:.1%}" for a in est_stats["accuracy"]], textposition="outside",
        hovertemplate="<b>%{x}</b><br>Precisión: %{y:.2%}<extra></extra>",
    ))
    fig_est.update_layout(
        plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
        showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=280,
        xaxis=dict(gridcolor="#f0f0f0"),
        yaxis=dict(gridcolor="#f0f0f0", tickformat=".0%", range=[0,1.1], title="Precisión"),
    )
    st.plotly_chart(fig_est, use_container_width=True)
    st.dataframe(
        est_stats.rename(columns={"estacion":"Estación","total":"Total","aciertos":"Aciertos",
                                   "conf_media":"Confianza media","accuracy":"Precisión"})
                 .style.format({"Confianza media":"{:.2%}","Precisión":"{:.2%}"}),
        hide_index=True, use_container_width=True,
    )
    st.divider()

# ── Importancia de variables ──────────────────────────────────────────────────
if modelo is not None and hasattr(modelo,"named_steps"):
    try:
        clf = None
        for v in modelo.named_steps.values():
            if hasattr(v,"coef_"):
                clf = v; break
        if clf:
            st.markdown("""
            <div class="sec-head">
              🔎
              <h3>¿Qué variables influyen más en la predicción?</h3>
            </div>
            <div class="tip-box">
              💡
              <strong>Coeficientes del modelo:</strong> Las variables con valores más altos tienen
              mayor influencia en la predicción. Esto nos dice cuáles son los contaminantes
              más importantes para determinar la calidad del aire.
            </div>
            """, unsafe_allow_html=True)

            FEATURES = ["pm10","co","no2","o3","so2","temperatura","humedad",
                        "velocidad_viento","precipitacion","radiacion_solar","mes","anio"]
            FEAT_NAMES = {"pm10":"PM10 (partículas)","co":"CO (monóxido)","no2":"NO₂ (nitrógeno)",
                          "o3":"O₃ (ozono)","so2":"SO₂ (azufre)","temperatura":"Temperatura",
                          "humedad":"Humedad","velocidad_viento":"Viento","precipitacion":"Precipitación",
                          "radiacion_solar":"Radiación solar","mes":"Mes","anio":"Año"}
            coef_abs = np.abs(clf.coef_).mean(axis=0)
            coef_df  = pd.DataFrame({"Variable":[FEAT_NAMES.get(f,f) for f in FEATURES],"Importancia":coef_abs})
            coef_df  = coef_df.sort_values("Importancia")

            fig_c = go.Figure(go.Bar(
                x=coef_df["Importancia"], y=coef_df["Variable"], orientation="h",
                marker_color="#910048",
                hovertemplate="<b>%{y}</b><br>Importancia: %{x:.4f}<extra></extra>",
            ))
            fig_c.update_layout(
                plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
                margin=dict(t=10,b=10,l=10,r=10), height=380,
                xaxis=dict(gridcolor="#f0f0f0", title="Importancia relativa"),
                yaxis=dict(gridcolor="#f0f0f0"),
            )
            st.plotly_chart(fig_c, use_container_width=True)
    except Exception:
        pass

# ── Detalles técnicos ─────────────────────────────────────────────────────────
with st.expander("🔧 Detalles técnicos del entrenamiento (para curiosos)", expanded=False):
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("**Configuración del entrenamiento**")
        st.json({
            "algoritmo": info.get("nombre_modelo","N/A"),
            "criterio_seleccion": info.get("criterio_seleccion","F1-score macro"),
            "division_datos": f"{int((1-info.get('test_size',0.2))*100)}% entrenamiento / {int(info.get('test_size',0.2)*100)}% prueba",
            "semilla_aleatoria": info.get("random_state",42),
            "total_registros": info.get("total_registros",0),
            "fecha_entrenamiento": info.get("fecha_entrenamiento","N/A"),
        })
    with col_t2:
        st.markdown("**Variables utilizadas (12 en total)**")
        feats = info.get("variables_utilizadas",[])
        names = {"pm10":"PM10 — Partículas gruesas","co":"CO — Monóxido de carbono",
                 "no2":"NO₂ — Dióxido de nitrógeno","o3":"O₃ — Ozono",
                 "so2":"SO₂ — Dióxido de azufre","temperatura":"Temperatura del aire",
                 "humedad":"Humedad relativa","velocidad_viento":"Velocidad del viento",
                 "precipitacion":"Precipitación","radiacion_solar":"Radiación solar",
                 "mes":"Mes del año","anio":"Año"}
        for i, f in enumerate(feats,1):
            st.caption(f"`{i:02d}` {names.get(f,f)}")
