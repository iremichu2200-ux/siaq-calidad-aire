import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.styles import CATEGORY_COLORS, apply_theme, box, hero, section, sidebar_brand


ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Resultados del Modelo",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
sidebar_brand("Resultados del modelo")

ORDEN = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]


@st.cache_data
def cargar_datos():
    """Carga metadata, predicciones y artefacto del modelo para análisis visual."""
    metadata_path = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    pred_path = ROOT / "data" / "processed" / "predicciones_generadas.csv"
    model_path = ROOT / "models" / "modelo_calidad_aire.pkl"

    metadata = {}
    predicciones = pd.DataFrame()
    modelo = None

    if metadata_path.exists():
        with open(metadata_path, encoding="utf-8") as file:
            metadata = json.load(file)
    if pred_path.exists():
        predicciones = pd.read_csv(pred_path)
    if model_path.exists():
        artefacto = joblib.load(model_path)
        modelo = artefacto.get("modelo")

    return metadata, predicciones, modelo


metadata, df_pred, modelo = cargar_datos()

hero(
    "Resultados del modelo de IA",
    """
    Consulta el desempeño del modelo seleccionado, la distribución de categorías,
    la confianza de las predicciones y los patrones más importantes del dataset.
    """,
    "Evaluación y trazabilidad",
)

if not metadata:
    st.warning("Metadata del modelo no encontrada. Ejecuta primero el paso de entrenamiento.")
    st.stop()

section("Métricas principales", "1")
cols = st.columns(5)
cols[0].metric("Accuracy", f"{metadata.get('accuracy', 0):.2%}")
cols[1].metric("F1 macro", f"{metadata.get('f1_macro', 0):.4f}")
cols[2].metric("Precisión macro", f"{metadata.get('precision_macro', 0):.4f}")
cols[3].metric("Recall macro", f"{metadata.get('recall_macro', 0):.4f}")
cols[4].metric("Datos de prueba", f"{metadata.get('total_registros_test', 0):,}")

box(
    "info",
    f"""
    <strong>Modelo seleccionado:</strong> {metadata.get("nombre_modelo", "N/D")}.
    El criterio de selección registrado fue <strong>{metadata.get("criterio_seleccion", "N/D")}</strong>.
    """,
)

section("Distribución de categorías", "2")
col_real, col_pred = st.columns(2)

with col_real:
    dist = metadata.get("distribucion_clases", {})
    if dist:
        cats = [cat for cat in ORDEN if cat in dist]
        values = [dist[cat] for cat in cats]
        fig = go.Figure(
            go.Bar(
                x=cats,
                y=values,
                text=values,
                textposition="outside",
                marker_color=[CATEGORY_COLORS.get(cat, "#64748b") for cat in cats],
                hovertemplate="<b>%{x}</b><br>%{y} registros<extra></extra>",
            )
        )
        fig.update_layout(
            title="Categorías reales del dataset",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            showlegend=False,
            height=330,
            margin=dict(t=45, b=20, l=20, r=20),
        )
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No hay distribución de clases en la metadata.")

with col_pred:
    if not df_pred.empty and "categoria_predicha" in df_pred.columns:
        conteo = df_pred["categoria_predicha"].value_counts()
        cats = [cat for cat in ORDEN if cat in conteo.index]
        values = [conteo[cat] for cat in cats]
        fig = go.Figure(
            go.Pie(
                labels=cats,
                values=values,
                hole=0.48,
                marker=dict(colors=[CATEGORY_COLORS.get(cat, "#64748b") for cat in cats]),
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>%{value} predicciones<extra></extra>",
            )
        )
        fig.update_layout(
            title="Predicciones generadas",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            showlegend=False,
            height=330,
            margin=dict(t=45, b=20, l=20, r=20),
        )
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("Ejecuta el paso de predicciones para ver esta distribución.")

if not df_pred.empty and {"categoria_real", "categoria_predicha"}.issubset(df_pred.columns):
    section("Aciertos y errores", "3")
    box(
        "tip",
        """
        En la matriz de confusión, la diagonal representa aciertos. Las celdas fuera
        de la diagonal muestran confusiones entre categorías.
        """,
    )
    cats_cm = [cat for cat in ORDEN if cat in set(df_pred["categoria_real"]).union(df_pred["categoria_predicha"])]
    matriz = pd.crosstab(df_pred["categoria_real"], df_pred["categoria_predicha"])
    matriz = matriz.reindex(index=cats_cm, columns=cats_cm, fill_value=0)

    col_cm, col_acc = st.columns([1.6, 1])
    with col_cm:
        fig_cm = go.Figure(
            go.Heatmap(
                z=matriz.values,
                x=matriz.columns.tolist(),
                y=matriz.index.tolist(),
                colorscale=[[0, "#f8fafc"], [0.4, "#93c5fd"], [1, "#002d72"]],
                text=matriz.values,
                texttemplate="%{text}",
                hovertemplate="Real: <b>%{y}</b><br>Predicha: <b>%{x}</b><br>Casos: %{z}<extra></extra>",
            )
        )
        fig_cm.update_layout(
            title="Matriz de confusión",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            height=400,
            margin=dict(t=45, b=20, l=20, r=20),
        )
        st.plotly_chart(fig_cm, width='stretch')

    with col_acc:
        filas = []
        for cat in cats_cm:
            subset = df_pred[df_pred["categoria_real"] == cat]
            accuracy = float((subset["categoria_predicha"] == cat).mean()) if len(subset) else 0.0
            filas.append({"Categoría": cat, "Casos": len(subset), "Acierto": accuracy})
        st.dataframe(
            pd.DataFrame(filas).style.format({"Acierto": "{:.1%}"}),
            hide_index=True,
            width='stretch',
        )

if not df_pred.empty and "confianza_prediccion" in df_pred.columns:
    section("Confianza del modelo", "4")
    c_hist, c_box = st.columns(2)
    with c_hist:
        fig_hist = px.histogram(
            df_pred,
            x="confianza_prediccion",
            nbins=35,
            color_discrete_sequence=["#910048"],
            labels={"confianza_prediccion": "Confianza"},
            title="Distribución de confianza",
        )
        fig_hist.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            height=330,
            showlegend=False,
            margin=dict(t=45, b=20, l=20, r=20),
            xaxis=dict(tickformat=".0%"),
        )
        st.plotly_chart(fig_hist, width='stretch')
    with c_box:
        fig_box = px.box(
            df_pred,
            x="categoria_predicha",
            y="confianza_prediccion",
            category_orders={"categoria_predicha": ORDEN},
            color="categoria_predicha",
            color_discrete_map=CATEGORY_COLORS,
            labels={"categoria_predicha": "Categoría", "confianza_prediccion": "Confianza"},
            title="Confianza por categoría",
        )
        fig_box.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#344054",
            height=330,
            showlegend=False,
            margin=dict(t=45, b=20, l=20, r=20),
            yaxis=dict(tickformat=".0%"),
        )
        st.plotly_chart(fig_box, width='stretch')

if not df_pred.empty and "estacion" in df_pred.columns and {"categoria_real", "categoria_predicha"}.issubset(df_pred.columns):
    section("Precisión por estación", "5")
    estaciones = (
        df_pred.assign(acierto=df_pred["categoria_real"] == df_pred["categoria_predicha"])
        .groupby("estacion")
        .agg(total=("acierto", "count"), aciertos=("acierto", "sum"))
        .assign(precision=lambda data: data["aciertos"] / data["total"])
        .reset_index()
        .sort_values("precision", ascending=False)
    )
    fig_est = go.Figure(
        go.Bar(
            x=estaciones["estacion"],
            y=estaciones["precision"],
            text=[f"{v:.1%}" for v in estaciones["precision"]],
            textposition="outside",
            marker_color="#002d72",
        )
    )
    fig_est.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#344054",
        height=330,
        margin=dict(t=20, b=20, l=20, r=20),
        yaxis=dict(tickformat=".0%", range=[0, 1.1]),
    )
    st.plotly_chart(fig_est, width='stretch')
    st.dataframe(estaciones.style.format({"precision": "{:.2%}"}), hide_index=True, width='stretch')

if modelo is not None and hasattr(modelo, "named_steps"):
    section("Importancia de variables", "6")
    try:
        clasificador = next((step for step in modelo.named_steps.values() if hasattr(step, "coef_")), None)
        if clasificador is not None:
            features = metadata.get("variables_utilizadas", [])
            importancia = np.abs(clasificador.coef_).mean(axis=0)
            df_imp = pd.DataFrame({"Variable": features, "Importancia": importancia}).sort_values("Importancia")
            fig_imp = go.Figure(
                go.Bar(
                    x=df_imp["Importancia"],
                    y=df_imp["Variable"],
                    orientation="h",
                    marker_color="#910048",
                )
            )
            fig_imp.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                font_color="#344054",
                height=390,
                margin=dict(t=20, b=20, l=20, r=20),
            )
            st.plotly_chart(fig_imp, width='stretch')
        else:
            st.caption("El modelo activo no expone coeficientes para calcular importancia lineal.")
    except Exception:
        st.caption("No se pudo calcular la importancia de variables para este modelo.")
