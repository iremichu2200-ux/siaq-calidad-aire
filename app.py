import json
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.styles import apply_theme, box, card, section, sidebar_brand


ROOT = Path(__file__).parent

st.set_page_config(
    page_title="SIAQ · Calidad del Aire Quito",
    page_icon="☁",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
sidebar_brand()


def cargar_metricas() -> dict:
    """Carga métricas reales desde los artefactos generados por el pipeline."""
    metricas = {
        "registros": None,
        "estaciones": None,
        "f1_score": None,
        "predicciones": None,
        "modelo": None,
        "accuracy": None,
        "confianza": None,
        "dataset_ok": False,
        "metadata_ok": False,
        "predicciones_ok": False,
    }

    dataset_path = ROOT / "data" / "processed" / "dataset_modelo.csv"
    metadata_path = ROOT / "models" / "metadata_modelo_calidad_aire.json"
    predicciones_path = ROOT / "data" / "processed" / "predicciones_generadas.csv"

    try:
        df = pd.read_csv(dataset_path)
        metricas["dataset_ok"] = True
        metricas["registros"] = len(df)
        metricas["estaciones"] = df["estacion"].nunique() if "estacion" in df.columns else None
    except Exception:
        pass

    try:
        with open(metadata_path, encoding="utf-8") as file:
            meta = json.load(file)
        metricas["metadata_ok"] = True
        metricas["f1_score"] = meta.get("f1_macro")
        metricas["accuracy"] = meta.get("accuracy")
        metricas["modelo"] = meta.get("nombre_modelo")
    except Exception:
        pass

    try:
        df_pred = pd.read_csv(predicciones_path)
        metricas["predicciones_ok"] = True
        metricas["predicciones"] = len(df_pred)
        if "confianza_prediccion" in df_pred.columns:
            metricas["confianza"] = float(df_pred["confianza_prediccion"].mean())
    except Exception:
        pass

    return metricas


def fmt_num(value, default="N/D") -> str:
    """Formatea números para métricas visibles."""
    if value is None:
        return default
    return f"{value:,}" if isinstance(value, int) else str(value)


def fmt_pct(value, default="N/D") -> str:
    """Formatea porcentajes de forma segura."""
    return default if value is None else f"{value:.2%}"


def artifact_status(label: str, path: str, ok: bool) -> str:
    """Devuelve una tarjeta compacta de evidencia del proyecto."""
    state = "Listo" if ok else "Pendiente"
    cls = "success-box" if ok else "warning-box"
    return f"""
    <div class="{cls}" style="margin:0;height:100%">
        <strong>{label}</strong><br>
        <span>{path}</span><br>
        <span class="mini-badge">{state}</span>
    </div>
    """


m = cargar_metricas()

st.markdown(
    f"""
    <div class="product-shell">
        <section class="showcase-hero">
            <div class="eyebrow">Proyecto de ciencia de datos + IA aplicada</div>
            <h1>SIAQ: de datos ambientales a predicciones entendibles</h1>
            <p>
                Un prototipo académico que recolecta, limpia, almacena, analiza y predice
                la calidad del aire de Quito. La experiencia está diseñada para presentar
                el proyecto como una demo práctica: problema, solución, método, evidencia
                y flujo de ejecución.
            </p>
            <div class="hero-actions">
                <span class="hero-chip">340 horas</span>
                <span class="hero-chip">Calidad del aire</span>
                <span class="hero-chip">Machine learning</span>
                <span class="hero-chip">SQL Server</span>
            </div>
        </section>
        <aside class="glass-panel">
            <h3>Flujo de ejecución de SIAQ</h3>
            <div class="mini-flow">
                <div class="mini-flow-row"><div class="mini-flow-ico">01</div><div><strong>Recolectar</strong><span>CSV, APIs y datos de ejemplo</span></div><span class="mini-flow-tag">Entrada</span></div>
                <div class="mini-flow-row"><div class="mini-flow-ico">02</div><div><strong>Limpiar</strong><span>Normalización, nulos y categorías</span></div><span class="mini-flow-tag">Proceso</span></div>
                <div class="mini-flow-row"><div class="mini-flow-ico">03</div><div><strong>Entrenar</strong><span>Comparación de modelos supervisados</span></div><span class="mini-flow-tag">IA</span></div>
                <div class="mini-flow-row"><div class="mini-flow-ico">04</div><div><strong>Explicar</strong><span>Predicción, confianza y visualizaciones</span></div><span class="mini-flow-tag">Salida</span></div>
            </div>
        </aside>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="metric-strip">
        <div class="metric-card"><span>Mediciones analizadas</span><strong>{fmt_num(m["registros"])}</strong></div>
        <div class="metric-card"><span>Estaciones REMMAQ</span><strong>{fmt_num(m["estaciones"])}</strong></div>
        <div class="metric-card"><span>Precisión del modelo</span><strong>{fmt_pct(m["accuracy"])}</strong></div>
        <div class="metric-card"><span>Predicciones generadas</span><strong>{fmt_num(m["predicciones"])}</strong></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not (m["dataset_ok"] and m["metadata_ok"] and m["predicciones_ok"]):
    box(
        "warning",
        """
        <strong>Nota de trazabilidad:</strong> alguna métrica aparece como N/D porque
        depende de artefactos generados por el pipeline. Ejecuta las fases necesarias
        desde Pipeline para regenerar dataset, modelo o predicciones.
        """,
    )

section("Qué problema y cómo lo resuelve SIAQ", "1")
st.markdown(
    """
    <div class="problem-solution">
        <div class="story-card">
            <div class="bento-kicker">Consigna</div>
            <h4>Diseñar una solución de ciencia de datos e IA para un fenómeno socioambiental</h4>
            <p>
                El proyecto debía recolectar, procesar, analizar, visualizar y predecir datos,
                integrando una perspectiva ética y buenas prácticas de bases de datos.
            </p>
            <span class="mini-badge">340 horas</span>
            <span class="mini-badge">IA aplicada</span>
            <span class="mini-badge">Datos ambientales</span>
        </div>
        <div class="story-card solution">
            <div class="bento-kicker">Solución</div>
            <h4>Calidad del aire en Quito</h4>
            <p>
                SIAQ usa datos históricos de contaminantes y clima para clasificar la calidad
                del aire según categorías comprensibles para usuarios no técnicos.
            </p>
            <div class="side-note">
                El sistema no solo predice: también muestra cómo se construyó el resultado,
                qué fuentes usa y qué evidencia generó.
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

section("Cómo funciona SIAQ", "2")
st.markdown(
    """
    <div class="bento-grid">
        <div class="bento-card">
            <div class="bento-kicker">1 · Entrada</div>
            <h4>Datos ambientales</h4>
            <p>Se parte de mediciones de contaminantes y variables meteorológicas por estación y fecha.</p>
        </div>
        <div class="bento-card">
            <div class="bento-kicker">2 · Preparación</div>
            <h4>Limpieza e integración</h4>
            <p>Python normaliza columnas, trata nulos, crea variables temporales y genera el dataset del modelo.</p>
        </div>
        <div class="bento-card">
            <div class="bento-kicker">3 · Persistencia</div>
            <h4>SQL Server</h4>
            <p>Los datos se almacenan en tablas relacionales para trazabilidad, validación y consultas.</p>
        </div>
        <div class="bento-card">
            <div class="bento-kicker">4 · Inteligencia</div>
            <h4>Modelo predictivo</h4>
            <p>Se entrenan modelos supervisados y se selecciona el mejor por F1-score macro.</p>
        </div>
        <div class="bento-card">
            <div class="bento-kicker">5 · Salida</div>
            <h4>Predicción y confianza</h4>
            <p>El sistema estima la categoría de calidad del aire y muestra la probabilidad asociada.</p>
        </div>
        <div class="bento-card">
            <div class="bento-kicker">6 · Comunicación</div>
            <h4>Dashboard explicativo</h4>
            <p>Streamlit muestra flujo, resultados, exploración de datos y recomendaciones de salud.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

section("Cómo se hizo", "3")
tech_cols = st.columns(4)
with tech_cols[0]:
    card("Python + Pandas", "Recolección, limpieza, integración y preparación del dataset.", "01")
with tech_cols[1]:
    card("SQL Server", "Base de datos relacional con tablas, índices, procedimientos y validaciones.", "02")
with tech_cols[2]:
    card("Scikit-learn", "Entrenamiento, comparación de modelos, métricas y serialización con Joblib.", "03")
with tech_cols[3]:
    card("Streamlit + Plotly", "Interfaz práctica, gráficos interactivos y demo de predicción.", "04")

section("Fases del proyecto", "4")
st.markdown(
    """
    <div class="phase-track">
        <div class="phase-card"><div class="phase-num">1</div><h4>Diseño y base de datos</h4><p>Se definió arquitectura, SQL Server, tablas, índices y procedimientos.</p></div>
        <div class="phase-card"><div class="phase-num">2</div><h4>Datos y limpieza</h4><p>Se recolectaron datos de ejemplo, se integraron fuentes y se creó el dataset final.</p></div>
        <div class="phase-card"><div class="phase-num">3</div><h4>Análisis exploratorio</h4><p>Se generaron gráficos para entender contaminación, clima, estaciones y categorías.</p></div>
        <div class="phase-card"><div class="phase-num">4</div><h4>Modelo predictivo</h4><p>Se compararon 4 algoritmos y se eligió el mejor según F1-score macro.</p></div>
        <div class="phase-card"><div class="phase-num">5</div><h4>Predicciones</h4><p>El modelo generó categorías y confianza para los registros históricos.</p></div>
        <div class="phase-card"><div class="phase-num">6</div><h4>Documentación y demo</h4><p>Se preparó notebook, informe, guía de video, README y dashboard interactivo.</p></div>
    </div>
    """,
    unsafe_allow_html=True,
)

section("Evidencia de entregables", "5")
ev1, ev2, ev3 = st.columns(3)
with ev1:
    st.markdown(
        artifact_status(
            "Notebook principal",
            "notebooks/01_analisis_predictivo_calidad_aire.ipynb",
            (ROOT / "notebooks" / "01_analisis_predictivo_calidad_aire.ipynb").exists(),
        ),
        unsafe_allow_html=True,
    )
with ev2:
    st.markdown(
        artifact_status(
            "Integración SQL",
            "database/*.sql + scripts/04_integracion_sql_server.py",
            (ROOT / "database" / "02_crear_tablas.sql").exists()
            and (ROOT / "scripts" / "04_integracion_sql_server.py").exists(),
        ),
        unsafe_allow_html=True,
    )
with ev3:
    st.markdown(
        artifact_status(
            "Informe y video",
            "reports/informe_tecnico_base.md + guia_presentacion_video.md",
            (ROOT / "reports" / "informe_tecnico_base.md").exists()
            and (ROOT / "reports" / "guia_presentacion_video.md").exists(),
        ),
        unsafe_allow_html=True,
    )

section("Demo práctica", "6")
nav_cols = st.columns(4)
pages = [
    ("Ver flujo en vivo", "Pipeline explica y ejecuta las fases del sistema.", "pages/1_Pipeline.py"),
    ("Hacer predicción", "Ingresa contaminantes y clima para estimar la calidad del aire.", "pages/2_Prediccion.py"),
    ("Leer resultados", "Métricas, matriz de confusión, confianza y desempeño por estación.", "pages/3_Resultados.py"),
    ("Explorar datos", "Filtros y gráficos para revisar las mediciones históricas.", "pages/4_Explorador.py"),
]
for col, (title, text, page) in zip(nav_cols, pages):
    with col:
        card(title, text)
        st.page_link(page, label=f"Abrir · {title}", width="stretch")

st.divider()
st.caption(
    "SIAQ · Sistema Inteligente de Análisis Predictivo de la Calidad del Aire · "
    "Universidad Internacional del Ecuador · Mayo 2026"
)
