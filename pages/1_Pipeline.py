import os
import subprocess
import sys
import time
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.styles import apply_theme, box, section, sidebar_brand


ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Pipeline de Datos",
    page_icon="⚙",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
sidebar_brand("Pipeline de calidad del aire")


PASOS = [
    {
        "id": "p01",
        "num": "01",
        "nombre": "Configuración",
        "desc": "Validar entorno",
        "script": "scripts/01_configuracion.py",
        "args": [],
        "detalle": "Carga variables de entorno, rutas y configuración base del proyecto.",
        "entrada": ".env + rutas del proyecto",
        "salida": "Configuración validada",
    },
    {
        "id": "p02",
        "num": "02",
        "nombre": "Recolección",
        "desc": "CSV o APIs",
        "script": "scripts/02_recoleccion_datos.py",
        "args": [],
        "detalle": "Lee datos locales o intenta consultar OpenAQ, WAQI y NASA POWER si activas el modo API.",
        "entrada": "CSV / APIs / datos de ejemplo",
        "salida": "Datos crudos integrados",
    },
    {
        "id": "p03",
        "num": "03",
        "nombre": "Limpieza",
        "desc": "Preparar dataset",
        "script": "scripts/03_limpieza_datos.py",
        "args": [],
        "detalle": "Normaliza columnas, trata nulos, integra fuentes y crea la categoría objetivo.",
        "entrada": "Datos de aire + clima",
        "salida": "dataset_modelo.csv",
    },
    {
        "id": "p04",
        "num": "04",
        "nombre": "SQL Server",
        "desc": "Guardar datos",
        "script": "scripts/04_integracion_sql_server.py",
        "args": [],
        "detalle": "Inserta estaciones, mediciones y variables meteorológicas en SQL Server.",
        "entrada": "Dataset limpio",
        "salida": "Tablas SQL Server",
    },
    {
        "id": "p05",
        "num": "05",
        "nombre": "Visualizaciones",
        "desc": "Crear gráficos",
        "script": "scripts/07_visualizaciones.py",
        "args": [],
        "detalle": "Crea gráficos exploratorios para informes y análisis visual.",
        "entrada": "Dataset procesado",
        "salida": "Gráficos en reports/img",
    },
    {
        "id": "p06",
        "num": "06",
        "nombre": "Entrenamiento",
        "desc": "Entrenar modelo",
        "script": "scripts/05_entrenamiento_modelo.py",
        "args": [],
        "detalle": "Compara algoritmos de clasificación y guarda el mejor modelo.",
        "entrada": "Features + categoría",
        "salida": "modelo_calidad_aire.pkl",
    },
    {
        "id": "p07",
        "num": "07",
        "nombre": "Predicciones",
        "desc": "Aplicar modelo",
        "script": "scripts/06_generar_predicciones.py",
        "args": [],
        "detalle": "Genera predicciones históricas con confianza y las exporta a CSV/SQL.",
        "entrada": "Modelo + dataset",
        "salida": "predicciones_generadas.csv",
    },
]


def inicializar_estado() -> None:
    """Crea el estado de ejecución de cada paso dentro de la sesión Streamlit."""
    if "ps" not in st.session_state:
        st.session_state.ps = {
            paso["id"]: {"estado": "pend", "dur": None, "log": "", "rc": None}
            for paso in PASOS
        }
    if "demo_step" not in st.session_state:
        st.session_state.demo_step = 0
    if "usar_api_pipeline" not in st.session_state:
        st.session_state.usar_api_pipeline = False


def estado_texto(pid: str) -> str:
    """Convierte el estado interno del paso en una etiqueta legible."""
    estado = st.session_state.ps[pid]["estado"]
    dur = st.session_state.ps[pid]["dur"]
    if estado == "run":
        return "Ejecutando"
    if estado == "ok":
        return f"Completado · {dur:.1f}s"
    if estado == "err":
        return f"Error · {dur:.1f}s"
    return "Pendiente"


def render_diagrama() -> None:
    """Dibuja el flujo vivo del pipeline en modo explicación o ejecución."""
    nodos = []
    hay_ejecucion = any(st.session_state.ps[paso["id"]]["estado"] != "pend" for paso in PASOS)

    for indice, paso in enumerate(PASOS):
        estado = st.session_state.ps[paso["id"]]["estado"]
        if hay_ejecucion:
            clase = {"ok": "done", "run": "active", "err": "error"}.get(estado, "")
            etiqueta = estado_texto(paso["id"])
        elif indice < st.session_state.demo_step:
            clase = "done"
            etiqueta = "Explicado"
        elif indice == st.session_state.demo_step:
            clase = "active"
            etiqueta = "Paso actual"
        else:
            clase = ""
            etiqueta = "Pendiente"

        nodos.append(
            '<div class="live-step {clase}">'
            "<small>PASO {num}</small>"
            "<strong>{nombre}</strong>"
            "<span>{desc}</span>"
            '<span><strong style="display:inline;font-size:.72rem">Entrada:</strong> {entrada}</span>'
            '<span><strong style="display:inline;font-size:.72rem">Salida:</strong> {salida}</span>'
            '<div class="live-status">{etiqueta}</div>'
            "</div>".format(
                clase=clase,
                num=escape(paso["num"]),
                nombre=escape(paso["nombre"]),
                desc=escape(paso["desc"]),
                entrada=escape(paso["entrada"]),
                salida=escape(paso["salida"]),
                etiqueta=escape(etiqueta),
            )
        )

    if hay_ejecucion:
        resumen = "El diagrama refleja el estado real de los scripts ejecutados."
    else:
        paso_actual = PASOS[min(st.session_state.demo_step, len(PASOS) - 1)]
        resumen = f"Modo explicación: fase {paso_actual['num']} · {paso_actual['nombre']}."

    st.markdown(
        '<div class="execution-card">'
        f'<div class="flow-summary"><strong>Diagrama vivo del flujo:</strong> {escape(resumen)}</div>'
        f'<div class="live-flow">{"".join(nodos)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def ejecutar_paso(paso: dict, contenedor) -> None:
    """Ejecuta un script del pipeline y almacena duración, código de salida y log."""
    pid = paso["id"]
    st.session_state.demo_step = next((i for i, p in enumerate(PASOS) if p["id"] == pid), 0)
    st.session_state.ps[pid].update({"estado": "run", "log": "", "rc": None})
    with contenedor:
        render_diagrama()

    inicio = time.time()
    args_extra = []
    if st.session_state.get("usar_api_pipeline") and paso["id"] == "p03":
        args_extra.append("--usar-api")

    comando = [sys.executable, str(ROOT / paso["script"])] + paso.get("args", []) + args_extra
    env = {**os.environ, "PYTHONUTF8": "1"}

    try:
        proceso = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            env=env,
            timeout=180,
        )
        duracion = time.time() - inicio
        salida = (proceso.stdout + "\n" + proceso.stderr).strip()
        st.session_state.ps[pid].update(
            {
                "estado": "ok" if proceso.returncode == 0 else "err",
                "dur": duracion,
                "log": salida,
                "rc": proceso.returncode,
            }
        )
    except subprocess.TimeoutExpired:
        st.session_state.ps[pid].update(
            {
                "estado": "err",
                "dur": time.time() - inicio,
                "log": "Timeout: el script tardó más de 3 minutos.",
                "rc": -1,
            }
        )
    except Exception as ex:
        st.session_state.ps[pid].update(
            {
                "estado": "err",
                "dur": time.time() - inicio,
                "log": f"Error al ejecutar el script:\n{ex}",
                "rc": -1,
            }
        )

    with contenedor:
        render_diagrama()


inicializar_estado()

st.markdown(
    """
    <div class="product-shell">
        <section class="showcase-hero">
            <div class="eyebrow">Flujo reproducible</div>
            <h1>Pipeline de datos SIAQ</h1>
            <p>
                Aquí se ve cómo avanza el sistema completo: desde fuentes ambientales
                hasta dataset limpio, base SQL, modelo entrenado, visualizaciones y
                predicciones. Puedes usarlo como explicación guiada o como monitor de ejecución.
            </p>
            <div class="hero-actions">
                <span class="hero-chip">Modo demo</span>
                <span class="hero-chip">Ejecución real</span>
                <span class="hero-chip">APIs opcionales</span>
            </div>
        </section>
        <aside class="glass-panel">
            <h3>Cómo leer esta pantalla</h3>
            <div class="mini-flow">
                <div class="mini-flow-row"><div class="mini-flow-ico">A</div><div><strong>Explica</strong><span>Avanza el diagrama sin tocar archivos</span></div><span class="mini-flow-tag">Seguro</span></div>
                <div class="mini-flow-row"><div class="mini-flow-ico">B</div><div><strong>Ejecuta</strong><span>Corre scripts reales con confirmación</span></div><span class="mini-flow-tag">Control</span></div>
                <div class="mini-flow-row"><div class="mini-flow-ico">C</div><div><strong>Valida</strong><span>Revisa logs, salidas y tiempos por paso</span></div><span class="mini-flow-tag">QA</span></div>
            </div>
        </aside>
    </div>
    """,
    unsafe_allow_html=True,
)

box(
    "info",
    """
    <strong>Importante:</strong> esta página puede ejecutar scripts reales del proyecto.
    Si SQL Server no está disponible, las etapas de integración pueden fallar sin afectar
    el diseño ni las páginas de explicación.
    """,
)

section("Flujo de ejecución", "1")
diagrama = st.empty()
with diagrama:
    render_diagrama()

demo_a, demo_b, demo_c, demo_info = st.columns([1.1, 1.1, 1.1, 3.3])
with demo_a:
    if st.button("Avanzar explicación", width="stretch"):
        st.session_state.demo_step = min(st.session_state.demo_step + 1, len(PASOS) - 1)
        st.rerun()
with demo_b:
    if st.button("Retroceder", width="stretch"):
        st.session_state.demo_step = max(st.session_state.demo_step - 1, 0)
        st.rerun()
with demo_c:
    if st.button("Reiniciar demo", width="stretch"):
        st.session_state.demo_step = 0
        st.rerun()
with demo_info:
    st.caption("La simulación solo cambia el diagrama; no ejecuta scripts ni modifica archivos.")

section("Panel de ejecución", "2")
panel_left, panel_right = st.columns([0.8, 1.6])
with panel_left:
    st.markdown(
        """
        <div class="operator-panel">
            <div class="bento-kicker">Operación controlada</div>
            <h4>Verificar y ejecutar</h4>
            <p style="color:#667085;line-height:1.55">
                Activa APIs si quieres intentar datos externos. Confirma ejecución
                solo cuando quieras correr scripts reales del proyecto.
            </p>
            <div class="operator-figure"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with panel_right:
    st.session_state.usar_api_pipeline = st.checkbox(
        "Intentar recolección desde APIs gratuitas antes del fallback local.",
        value=st.session_state.get("usar_api_pipeline", False),
        help="OpenAQ y WAQI requieren tokens gratuitos. NASA POWER se prueba sin token para clima.",
    )
    if st.session_state.usar_api_pipeline:
        st.caption(
            "Para evitar doble consulta, el modo API se aplica en Limpieza, donde se construye el dataset final; "
            "Recolección queda como diagnóstico de fuentes disponibles."
        )

    confirmar = st.checkbox(
        "Confirmo que quiero ejecutar scripts reales del proyecto desde esta interfaz.",
        help="Algunos pasos pueden escribir archivos generados o intentar conectarse a SQL Server.",
    )

    col_run, col_reset, col_info = st.columns([1.35, 1.15, 3.0])
    with col_run:
        ejecutar_todo = st.button(
            "Ejecutar pipeline completo",
            width="stretch",
            type="primary",
            disabled=not confirmar,
        )
    with col_reset:
        if st.button("Reiniciar estados", width="stretch"):
            st.session_state.ps = {
                paso["id"]: {"estado": "pend", "dur": None, "log": "", "rc": None}
                for paso in PASOS
            }
            st.session_state.demo_step = 0
            st.rerun()
    with col_info:
        st.caption("La ejecución usa el intérprete Python activo y corre desde la raíz del proyecto.")

if ejecutar_todo:
    progreso = st.empty()
    for paso in PASOS:
        progreso.info(f"Ejecutando paso {paso['num']}: {paso['nombre']}")
        ejecutar_paso(paso, diagrama)
        if st.session_state.ps[paso["id"]]["estado"] == "err":
            progreso.error(f"El pipeline se detuvo en: {paso['nombre']}")
            break
    else:
        progreso.success("Pipeline completado correctamente.")

section("Ejecución paso a paso", "3")
for paso in PASOS:
    pid = paso["id"]
    estado = st.session_state.ps[pid]["estado"]
    with st.expander(f"{paso['num']} · {paso['nombre']} · {estado_texto(pid)}", expanded=estado in {"run", "err"}):
        box("info", f"<strong>Qué hace:</strong> {escape(paso['detalle'])}")
        left, right = st.columns([4, 1.3])
        with left:
            st.caption(f"Script: `{paso['script']}`")
            if paso.get("args"):
                st.caption(f"Argumentos: `{' '.join(paso['args'])}`")
            if estado == "err":
                st.error(f"Código de salida: {st.session_state.ps[pid]['rc']}")
            elif estado == "ok":
                st.success("Paso completado correctamente.")
            else:
                st.info("Pendiente o listo para ejecutar.")
        with right:
            if st.button(
                "Ejecutar",
                key=f"run_{pid}",
                disabled=estado == "run" or not confirmar,
                width="stretch",
            ):
                ejecutar_paso(paso, diagrama)
                st.rerun()

        log = st.session_state.ps[pid]["log"]
        if log:
            st.markdown(f'<div class="log-box">{escape(log)}</div>', unsafe_allow_html=True)

section("Resumen", "4")
resumen = [
    {
        "Paso": f"{paso['num']} · {paso['nombre']}",
        "Estado": estado_texto(paso["id"]),
        "Tiempo": f"{st.session_state.ps[paso['id']]['dur']:.1f}s"
        if st.session_state.ps[paso["id"]]["dur"]
        else "N/D",
        "Script": paso["script"],
    }
    for paso in PASOS
]
st.dataframe(pd.DataFrame(resumen), hide_index=True, width="stretch")
