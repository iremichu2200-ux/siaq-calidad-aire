import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Explorador",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0f172a,#1e293b); }
[data-testid="stMetric"] {
    background: #1e293b; border-radius: 10px;
    padding: 16px; border: 1px solid #334155;
}
[data-testid="stMetricValue"] { color: #10B981 !important; font-size: 1.8rem !important; }
[data-testid="stMetricLabel"] { color: #94a3b8 !important; }
</style>
""", unsafe_allow_html=True)

COLORES_CAT = {
    "Buena": "#10B981", "Moderada": "#F59E0B",
    "Mala": "#F97316",  "Muy mala": "#EF4444", "Peligrosa": "#9333EA",
}
ORDEN_CATS = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]

# ── Cargar datos ──────────────────────────────────────────────────────────────
@st.cache_data
def cargar_dataset():
    path = ROOT / "data" / "processed" / "dataset_modelo.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df

@st.cache_data
def cargar_predicciones():
    path = ROOT / "data" / "processed" / "predicciones_generadas.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df

df   = cargar_dataset()
pred = cargar_predicciones()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🗺️ Explorador del dataset")
st.caption(
    "Explora el dataset de mediciones históricas de calidad del aire en Quito (2021–2023). "
    "Filtra por estación, categoría y período para analizar tendencias."
)

if df.empty:
    st.error("❌ Dataset no encontrado. Ejecuta los Pasos 02 y 03 en el Pipeline.")
    st.stop()

# ── Filtros laterales ─────────────────────────────────────────────────────────
st.sidebar.markdown("### 🔍 Filtros")

estaciones_disp = sorted(df["estacion"].dropna().unique()) if "estacion" in df.columns else []
estaciones_sel = st.sidebar.multiselect(
    "Estaciones", estaciones_disp, default=estaciones_disp,
    help="Selecciona una o más estaciones de monitoreo"
)

cats_disp = [c for c in ORDEN_CATS if c in df.get("categoria_calidad", pd.Series()).unique()]
if not cats_disp and "categoria_calidad" in df.columns:
    cats_disp = sorted(df["categoria_calidad"].dropna().unique())
cats_sel = st.sidebar.multiselect(
    "Categorías de calidad", cats_disp if cats_disp else ORDEN_CATS,
    default=cats_disp if cats_disp else ORDEN_CATS,
)

if "fecha" in df.columns and df["fecha"].notna().any():
    fecha_min = df["fecha"].min().date()
    fecha_max = df["fecha"].max().date()
    fecha_rango = st.sidebar.date_input(
        "Rango de fechas",
        value=(fecha_min, fecha_max),
        min_value=fecha_min, max_value=fecha_max,
    )
else:
    fecha_rango = None

st.sidebar.divider()
st.sidebar.caption("SIAQ · Dataset REMMAQ simulado · Quito 2021–2023")

# Aplicar filtros
df_f = df.copy()
if estaciones_sel and "estacion" in df_f.columns:
    df_f = df_f[df_f["estacion"].isin(estaciones_sel)]
if cats_sel and "categoria_calidad" in df_f.columns:
    df_f = df_f[df_f["categoria_calidad"].isin(cats_sel)]
if fecha_rango and len(fecha_rango) == 2 and "fecha" in df_f.columns:
    df_f = df_f[
        (df_f["fecha"].dt.date >= fecha_rango[0]) &
        (df_f["fecha"].dt.date <= fecha_rango[1])
    ]

# ── Métricas del subset ───────────────────────────────────────────────────────
total = len(df_f)
pm25_media = df_f["pm25"].mean() if "pm25" in df_f.columns else 0
temp_media = df_f["temperatura"].mean() if "temperatura" in df_f.columns else 0
hum_media  = df_f["humedad"].mean() if "humedad" in df_f.columns else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros filtrados", f"{total:,}", f"de {len(df):,} total")
c2.metric("PM2.5 media",  f"{pm25_media:.1f} µg/m³")
c3.metric("Temperatura media", f"{temp_media:.1f} °C")
c4.metric("Humedad media", f"{hum_media:.1f} %")

st.divider()

# ── Distribución temporal de categorías ──────────────────────────────────────
if "fecha" in df_f.columns and "categoria_calidad" in df_f.columns and not df_f.empty:
    st.markdown("### 📅 Evolución temporal de la calidad del aire")

    df_mes = (
        df_f.assign(mes_anio=df_f["fecha"].dt.to_period("M").astype(str))
        .groupby(["mes_anio", "categoria_calidad"])
        .size()
        .reset_index(name="count")
    )

    fig_time = go.Figure()
    for cat in ORDEN_CATS:
        sub = df_mes[df_mes["categoria_calidad"] == cat]
        if sub.empty:
            continue
        fig_time.add_trace(go.Bar(
            x=sub["mes_anio"], y=sub["count"],
            name=cat, marker_color=COLORES_CAT.get(cat, "#6B7280"),
            hovertemplate=f"<b>{cat}</b><br>%{{x}}<br>%{{y}} registros<extra></extra>",
        ))

    fig_time.update_layout(
        barmode="stack",
        plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
        font_color="#94a3b8", legend_font_color="#94a3b8",
        xaxis=dict(gridcolor="#1e293b", title="Mes"),
        yaxis=dict(gridcolor="#1e293b", title="Registros"),
        margin=dict(t=20, b=20, l=20, r=20), height=320,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_time, use_container_width=True)
    st.divider()

# ── PM2.5 por estación ────────────────────────────────────────────────────────
col_box, col_cat = st.columns(2)

with col_box:
    st.markdown("### 🏭 PM2.5 por estación")
    if "pm25" in df_f.columns and "estacion" in df_f.columns and not df_f.empty:
        est_order = df_f.groupby("estacion")["pm25"].median().sort_values(ascending=False).index.tolist()
        fig_box = go.Figure()
        for est in est_order:
            vals = df_f[df_f["estacion"] == est]["pm25"].dropna()
            fig_box.add_trace(go.Box(
                y=vals, name=est, boxpoints="outliers",
                marker_color="#10B981", line_color="#10B981",
                hovertemplate=f"<b>{est}</b><br>PM2.5: %{{y:.2f}}<extra></extra>",
            ))
        fig_box.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8", showlegend=False,
            yaxis=dict(gridcolor="#1e293b", title="PM2.5 (µg/m³)"),
            margin=dict(t=20, b=20, l=20, r=20), height=340,
        )
        st.plotly_chart(fig_box, use_container_width=True)

with col_cat:
    st.markdown("### 🎨 Categorías por estación")
    if "categoria_calidad" in df_f.columns and "estacion" in df_f.columns and not df_f.empty:
        cross = pd.crosstab(df_f["estacion"], df_f["categoria_calidad"])
        cross_pct = cross.div(cross.sum(axis=1), axis=0)

        fig_cat = go.Figure()
        for cat in ORDEN_CATS:
            if cat not in cross_pct.columns:
                continue
            fig_cat.add_trace(go.Bar(
                name=cat,
                x=cross_pct.index.tolist(),
                y=cross_pct[cat].values,
                marker_color=COLORES_CAT.get(cat, "#6B7280"),
                hovertemplate=f"<b>{cat}</b><br>%{{x}}: %{{y:.1%}}<extra></extra>",
            ))
        fig_cat.update_layout(
            barmode="stack",
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8", legend_font_color="#94a3b8",
            xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b", tickformat=".0%", title="Proporción"),
            margin=dict(t=20, b=20, l=20, r=20), height=340,
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_cat, use_container_width=True)

st.divider()

# ── Correlación de variables ──────────────────────────────────────────────────
st.markdown("### 🔗 Correlación entre variables")

NUMERICAS = ["pm25","pm10","co","no2","o3","so2","temperatura","humedad","velocidad_viento","precipitacion","radiacion_solar"]
cols_disp = [c for c in NUMERICAS if c in df_f.columns]

if len(cols_disp) >= 3 and not df_f.empty:
    corr = df_f[cols_disp].corr()
    fig_corr = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdBu",
        zmid=0,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        hovertemplate="<b>%{y} × %{x}</b><br>r = %{z:.3f}<extra></extra>",
        showscale=True,
    ))
    fig_corr.update_layout(
        plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
        font_color="#94a3b8",
        margin=dict(t=20, b=20, l=20, r=20), height=420,
    )
    st.plotly_chart(fig_corr, use_container_width=True)

st.divider()

# ── Scatter PM2.5 vs temperatura ─────────────────────────────────────────────
col_sc1, col_sc2 = st.columns(2)

with col_sc1:
    st.markdown("### 🌡️ PM2.5 vs Temperatura")
    if "pm25" in df_f.columns and "temperatura" in df_f.columns and not df_f.empty:
        sample = df_f.sample(min(500, len(df_f)), random_state=42) if len(df_f) > 500 else df_f
        colors_sc = sample["categoria_calidad"].map(COLORES_CAT).fillna("#6B7280") if "categoria_calidad" in sample.columns else "#10B981"
        cats_sc   = sample["categoria_calidad"].fillna("N/A") if "categoria_calidad" in sample.columns else "N/A"

        fig_sc = go.Figure(go.Scatter(
            x=sample["temperatura"], y=sample["pm25"],
            mode="markers",
            marker=dict(color=list(colors_sc), size=5, opacity=0.7),
            text=cats_sc,
            hovertemplate="Temp: %{x:.1f}°C<br>PM2.5: %{y:.2f}<br>Cat: %{text}<extra></extra>",
        ))
        fig_sc.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8",
            xaxis=dict(gridcolor="#1e293b", title="Temperatura (°C)"),
            yaxis=dict(gridcolor="#1e293b", title="PM2.5 (µg/m³)"),
            margin=dict(t=20, b=20, l=20, r=20), height=320,
        )
        st.plotly_chart(fig_sc, use_container_width=True)

with col_sc2:
    st.markdown("### 💧 PM2.5 vs Humedad")
    if "pm25" in df_f.columns and "humedad" in df_f.columns and not df_f.empty:
        sample = df_f.sample(min(500, len(df_f)), random_state=42) if len(df_f) > 500 else df_f
        colors_sc = sample["categoria_calidad"].map(COLORES_CAT).fillna("#6B7280") if "categoria_calidad" in sample.columns else "#10B981"
        cats_sc   = sample["categoria_calidad"].fillna("N/A") if "categoria_calidad" in sample.columns else "N/A"

        fig_h2 = go.Figure(go.Scatter(
            x=sample["humedad"], y=sample["pm25"],
            mode="markers",
            marker=dict(color=list(colors_sc), size=5, opacity=0.7),
            text=cats_sc,
            hovertemplate="Humedad: %{x:.1f}%<br>PM2.5: %{y:.2f}<br>Cat: %{text}<extra></extra>",
        ))
        fig_h2.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8",
            xaxis=dict(gridcolor="#1e293b", title="Humedad (%)"),
            yaxis=dict(gridcolor="#1e293b", title="PM2.5 (µg/m³)"),
            margin=dict(t=20, b=20, l=20, r=20), height=320,
        )
        st.plotly_chart(fig_h2, use_container_width=True)

st.divider()

# ── Tabla de datos ────────────────────────────────────────────────────────────
with st.expander(f"📋 Tabla de datos ({total:,} registros filtrados)", expanded=False):
    cols_show = [c for c in ["fecha", "estacion", "categoria_calidad", "pm25", "pm10", "temperatura",
                              "humedad", "velocidad_viento", "precipitacion"] if c in df_f.columns]
    st.dataframe(
        df_f[cols_show].sort_values("fecha").reset_index(drop=True) if "fecha" in df_f.columns else df_f[cols_show],
        hide_index=True,
        use_container_width=True,
        height=400,
    )
    csv_bytes = df_f[cols_show].to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Descargar CSV filtrado",
        data=csv_bytes,
        file_name="siaq_datos_filtrados.csv",
        mime="text/csv",
    )
