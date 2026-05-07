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
    page_title="SIAQ · Resultados",
    page_icon="📊",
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
[data-testid="stMetricDelta"] { color: #6EE7B7 !important; }
</style>
""", unsafe_allow_html=True)

# ── Cargar datos ──────────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    meta_path = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    pred_path = ROOT / "data" / "processed" / "predicciones_generadas.csv"
    pkl_path  = ROOT / "models" / "modelo_calidad_aire.pkl"

    info = {}
    if meta_path.exists():
        with open(meta_path, encoding="utf-8") as f:
            info = json.load(f)

    df_pred = pd.DataFrame()
    if pred_path.exists():
        df_pred = pd.read_csv(pred_path)

    modelo = None
    if pkl_path.exists():
        arte = joblib.load(pkl_path)
        modelo = arte.get("modelo")

    return info, df_pred, modelo

info, df_pred, modelo = cargar_datos()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 📊 Resultados del modelo")
st.caption(
    "Métricas de desempeño, distribución de predicciones y análisis del modelo "
    "de Regresión Logística entrenado con datos REMMAQ Quito 2021–2023."
)

if not info:
    st.warning("⚠️ Metadata del modelo no encontrada. Ejecuta el Paso 06 en Pipeline.")
    st.stop()

# ── Métricas principales ──────────────────────────────────────────────────────
st.markdown("### 🎯 Métricas de desempeño")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Accuracy",       f"{info.get('accuracy', 0):.4f}",       "Test set (20%)")
c2.metric("F1-Score Macro", f"{info.get('f1_macro', 0):.4f}",       "Promedio clases")
c3.metric("Precision Macro",f"{info.get('precision_macro', 0):.4f}","Macro avg")
c4.metric("Recall Macro",   f"{info.get('recall_macro', 0):.4f}",   "Macro avg")
c5.metric("Registros train",f"{info.get('total_registros_train', 0):,}", "80% del dataset")

st.divider()

# ── Distribución de clases y predicciones ────────────────────────────────────
col_dist, col_pred = st.columns(2)

with col_dist:
    st.markdown("### 📊 Distribución de clases en el dataset")
    dist = info.get("distribucion_clases", {})
    orden = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]
    colores = ["#10B981", "#F59E0B", "#F97316", "#EF4444", "#9333EA"]

    cats   = [c for c in orden if c in dist]
    counts = [dist[c] for c in cats]
    cols_f = [colores[orden.index(c)] for c in cats]

    fig_dist = go.Figure(go.Bar(
        x=cats, y=counts, marker_color=cols_f,
        text=counts, textposition="outside",
        hovertemplate="<b>%{x}</b><br>%{y} registros<extra></extra>",
    ))
    fig_dist.update_layout(
        plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
        font_color="#94a3b8", showlegend=False,
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b"),
        margin=dict(t=20, b=20, l=20, r=20),
        height=300,
    )
    st.plotly_chart(fig_dist, use_container_width=True)

with col_pred:
    st.markdown("### 🔮 Predicciones generadas (910)")
    if not df_pred.empty and "categoria_predicha" in df_pred.columns:
        vc = df_pred["categoria_predicha"].value_counts()
        cats_p  = [c for c in orden if c in vc.index]
        counts_p = [vc[c] for c in cats_p]
        cols_p  = [colores[orden.index(c)] for c in cats_p]

        fig_pie = go.Figure(go.Pie(
            labels=cats_p, values=counts_p,
            marker=dict(colors=cols_p),
            hole=0.45,
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>%{value} predicciones<br>%{percent}<extra></extra>",
        ))
        fig_pie.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8", showlegend=False,
            margin=dict(t=20, b=20, l=20, r=20),
            height=300,
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("Ejecuta el Paso 07 en Pipeline para generar predicciones.")

st.divider()

# ── Predicciones vs Real ──────────────────────────────────────────────────────
if not df_pred.empty and {"categoria_real", "categoria_predicha"}.issubset(df_pred.columns):
    st.markdown("### ✅ Predicción vs. Categoría real")

    col_cm, col_acc = st.columns([2, 1])

    with col_cm:
        cats_cm = [c for c in orden if c in df_pred["categoria_real"].unique()]
        confusion = pd.crosstab(
            df_pred["categoria_real"],
            df_pred["categoria_predicha"],
            rownames=["Real"], colnames=["Predicha"],
        ).reindex(index=cats_cm, columns=cats_cm, fill_value=0)

        fig_cm = go.Figure(go.Heatmap(
            z=confusion.values,
            x=confusion.columns.tolist(),
            y=confusion.index.tolist(),
            colorscale=[[0, "#0f172a"], [0.5, "#1e40af"], [1, "#10B981"]],
            text=confusion.values,
            texttemplate="%{text}",
            showscale=True,
            hovertemplate="Real: %{y}<br>Predicha: %{x}<br>Casos: %{z}<extra></extra>",
        ))
        fig_cm.update_layout(
            title="Matriz de confusión",
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8",
            margin=dict(t=40, b=20, l=20, r=20),
            height=360,
            xaxis_title="Categoría predicha",
            yaxis_title="Categoría real",
        )
        st.plotly_chart(fig_cm, use_container_width=True)

    with col_acc:
        st.markdown("**Aciertos por categoría**")
        for cat in cats_cm:
            sub = df_pred[df_pred["categoria_real"] == cat]
            acc = (sub["categoria_predicha"] == cat).mean() if len(sub) else 0
            color = colores[orden.index(cat)] if cat in orden else "#6B7280"
            st.markdown(
                f'<div style="margin:8px 0">'
                f'<div style="font-size:12px;color:#94a3b8;margin-bottom:3px">{cat} '
                f'({len(sub)} casos)</div>'
                f'<div style="background:#1e293b;border-radius:6px;height:14px;overflow:hidden;">'
                f'<div style="background:{color};width:{acc*100:.0f}%;height:14px;border-radius:6px;"></div>'
                f'</div>'
                f'<div style="font-size:11px;color:{color};text-align:right">{acc:.1%}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.divider()

# ── Confianza de predicciones ─────────────────────────────────────────────────
if not df_pred.empty and "confianza_prediccion" in df_pred.columns:
    st.markdown("### 🎲 Distribución de confianza del modelo")

    col_hist, col_box = st.columns(2)

    with col_hist:
        fig_h = px.histogram(
            df_pred, x="confianza_prediccion", nbins=40,
            color_discrete_sequence=["#10B981"],
            labels={"confianza_prediccion": "Confianza"},
            title="Histograma de confianza",
        )
        fig_h.update_layout(
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8", showlegend=False,
            margin=dict(t=40, b=20, l=20, r=20), height=280,
            xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b"),
        )
        st.plotly_chart(fig_h, use_container_width=True)

    with col_box:
        cats_box = [c for c in orden if c in df_pred["categoria_predicha"].unique()]
        cols_box  = [colores[orden.index(c)] for c in cats_box]

        fig_b = go.Figure()
        for cat, col_c in zip(cats_box, cols_box):
            sub = df_pred[df_pred["categoria_predicha"] == cat]["confianza_prediccion"]
            fig_b.add_trace(go.Box(
                y=sub, name=cat, marker_color=col_c,
                boxpoints="outliers", line_width=1.5,
            ))
        fig_b.update_layout(
            title="Confianza por categoría",
            plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
            font_color="#94a3b8", showlegend=False,
            margin=dict(t=40, b=20, l=20, r=20), height=280,
            yaxis=dict(gridcolor="#1e293b"),
        )
        st.plotly_chart(fig_b, use_container_width=True)

    st.divider()

# ── Desempeño por estación ────────────────────────────────────────────────────
if not df_pred.empty and "estacion" in df_pred.columns:
    st.markdown("### 🏙️ Desempeño por estación")

    est_stats = (
        df_pred.assign(acierto=df_pred["categoria_real"] == df_pred["categoria_predicha"])
        .groupby("estacion")
        .agg(
            total=("acierto", "count"),
            aciertos=("acierto", "sum"),
            confianza_media=("confianza_prediccion", "mean"),
        )
        .assign(accuracy=lambda d: d["aciertos"] / d["total"])
        .reset_index()
        .sort_values("accuracy", ascending=False)
    )

    fig_est = go.Figure(go.Bar(
        x=est_stats["estacion"],
        y=est_stats["accuracy"],
        marker_color=[
            "#10B981" if a >= 0.9 else "#F59E0B" if a >= 0.7 else "#EF4444"
            for a in est_stats["accuracy"]
        ],
        text=[f"{a:.1%}" for a in est_stats["accuracy"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Accuracy: %{y:.2%}<extra></extra>",
    ))
    fig_est.update_layout(
        plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
        font_color="#94a3b8", showlegend=False,
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b", tickformat=".0%", range=[0, 1.1]),
        margin=dict(t=20, b=20, l=20, r=20),
        height=280,
    )
    st.plotly_chart(fig_est, use_container_width=True)

    st.dataframe(
        est_stats.rename(columns={
            "estacion": "Estación",
            "total": "Total",
            "aciertos": "Aciertos",
            "confianza_media": "Confianza media",
            "accuracy": "Accuracy",
        }).style.format({
            "Confianza media": "{:.4f}",
            "Accuracy": "{:.2%}",
        }),
        hide_index=True,
        use_container_width=True,
    )
    st.divider()

# ── Coeficientes del modelo ───────────────────────────────────────────────────
if modelo is not None and hasattr(modelo, "named_steps"):
    try:
        clf = modelo.named_steps.get("clf") or modelo.named_steps.get("logisticregression")
        if clf is None:
            for v in modelo.named_steps.values():
                if hasattr(v, "coef_"):
                    clf = v
                    break
        if clf and hasattr(clf, "coef_"):
            st.markdown("### 🔍 Importancia de variables (coeficientes logísticos)")
            FEATURES = [
                "pm10","co","no2","o3","so2",
                "temperatura","humedad","velocidad_viento",
                "precipitacion","radiacion_solar","mes","anio",
            ]
            coef_abs = np.abs(clf.coef_).mean(axis=0)
            coef_df = (
                pd.DataFrame({"Variable": FEATURES, "Importancia": coef_abs})
                .sort_values("Importancia", ascending=True)
            )

            fig_coef = go.Figure(go.Bar(
                x=coef_df["Importancia"],
                y=coef_df["Variable"],
                orientation="h",
                marker_color="#10B981",
                hovertemplate="<b>%{y}</b><br>Importancia: %{x:.4f}<extra></extra>",
            ))
            fig_coef.update_layout(
                plot_bgcolor="#0f172a", paper_bgcolor="#0f172a",
                font_color="#94a3b8",
                xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="#1e293b"),
                margin=dict(t=20, b=20, l=20, r=20),
                height=360,
            )
            st.plotly_chart(fig_coef, use_container_width=True)
    except Exception:
        pass

# ── Detalles técnicos ─────────────────────────────────────────────────────────
with st.expander("🔧 Detalles técnicos del modelo", expanded=False):
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("**Configuración del entrenamiento**")
        st.json({
            "modelo": info.get("nombre_modelo", "N/A"),
            "criterio_seleccion": info.get("criterio_seleccion", "N/A"),
            "test_size": info.get("test_size", 0.2),
            "random_state": info.get("random_state", 42),
            "total_registros": info.get("total_registros", 0),
            "registros_train": info.get("total_registros_train", 0),
            "registros_test": info.get("total_registros_test", 0),
            "fecha_entrenamiento": info.get("fecha_entrenamiento", "N/A"),
        })
    with col_t2:
        st.markdown("**Variables del modelo**")
        feats = info.get("variables_utilizadas", [])
        for i, f in enumerate(feats, 1):
            st.markdown(f"`{i:02d}` {f}")
