from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.styles import CATEGORY_COLORS, apply_theme, box, category_pill, hero, section, sidebar_brand


ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Explorador de Datos",
    page_icon="▦",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
sidebar_brand("Explorador de datos históricos")

ORDEN = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]


@st.cache_data
def cargar_dataset() -> pd.DataFrame:
    """Carga el dataset procesado y convierte la fecha cuando está disponible."""
    path = ROOT / "data" / "processed" / "dataset_modelo.csv"
    if not path.exists():
        return pd.DataFrame()

    df = pd.read_csv(path)
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df


def filtrar_dataset(df: pd.DataFrame, estaciones: list, categorias: list, rango_fecha) -> pd.DataFrame:
    """Aplica los filtros seleccionados por el usuario en la barra lateral."""
    filtrado = df.copy()
    if estaciones and "estacion" in filtrado.columns:
        filtrado = filtrado[filtrado["estacion"].isin(estaciones)]
    if categorias and "categoria_calidad" in filtrado.columns:
        filtrado = filtrado[filtrado["categoria_calidad"].isin(categorias)]
    if rango_fecha and len(rango_fecha) == 2 and "fecha" in filtrado.columns:
        inicio, fin = rango_fecha
        filtrado = filtrado[(filtrado["fecha"].dt.date >= inicio) & (filtrado["fecha"].dt.date <= fin)]
    return filtrado


df = cargar_dataset()

hero(
    "Explorador de datos históricos",
    """
    Filtra las mediciones por estación, fecha y categoría para analizar patrones de
    contaminación y su relación con variables meteorológicas en Quito.
    """,
    "Análisis interactivo",
)

if df.empty:
    st.error("Dataset procesado no encontrado. Ejecuta los pasos de recolección y limpieza.")
    st.stop()

with st.sidebar:
    st.markdown("### Filtros")
    estaciones_disponibles = sorted(df["estacion"].dropna().unique()) if "estacion" in df.columns else []
    estaciones_sel = st.multiselect("Estaciones", estaciones_disponibles, default=estaciones_disponibles)

    categorias_disponibles = []
    if "categoria_calidad" in df.columns:
        categorias_disponibles = [cat for cat in ORDEN if cat in df["categoria_calidad"].dropna().unique()]
        if not categorias_disponibles:
            categorias_disponibles = sorted(df["categoria_calidad"].dropna().unique())
    categorias_sel = st.multiselect("Categorías", categorias_disponibles, default=categorias_disponibles)

    if "fecha" in df.columns and df["fecha"].notna().any():
        fecha_min = df["fecha"].min().date()
        fecha_max = df["fecha"].max().date()
        rango_sel = st.date_input("Rango de fechas", value=(fecha_min, fecha_max), min_value=fecha_min, max_value=fecha_max)
    else:
        rango_sel = None

    st.divider()
    st.caption("Los filtros se aplican a métricas, gráficos y tabla descargable.")

df_f = filtrar_dataset(df, estaciones_sel, categorias_sel, rango_sel)

box(
    "info",
    f"""
    <strong>Dataset activo:</strong> {len(df_f):,} registros filtrados de {len(df):,}.
    Usa los filtros laterales para comparar estaciones, periodos y categorías.
    """,
)

section("Resumen del subconjunto", "1")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Registros", f"{len(df_f):,}", f"de {len(df):,}")
m2.metric("PM2.5 promedio", f"{df_f['pm25'].mean():.1f} µg/m³" if "pm25" in df_f.columns and not df_f.empty else "N/D")
m3.metric("Temperatura promedio", f"{df_f['temperatura'].mean():.1f} °C" if "temperatura" in df_f.columns and not df_f.empty else "N/D")
m4.metric("Humedad promedio", f"{df_f['humedad'].mean():.1f}%" if "humedad" in df_f.columns and not df_f.empty else "N/D")

if "categoria_calidad" in df_f.columns and not df_f.empty:
    total = len(df_f)
    pills = []
    for cat, count in df_f["categoria_calidad"].value_counts().items():
        pills.append(category_pill(str(cat), int(count), count / total * 100))
    st.markdown("".join(pills), unsafe_allow_html=True)

if "fecha" in df_f.columns and "categoria_calidad" in df_f.columns and not df_f.empty:
    section("Evolución temporal", "2")
    df_mes = (
        df_f.assign(mes_anio=df_f["fecha"].dt.to_period("M").astype(str))
        .groupby(["mes_anio", "categoria_calidad"])
        .size()
        .reset_index(name="registros")
    )
    fig_t = px.bar(
        df_mes,
        x="mes_anio",
        y="registros",
        color="categoria_calidad",
        color_discrete_map=CATEGORY_COLORS,
        category_orders={"categoria_calidad": ORDEN},
        labels={"mes_anio": "Mes", "registros": "Registros", "categoria_calidad": "Categoría"},
        title="Registros mensuales por categoría",
    )
    fig_t.update_layout(
        barmode="stack",
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#344054",
        height=360,
        margin=dict(t=50, b=20, l=20, r=20),
        legend=dict(orientation="h", y=1.12),
    )
    st.plotly_chart(fig_t, width='stretch')

section("Comparación por estación", "3")
col_pm, col_cat = st.columns(2)

with col_pm:
    if {"pm25", "estacion"}.issubset(df_f.columns) and not df_f.empty:
        orden_est = df_f.groupby("estacion")["pm25"].median().sort_values(ascending=False).index.tolist()
        fig_pm = px.box(
            df_f,
            x="estacion",
            y="pm25",
            category_orders={"estacion": orden_est},
            points="outliers",
            labels={"estacion": "Estación", "pm25": "PM2.5 (µg/m³)"},
            title="Distribución de PM2.5 por estación",
        )
        fig_pm.update_traces(marker_color="#910048", line_color="#910048")
        fig_pm.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            height=360,
            showlegend=False,
            margin=dict(t=50, b=20, l=20, r=20),
        )
        st.plotly_chart(fig_pm, width='stretch')

with col_cat:
    if {"categoria_calidad", "estacion"}.issubset(df_f.columns) and not df_f.empty:
        tabla = pd.crosstab(df_f["estacion"], df_f["categoria_calidad"])
        tabla_pct = tabla.div(tabla.sum(axis=1), axis=0).reset_index()
        tabla_larga = tabla_pct.melt(id_vars="estacion", var_name="categoria_calidad", value_name="proporcion")
        fig_cat = px.bar(
            tabla_larga,
            x="estacion",
            y="proporcion",
            color="categoria_calidad",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"categoria_calidad": ORDEN},
            labels={"estacion": "Estación", "proporcion": "Proporción", "categoria_calidad": "Categoría"},
            title="Proporción de categorías por estación",
        )
        fig_cat.update_layout(
            barmode="stack",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            height=360,
            margin=dict(t=50, b=20, l=20, r=20),
            yaxis=dict(tickformat=".0%"),
            legend=dict(orientation="h", y=1.12),
        )
        st.plotly_chart(fig_cat, width='stretch')

section("Relación entre variables", "4")
numeric_cols = [
    "pm25",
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
]
available_numeric = [col for col in numeric_cols if col in df_f.columns]

if len(available_numeric) >= 3 and not df_f.empty:
    corr = df_f[available_numeric].corr()
    fig_corr = go.Figure(
        go.Heatmap(
            z=corr.values,
            x=corr.columns.tolist(),
            y=corr.index.tolist(),
            zmid=0,
            colorscale="RdBu",
            text=np.round(corr.values, 2),
            texttemplate="%{text}",
            hovertemplate="<b>%{y} × %{x}</b><br>Correlación: %{z:.3f}<extra></extra>",
        )
    )
    fig_corr.update_layout(
        title="Matriz de correlación",
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#344054",
        height=430,
        margin=dict(t=50, b=20, l=20, r=20),
    )
    st.plotly_chart(fig_corr, width='stretch')

scatter_cols = st.columns(2)
with scatter_cols[0]:
    if {"temperatura", "pm25"}.issubset(df_f.columns) and not df_f.empty:
        sample = df_f.sample(min(600, len(df_f)), random_state=42)
        fig_temp = px.scatter(
            sample,
            x="temperatura",
            y="pm25",
            color="categoria_calidad" if "categoria_calidad" in sample.columns else None,
            color_discrete_map=CATEGORY_COLORS,
            labels={"temperatura": "Temperatura (°C)", "pm25": "PM2.5 (µg/m³)"},
            title="Temperatura vs PM2.5",
        )
        fig_temp.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#344054", height=330)
        st.plotly_chart(fig_temp, width='stretch')

with scatter_cols[1]:
    if {"precipitacion", "pm25"}.issubset(df_f.columns) and not df_f.empty:
        sample = df_f.sample(min(600, len(df_f)), random_state=42)
        fig_lluvia = px.scatter(
            sample,
            x="precipitacion",
            y="pm25",
            color="categoria_calidad" if "categoria_calidad" in sample.columns else None,
            color_discrete_map=CATEGORY_COLORS,
            labels={"precipitacion": "Precipitación (mm)", "pm25": "PM2.5 (µg/m³)"},
            title="Precipitación vs PM2.5",
        )
        fig_lluvia.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#344054", height=330)
        st.plotly_chart(fig_lluvia, width='stretch')

section("Tabla y descarga", "5")
with st.expander(f"Ver registros filtrados ({len(df_f):,})", expanded=False):
    columnas = [
        col
        for col in [
            "fecha",
            "estacion",
            "categoria_calidad",
            "pm25",
            "pm10",
            "co",
            "no2",
            "o3",
            "so2",
            "temperatura",
            "humedad",
            "velocidad_viento",
            "precipitacion",
        ]
        if col in df_f.columns
    ]
    df_tabla = df_f[columnas].sort_values("fecha") if "fecha" in columnas else df_f[columnas]
    st.dataframe(df_tabla, hide_index=True, width='stretch', height=420)
    csv = df_tabla.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar CSV filtrado",
        data=csv,
        file_name="siaq_datos_filtrados.csv",
        mime="text/csv",
        width='stretch',
    )
