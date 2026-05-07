import streamlit as st
import subprocess
import sys
import os
import time
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Pipeline de Datos",
    page_icon="⚙️",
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

/* ── Pipeline container ── */
.pipeline-wrap {
    background: white; border: 1px solid #e2e8f0; border-radius: 18px;
    padding: 36px 28px 28px; box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin-bottom: 24px;
}
.pipeline-label {
    text-align: center; color: #718096; font-size: 0.72rem;
    letter-spacing: 2px; text-transform: uppercase; margin-bottom: 28px;
    display: flex; align-items: center; justify-content: center; gap: 8px;
}
.pipeline-row {
    display: flex; align-items: center; justify-content: center;
    gap: 6px; flex-wrap: nowrap;
}
.pipeline-connector {
    display: flex; justify-content: flex-end;
    padding-right: calc(25% - 8px);
    margin: 10px 0; font-size: 22px; color: #cbd5e0;
}

/* ── Nodes ── */
.node {
    display: flex; flex-direction: column; align-items: center;
    justify-content: center; padding: 16px 10px; border-radius: 14px;
    min-width: 108px; max-width: 120px; border: 2px solid;
    text-align: center; position: relative;
    transition: box-shadow 0.3s;
}
.node .n-num  { font-size: 9px; font-weight: 700; letter-spacing: 2px; opacity: .5; margin-bottom: 2px; text-transform: uppercase; }
.node .n-ico  { font-size: 1.7rem; margin: 4px 0; line-height: 1; }
.node .n-name { font-size: 11px; font-weight: 700; line-height: 1.3; }
.node .n-info { font-size: 9px; margin-top: 5px; opacity: .7; }
.node .n-dur  { font-size: 9px; margin-top: 2px; font-family: monospace; opacity: .55; }

/* Estados */
.n-pend { border-color: #cbd5e0; background: #f7fafc; color: #718096; }
.n-run  {
    border-color: #d69e2e; background: #fffbeb; color: #744210;
    box-shadow: 0 0 0 4px rgba(214,158,46,0.18);
    animation: nodo-pulso 1.2s ease-in-out infinite;
}
.n-ok   { border-color: #38a169; background: #f0fff4; color: #276749; box-shadow: 0 0 0 3px rgba(56,161,105,0.1); }
.n-err  { border-color: #e53e3e; background: #fff5f5; color: #822727; box-shadow: 0 0 0 3px rgba(229,62,62,0.1); }

@keyframes nodo-pulso {
    0%,100% { box-shadow: 0 0 0 4px rgba(214,158,46,0.15); }
    50%      { box-shadow: 0 0 0 10px rgba(214,158,46,0.3); }
}
.node-arrow { color: #cbd5e0; font-size: 18px; flex-shrink: 0; padding: 0 2px; }

/* ── Log box ── */
.log-box {
    background: #1a1a2e; border: 1px solid #2d2d4e; border-radius: 10px;
    padding: 14px 16px; font-family: 'Courier New', monospace; font-size: 12px;
    color: #94a3b8; max-height: 260px; overflow-y: auto;
    white-space: pre-wrap; word-break: break-all; line-height: 1.6;
}

/* ── Step cards ── */
.step-card {
    background: white; border-radius: 12px; border: 1px solid #e2e8f0;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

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

/* ── Section header ── */
.sec-head { display: flex; align-items: center; gap: 10px; margin: 28px 0 16px; padding-bottom: 10px; border-bottom: 2px solid #e2e8f0; }
.sec-head i { font-size: 1.1rem; color: #910048; }
.sec-head h3 { font-size: 1.1rem; font-weight: 700; color: #1a202c; margin: 0; }

/* Leyenda */
.leyenda { display: flex; gap: 20px; flex-wrap: wrap; font-size: 0.8rem; color: #718096; }
.ley-item { display: flex; align-items: center; gap: 6px; }
.ley-dot { width: 10px; height: 10px; border-radius: 50%; }

[data-testid="stMetric"] { background: white; border-radius: 10px; padding: 16px; border: 1px solid #e2e8f0; border-left: 4px solid #910048; }
[data-testid="stMetricValue"] { color: #910048 !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #718096 !important; font-size: 0.82rem !important; }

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

# ── Header ────────────────────────────────────────────────────────────────────
col_h, col_badge = st.columns([4, 1])
with col_h:
    st.markdown("## ⚙️ Pipeline de Datos")
    st.markdown(
        "<p style='color:#718096;font-size:0.92rem;margin-top:-8px'>"
        "Flujo completo desde la recolección de datos hasta la generación de predicciones</p>",
        unsafe_allow_html=True,
    )

st.markdown("""
<div class="info-box">
  ℹ️
  <strong>¿Qué es un pipeline de datos?</strong><br>
  Imagina una línea de producción en una fábrica: los datos sin procesar entran por un extremo
  y salen como predicciones útiles por el otro. Cada paso transforma y mejora la información.
  Puedes ejecutar cada paso individualmente o el proceso completo con un solo clic.
</div>
""", unsafe_allow_html=True)

# ── Pasos ─────────────────────────────────────────────────────────────────────
PASOS = [
    {"id":"p01","num":"01","ico":"⚙️","nombre":"Configuración",
     "desc":"Conectar a la base de datos",
     "que_hace":"Prepara la conexión a SQL Server y carga las variables de entorno necesarias para que el sistema funcione.",
     "script":"scripts/01_configuracion.py","args":[]},
    {"id":"p02","num":"02","ico":"📥","nombre":"Recolección",
     "desc":"Leer datos de medición",
     "que_hace":"Lee los archivos CSV con las mediciones de contaminantes de las 7 estaciones de monitoreo de Quito.",
     "script":"scripts/02_recoleccion_datos.py","args":[]},
    {"id":"p03","num":"03","ico":"🧹","nombre":"Limpieza",
     "desc":"Corregir y normalizar datos",
     "que_hace":"Detecta y corrige valores atípicos, rellena datos faltantes y normaliza el formato de fechas y unidades.",
     "script":"scripts/03_limpieza_datos.py","args":["--solo-ejemplo"]},
    {"id":"p04","num":"04","ico":"🗃️","nombre":"SQL Server",
     "desc":"Guardar en base de datos",
     "que_hace":"Inserta los datos limpios en SQL Server para almacenamiento persistente y consultas eficientes.",
     "script":"scripts/04_integracion_sql_server.py","args":[]},
    {"id":"p05","num":"05","ico":"📈","nombre":"Visualizaciones",
     "desc":"Generar gráficos del análisis",
     "que_hace":"Crea 13 gráficos automáticos que muestran tendencias, distribuciones y correlaciones de los datos.",
     "script":"scripts/07_visualizaciones.py","args":[]},
    {"id":"p06","num":"06","ico":"🤖","nombre":"Entrenamiento",
     "desc":"Entrenar el modelo de IA",
     "que_hace":"Compara 4 algoritmos de Machine Learning y selecciona el mejor para predecir la calidad del aire.",
     "script":"scripts/05_entrenamiento_modelo.py","args":[]},
    {"id":"p07","num":"07","ico":"🔮","nombre":"Predicciones",
     "desc":"Generar predicciones masivas",
     "que_hace":"Aplica el modelo entrenado a los 910 registros históricos y guarda las predicciones en la base de datos.",
     "script":"scripts/06_generar_predicciones.py","args":[]},
]

if "ps" not in st.session_state:
    st.session_state.ps = {
        p["id"]: {"estado":"pend","dur":None,"log":"","rc":None} for p in PASOS
    }

def estado_clase(pid):
    return {"pend":"n-pend","run":"n-run","ok":"n-ok","err":"n-err"}.get(
        st.session_state.ps[pid]["estado"], "n-pend")

def estado_label(pid):
    e, dur = st.session_state.ps[pid]["estado"], st.session_state.ps[pid]["dur"]
    return {"pend":"⬜ Pendiente","run":"⏳ Ejecutando…"}.get(e,
        f"✅ OK · {dur:.1f}s" if e=="ok" else f"❌ Error · {dur:.1f}s")

def nodo_html(p):
    pid = p["id"]
    cls = estado_clase(pid)
    lbl = estado_label(pid)
    dur = st.session_state.ps[pid]["dur"]
    dur_s = f"{dur:.1f}s" if dur else ""
    return f"""
<div class="node {cls}">
  <div class="n-num">PASO {p['num']}</div>
  <div class="n-ico">{p['ico']}</div>
  <div class="n-name">{p['nombre']}</div>
  <div class="n-info">{lbl}</div>
  {"<div class='n-dur'>" + dur_s + "</div>" if dur_s else ""}
</div>"""

def render_diagrama():
    r1 = PASOS[:4]; r2 = PASOS[4:]
    arrow = '<span class="node-arrow">→</span>'
    fila1 = arrow.join(nodo_html(p) for p in r1)
    fila2 = arrow.join(nodo_html(p) for p in r2)
    st.markdown(f"""
<div class="pipeline-wrap">
  <div class="pipeline-label">
    ⚙️
    Flujo de Datos · Pipeline SIAQ
  </div>
  <div class="pipeline-row">{fila1}</div>
  <div class="pipeline-connector">↓</div>
  <div class="pipeline-row" style="justify-content:flex-start;padding-left:calc(50% - 340px);">{fila2}</div>
</div>""", unsafe_allow_html=True)

def ejecutar_paso(paso, ph):
    pid = paso["id"]
    st.session_state.ps[pid].update({"estado":"run","log":""})
    with ph: render_diagrama()
    t0  = time.time()
    env = {**os.environ, "PYTHONUTF8":"1"}
    cmd = [sys.executable, str(ROOT / paso["script"])] + paso.get("args",[])
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT), env=env, timeout=180)
        dur = time.time() - t0
        out = (proc.stdout + "\n" + proc.stderr).strip()
        st.session_state.ps[pid].update({
            "estado":"ok" if proc.returncode==0 else "err",
            "dur":dur,"log":out,"rc":proc.returncode
        })
    except subprocess.TimeoutExpired:
        st.session_state.ps[pid].update({"estado":"err","dur":time.time()-t0,
            "log":"⏱ Timeout: el script tardó más de 3 minutos.","rc":-1})
    except Exception as ex:
        st.session_state.ps[pid].update({"estado":"err","dur":time.time()-t0,
            "log":f"Error al lanzar el script:\n{ex}","rc":-1})
    with ph: render_diagrama()

# ── Diagrama ──────────────────────────────────────────────────────────────────
diagrama_ph = st.empty()
with diagrama_ph:
    render_diagrama()

st.markdown("""
<div class="leyenda" style="margin:12px 0 4px 4px">
  <div class="ley-item"><div class="ley-dot" style="background:#94a3b8;border:2px solid #cbd5e0"></div> Pendiente</div>
  <div class="ley-item"><div class="ley-dot" style="background:#d69e2e;border:2px solid #d69e2e"></div> Ejecutando</div>
  <div class="ley-item"><div class="ley-dot" style="background:#38a169;border:2px solid #38a169"></div> Completado</div>
  <div class="ley-item"><div class="ley-dot" style="background:#e53e3e;border:2px solid #e53e3e"></div> Error</div>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Panel de control ──────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  🎛️
  <h3>Panel de control</h3>
</div>
""", unsafe_allow_html=True)

ca, cb, _ = st.columns([2, 2, 6])
with ca:
    if st.button("▶ Ejecutar pipeline completo", use_container_width=True, type="primary"):
        log_ph = st.empty()
        for paso in PASOS:
            with log_ph:
                st.info(f"⏳ Ejecutando paso {paso['num']}: **{paso['nombre']}**…")
            ejecutar_paso(paso, diagrama_ph)
            if st.session_state.ps[paso["id"]]["estado"] == "err":
                with log_ph:
                    st.error(f"❌ Error en **{paso['nombre']}**. Pipeline detenido.")
                break
        else:
            with log_ph:
                st.success("✅ ¡Pipeline completado exitosamente! Todos los pasos funcionaron correctamente.")

with cb:
    if st.button("🔄 Reiniciar todos los estados", use_container_width=True):
        for p in PASOS:
            st.session_state.ps[p["id"]] = {"estado":"pend","dur":None,"log":"","rc":None}
        st.rerun()

st.divider()

# ── Pasos individuales ────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-head">
  ✅
  <h3>Ejecución paso a paso</h3>
</div>
<div class="tip-box">
  💡
  <strong>Consejo:</strong> Puedes ejecutar cada paso individualmente para ver qué hace.
  Si un paso falla, el pipeline completo se detiene ahí para que puedas revisar el problema.
</div>
""", unsafe_allow_html=True)

for paso in PASOS:
    pid    = paso["id"]
    pstate = st.session_state.ps[pid]
    estado = pstate["estado"]
    ico_e  = {"pend":"⬜","run":"⏳","ok":"✅","err":"❌"}.get(estado,"⬜")

    with st.expander(
        f"{ico_e} Paso {paso['num']} — {paso['nombre']}  ·  {paso['desc']}",
        expanded=(estado in ("run","err")),
    ):
        # ¿Qué hace?
        st.markdown(f"""
        <div class="info-box" style="margin-top:4px;">
          ℹ️
          <strong>¿Qué hace este paso?</strong> {paso['que_hace']}
        </div>
        """, unsafe_allow_html=True)

        col_i, col_b = st.columns([5, 2])
        with col_i:
            st.caption(f"**Script:** `{paso['script']}`")
            if paso.get("args"):
                st.caption(f"**Argumentos:** `{' '.join(paso['args'])}`")
            if estado == "ok":
                st.success(f"✅ Completado correctamente en {pstate['dur']:.1f} segundos")
            elif estado == "err":
                st.error(f"❌ Error (código {pstate['rc']}) · {pstate['dur']:.1f}s")
            elif estado == "pend":
                st.info("Pendiente de ejecución")

        with col_b:
            btn_lbl = {"pend":"▶ Ejecutar","run":"⏳ Corriendo…","ok":"🔁 Re-ejecutar","err":"🔁 Reintentar"}.get(estado,"▶ Ejecutar")
            if st.button(btn_lbl, key=f"btn_{pid}", disabled=(estado=="run"), use_container_width=True):
                ejecutar_paso(paso, diagrama_ph)
                st.rerun()

        if pstate["log"]:
            st.markdown("**Salida del script:**")
            lines = pstate["log"].split("\n")
            html_lines = []
            for ln in lines:
                e = ln.replace("<","&lt;").replace(">","&gt;")
                if any(k in ln.lower() for k in ["error","traceback","exception","failed"]):
                    html_lines.append(f'<span style="color:#fc8181">{e}</span>')
                elif any(k in ln.lower() for k in ["ok","✅","completado","éxito","guardado","insertado"]):
                    html_lines.append(f'<span style="color:#68d391">{e}</span>')
                elif any(k in ln.lower() for k in ["warning","advertencia","warn"]):
                    html_lines.append(f'<span style="color:#f6ad55">{e}</span>')
                elif any(k in ln.lower() for k in ["info","→","paso","|"]):
                    html_lines.append(f'<span style="color:#63b3ed">{e}</span>')
                else:
                    html_lines.append(e)
            st.markdown(f'<div class="log-box">{"<br>".join(html_lines)}</div>', unsafe_allow_html=True)

# ── Resumen ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div class="sec-head">
  📋
  <h3>Resumen de estado</h3>
</div>
""", unsafe_allow_html=True)

import pandas as pd
resumen = []
for p in PASOS:
    ps = st.session_state.ps[p["id"]]
    resumen.append({
        "Paso":    f"{p['num']} — {p['nombre']}",
        "Estado":  {"pend":"⬜ Pendiente","run":"⏳ Ejecutando","ok":"✅ Completado","err":"❌ Error"}.get(ps["estado"],"—"),
        "Tiempo":  f"{ps['dur']:.1f}s" if ps["dur"] else "—",
        "Script":  p["script"],
    })
st.dataframe(pd.DataFrame(resumen), hide_index=True, use_container_width=True,
    column_config={
        "Paso":   st.column_config.TextColumn("Paso", width=220),
        "Estado": st.column_config.TextColumn("Estado", width=140),
        "Tiempo": st.column_config.TextColumn("Tiempo", width=80),
        "Script": st.column_config.TextColumn("Script"),
    })
