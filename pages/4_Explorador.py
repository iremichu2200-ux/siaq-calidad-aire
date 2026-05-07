import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Explorador de Datos",
    page_icon="🗺️",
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
    background: white; border-radius: 12px; padding: 16px;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    border-left: 4px solid #910048;
}
[data-testid="stMetricValue"] { color: #910048 !important; font-size: 1.6rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #718096 !important; font-size: 0.82rem !important; }

.stButton > button {
    background: #910048 !important; color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    font-family: 'Poppins', sans-serif !important;
}
.stDownloadButton > button { background: #002d72 !important; }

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

.sec-head { display: flex; align-items: center; gap: 10px; margin: 28px 0 14px; padding-bottom: 10px; border-bottom: 2px solid #e2e8f0; }
.sec-head i { font-size: 1.1rem; color: #910048; }
.sec-head h3 { font-size: 1.1rem; font-weight: 700; color: #1a202c; margin: 0; }

.stat-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: white; border: 1px solid #e2e8f0; border-radius: 20px;
    padding: 6px 14px; font-size: 0.82rem; font-weight: 600;
    color: #4a5568; box-shadow: 0 1px 3px rgba(0,0,0,0.04); margin: 3px;
}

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

ORDEN   = ["Buena","Moderada","Mala","Muy mala","Peligrosa"]
COLORES = {"Buena":"#38a169","Moderada":"#d69e2e","Mala":"#dd6b20","Muy mala":"#e53e3e","Peligrosa":"#805ad5"}

# ── Sidebar / Filtros ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:24px 10px 18px;">
        <div style="font-size:3rem;margin-bottom:8px">🌬️</div>
        <div style="font-size:1.1rem;font-weight:700;color:white;letter-spacing:1px">SIAQ</div>
        <div style="font-size:0.72rem;color:#94a3b8;margin-top:6px;line-height:1.6">Sistema de Calidad del Aire</div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.12);margin:0 12px 18px;"></div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="color:white;font-size:0.88rem;font-weight:700;margin-bottom:12px;">
      🔽
      Filtros de exploración
    </div>
    """, unsafe_allow_html=True)

# ── Cargar datos ──────────────────────────────────────────────────────────────
@st.cache_data
def cargar():
    path = ROOT / "data" / "processed" / "dataset_modelo.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df

df = cargar()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🗺️ Explorador de Datos Históricos")
st.markdown(
    "<p style='color:#718096;font-size:0.92rem;margin-top:-8px'>"
    "Explora y filtra las mediciones de calidad del aire de Quito 2021–2023</p>",
    unsafe_allow_html=True,
)

if df.empty:
    st.error("❌ Dataset no encontrado. Ejecuta los **Pasos 02 y 03** en la página Pipeline.")
    st.stop()

st.markdown("""
<div class="info-box">
  ℹ️
  <strong>¿Qué datos estás explorando?</strong><br>
  Este explorador muestra las <strong>910 mediciones</strong> de calidad del aire registradas en las
  7 estaciones de la Red REMMAQ de Quito entre 2021 y 2023. Usa los filtros del menú lateral
  para enfocarte en una estación, período o categoría específica.
</div>
""", unsafe_allow_html=True)

# Filtros
with st.sidebar:
    estaciones = sorted(df["estacion"].dropna().unique()) if "estacion" in df.columns else []
    est_sel = st.multiselect("🏙️ Estaciones", estaciones, default=estaciones)

    cats_disp = [c for c in ORDEN if "categoria_calidad" in df.columns and c in df["categoria_calidad"].unique()]
    if not cats_disp and "categoria_calidad" in df.columns:
        cats_disp = sorted(df["categoria_calidad"].dropna().unique())
    cats_sel = st.multiselect("🎨 Categorías", cats_disp, default=cats_disp)

    if "fecha" in df.columns and df["fecha"].notna().any():
        fmin, fmax = df["fecha"].min().date(), df["fecha"].max().date()
        frango = st.date_input("📅 Rango de fechas", value=(fmin,fmax), min_value=fmin, max_value=fmax)
    else:
        frango = None

    st.divider()
    st.caption("SIAQ · REMMAQ Quito 2021–2023")
    st.caption("Irene Michelle Lozano Bayas · UIDE 2026")

# Aplicar filtros
df_f = df.copy()
if est_sel and "estacion" in df_f.columns:
    df_f = df_f[df_f["estacion"].isin(est_sel)]
if cats_sel and "categoria_calidad" in df_f.columns:
    df_f = df_f[df_f["categoria_calidad"].isin(cats_sel)]
if frango and len(frango)==2 and "fecha" in df_f.columns:
    df_f = df_f[(df_f["fecha"].dt.date >= frango[0]) & (df_f["fecha"].dt.date <= frango[1])]

# ── Métricas del subset ───────────────────────────────────────────────────────
total = len(df_f)
c1,c2,c3,c4 = st.columns(4)
c1.metric("Registros seleccionados", f"{total:,}", f"de {len(df):,} total")
c2.metric("PM2.5 promedio", f"{df_f['pm25'].mean():.1f} µg/m³" if "pm25" in df_f.columns else "N/D")
c3.metric("Temperatura promedio", f"{df_f['temperatura'].mean():.1f} °C" if "temperatura" in df_f.columns else "N/D")
c4.metric("Humedad promedio", f"{df_f['humedad'].mean():.1f} %" if "humedad" in df_f.columns else "N/D")

# Categoría dominante
if "categoria_calidad" in df_f.columns and not df_f.empty:
    vc = df_f["categoria_calidad"].value_counts()
    st.markdown("<div style='margin-top:12px'>", unsafe_allow_html=True)
    for cat, cnt in vc.items():
        pct = cnt/total*100
        color = COLORES.get(str(cat),"#6b7280")
        st.markdown(
            f'<span class="stat-pill"><span style="color:{color}">●</span> {cat}: <strong>{cnt}</strong> ({pct:.1f}%)</span>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# ── Evolución temporal ────────────────────────────────────────────────────────
if "fecha" in df_f.columns and "categoria_calidad" in df_f.columns and not df_f.empty:
    st.markdown("""
    <div class="sec-head">
      📈
      <h3>¿Cómo ha variado la calidad del aire en el tiempo?</h3>
    </div>
    <p style="font-size:0.85rem;color:#718096;margin-bottom:12px">
      Cada barra representa un mes. Los colores muestran cuántos días de cada categoría hubo.
      Busca patrones: ¿hay meses más contaminados? ¿Hay tendencia a mejorar?
    </p>
    """, unsafe_allow_html=True)

    df_mes = (df_f.assign(mes_anio=df_f["fecha"].dt.to_period("M").astype(str))
              .groupby(["mes_anio","categoria_calidad"]).size().reset_index(name="count"))
    fig_t = go.Figure()
    for cat in ORDEN:
        sub = df_mes[df_mes["categoria_calidad"]==cat]
        if sub.empty: continue
        fig_t.add_trace(go.Bar(
            x=sub["mes_anio"], y=sub["count"], name=cat,
            marker_color=COLORES.get(cat,"#6b7280"),
            hovertemplate=f"<b>{cat}</b><br>%{{x}}<br>%{{y}} registros<extra></extra>",
        ))
    fig_t.update_layout(
        barmode="stack", plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
        legend=dict(orientation="h",yanchor="bottom",y=1.02),
        xaxis=dict(gridcolor="#f0f0f0",title="Mes"),
        yaxis=dict(gridcolor="#f0f0f0",title="Registros"),
        margin=dict(t=40,b=10,l=10,r=10), height=320,
    )
    st.plotly_chart(fig_t, use_container_width=True)
    st.divider()

# ── PM2.5 por estación ────────────────────────────────────────────────────────
col_bx, col_cat = st.columns(2)

with col_bx:
    st.markdown("""
    <div class="sec-head" style="margin-top:0">
      📍
      <h3>PM2.5 por estación</h3>
    </div>
    <p style="font-size:0.82rem;color:#718096;margin-bottom:10px">
      El diagrama de caja muestra el rango típico. El punto central es la mediana.
      Los puntos fuera de la caja son días atípicos (muy buenos o muy malos).
    </p>
    """, unsafe_allow_html=True)
    if "pm25" in df_f.columns and "estacion" in df_f.columns and not df_f.empty:
        est_ord = df_f.groupby("estacion")["pm25"].median().sort_values(ascending=False).index.tolist()
        fig_bx = go.Figure()
        for est in est_ord:
            vals = df_f[df_f["estacion"]==est]["pm25"].dropna()
            fig_bx.add_trace(go.Box(y=vals, name=est, boxpoints="outliers",
                marker_color="#910048", line_color="#910048",
                hovertemplate=f"<b>{est}</b><br>PM2.5: %{{y:.1f}}<extra></extra>"))
        fig_bx.update_layout(
            plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            showlegend=False, yaxis=dict(gridcolor="#f0f0f0", title="PM2.5 (µg/m³)"),
            margin=dict(t=10,b=10,l=10,r=10), height=340,
        )
        st.plotly_chart(fig_bx, use_container_width=True)

with col_cat:
    st.markdown("""
    <div class="sec-head" style="margin-top:0">
      📊
      <h3>Distribución de categorías</h3>
    </div>
    <p style="font-size:0.82rem;color:#718096;margin-bottom:10px">
      Proporción de días de cada categoría en cada estación.
      ¿Cuál es la estación más y menos contaminada de Quito?
    </p>
    """, unsafe_allow_html=True)
    if "categoria_calidad" in df_f.columns and "estacion" in df_f.columns and not df_f.empty:
        cross = pd.crosstab(df_f["estacion"],df_f["categoria_calidad"])
        cross_pct = cross.div(cross.sum(axis=1),axis=0)
        fig_c = go.Figure()
        for cat in ORDEN:
            if cat not in cross_pct.columns: continue
            fig_c.add_trace(go.Bar(
                name=cat, x=cross_pct.index.tolist(), y=cross_pct[cat].values,
                marker_color=COLORES.get(cat,"#6b7280"),
                hovertemplate=f"<b>{cat}</b><br>%{{x}}: %{{y:.1%}}<extra></extra>",
            ))
        fig_c.update_layout(
            barmode="stack", plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
            legend=dict(orientation="h",yanchor="bottom",y=1.02),
            xaxis=dict(gridcolor="#f0f0f0"),
            yaxis=dict(gridcolor="#f0f0f0",tickformat=".0%",title="Proporción"),
            margin=dict(t=40,b=10,l=10,r=10), height=340,
        )
        st.plotly_chart(fig_c, use_container_width=True)

st.divider()

# ── Correlación ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  🕸️
  <h3>¿Qué variables se relacionan entre sí?</h3>
</div>
<div class="tip-box">
  💡
  <strong>Cómo leer esta tabla:</strong>
  Valores cercanos a <strong>1.0</strong> (azul oscuro) = las dos variables suben juntas.
  Valores cercanos a <strong>-1.0</strong> (rojo) = cuando una sube, la otra baja.
  Valores cerca de <strong>0</strong> = no hay relación clara.
</div>
""", unsafe_allow_html=True)

NUMS = ["pm25","pm10","co","no2","o3","so2","temperatura","humedad","velocidad_viento","precipitacion","radiacion_solar"]
NUMS_NAMES = {"pm25":"PM2.5","pm10":"PM10","co":"CO","no2":"NO₂","o3":"O₃","so2":"SO₂",
              "temperatura":"Temp.","humedad":"Humedad","velocidad_viento":"Viento",
              "precipitacion":"Lluvia","radiacion_solar":"Radiación"}
cols_n = [c for c in NUMS if c in df_f.columns]

if len(cols_n) >= 3 and not df_f.empty:
    corr = df_f[cols_n].corr()
    labels = [NUMS_NAMES.get(c,c) for c in corr.columns]
    fig_r = go.Figure(go.Heatmap(
        z=corr.values, x=labels, y=labels,
        colorscale="RdBu", zmid=0,
        text=np.round(corr.values,2), texttemplate="%{text}",
        showscale=True,
        hovertemplate="<b>%{y} × %{x}</b><br>Correlación: %{z:.3f}<extra></extra>",
    ))
    fig_r.update_layout(
        plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
        margin=dict(t=10,b=10,l=10,r=10), height=400,
    )
    st.plotly_chart(fig_r, use_container_width=True)
    st.divider()

# ── Scatter plots ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  🔵
  <h3>Relación entre contaminación y clima</h3>
</div>
<p style="font-size:0.85rem;color:#718096;margin-bottom:8px">
  Cada punto representa un día de medición, coloreado según la categoría de calidad del aire.
  ¿Hay más contaminación cuando hace más calor? ¿La lluvia limpia el aire?
</p>
""", unsafe_allow_html=True)

def scatter_plot(x_col, y_col, x_title, y_title):
    if x_col not in df_f.columns or y_col not in df_f.columns or df_f.empty:
        return None
    sample = df_f.sample(min(500,len(df_f)),random_state=42) if len(df_f)>500 else df_f
    cats_s = sample["categoria_calidad"].fillna("N/A") if "categoria_calidad" in sample.columns else pd.Series(["N/A"]*len(sample))
    fig = go.Figure(go.Scatter(
        x=sample[x_col], y=sample[y_col], mode="markers",
        marker=dict(color=[COLORES.get(c,"#6b7280") for c in cats_s], size=6, opacity=0.75),
        text=cats_s,
        hovertemplate=f"{x_title}: %{{x:.1f}}<br>{y_title}: %{{y:.1f}}<br>Categoría: %{{text}}<extra></extra>",
    ))
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white", font_color="#4a5568",
        xaxis=dict(gridcolor="#f0f0f0",title=x_title),
        yaxis=dict(gridcolor="#f0f0f0",title=y_title),
        margin=dict(t=10,b=10,l=10,r=10), height=300,
    )
    return fig

col_s1, col_s2 = st.columns(2)
with col_s1:
    st.markdown("<p style='font-size:0.88rem;font-weight:700;color:#1a202c;margin-bottom:4px'>🌡️ Temperatura vs PM2.5</p>", unsafe_allow_html=True)
    f1 = scatter_plot("temperatura","pm25","Temperatura (°C)","PM2.5 (µg/m³)")
    if f1: st.plotly_chart(f1, use_container_width=True)

with col_s2:
    st.markdown("<p style='font-size:0.88rem;font-weight:700;color:#1a202c;margin-bottom:4px'>🌧️ Precipitación vs PM2.5</p>", unsafe_allow_html=True)
    f2 = scatter_plot("precipitacion","pm25","Precipitación (mm)","PM2.5 (µg/m³)")
    if f2: st.plotly_chart(f2, use_container_width=True)

# Leyenda de colores
if "categoria_calidad" in df_f.columns:
    st.markdown("<div style='font-size:0.78rem;color:#718096;margin-top:4px'>Colores: ", unsafe_allow_html=True)
    for cat, col in COLORES.items():
        if cat in df_f["categoria_calidad"].unique():
            st.markdown(f'<span style="display:inline-flex;align-items:center;gap:4px;margin-right:12px;color:{col}"><span style="font-size:1.1rem">●</span>{cat}</span>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# ── Tabla de datos ────────────────────────────────────────────────────────────
with st.expander(f"📋 Ver tabla de datos ({total:,} registros filtrados)", expanded=False):
    st.markdown("""
    <div class="info-box" style="margin-bottom:12px;">
      ℹ️
      Puedes descargar los datos filtrados como archivo CSV para abrirlos en Excel o Google Sheets.
    </div>
    """, unsafe_allow_html=True)
    cols_show = [c for c in ["fecha","estacion","categoria_calidad","pm25","pm10","temperatura",
                               "humedad","velocidad_viento","precipitacion"] if c in df_f.columns]
    df_show = df_f[cols_show].sort_values("fecha").reset_index(drop=True) if "fecha" in df_f.columns else df_f[cols_show]
    st.dataframe(df_show, hide_index=True, use_container_width=True, height=400)
    csv_b = df_f[cols_show].to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar datos como CSV", data=csv_b,
                       file_name="siaq_datos_filtrados.csv", mime="text/csv",
                       help="Abre el archivo en Excel o Google Sheets para análisis adicional")
