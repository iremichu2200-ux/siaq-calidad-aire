import streamlit as st
import subprocess
import sys
import os
import time
from pathlib import Path

ROOT = Path(__file__).parent.parent

st.set_page_config(
    page_title="SIAQ · Pipeline",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0f172a,#1e293b); }

/* Nodos del diagrama */
.siaq-pipeline {
    background: linear-gradient(135deg,#0f172a 0%,#1e293b 100%);
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 32px 24px 24px;
    margin-bottom: 24px;
}
.siaq-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    flex-wrap: nowrap;
}
.siaq-connector {
    display: flex;
    justify-content: flex-end;
    padding-right: calc(25% - 8px);
    margin: 6px 0;
    color: #475569;
    font-size: 22px;
}
.siaq-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 14px 10px;
    border-radius: 12px;
    min-width: 108px;
    max-width: 120px;
    border: 2px solid;
    text-align: center;
    position: relative;
}
.siaq-node .num  { font-size:9px; font-weight:700; letter-spacing:2px; opacity:.55; margin-bottom:2px; }
.siaq-node .ico  { font-size:26px; margin:3px 0; line-height:1; }
.siaq-node .name { font-size:11px; font-weight:700; line-height:1.3; }
.siaq-node .info { font-size:9px;  margin-top:5px; opacity:.7; }
.siaq-node .dur  { font-size:9px;  margin-top:2px; opacity:.5; font-family:monospace; }

/* Estados */
.n-pend { border-color:#475569; background:#1e293b; color:#94a3b8; }
.n-run  { border-color:#F59E0B; background:#1c1408; color:#FCD34D;
          box-shadow: 0 0 18px rgba(245,158,11,.4);
          animation: nodo-pulso 1s ease-in-out infinite; }
.n-ok   { border-color:#10B981; background:#052e1c; color:#6EE7B7; }
.n-err  { border-color:#EF4444; background:#1f0707; color:#FCA5A5; }

@keyframes nodo-pulso {
    0%,100% { box-shadow: 0 0 8px rgba(245,158,11,.3); }
    50%     { box-shadow: 0 0 22px rgba(245,158,11,.7); }
}

.siaq-arrow { color:#475569; font-size:20px; flex-shrink:0; padding:0 2px; }

/* Log */
.log-box {
    background:#0b1120;
    border:1px solid #334155;
    border-radius:10px;
    padding:14px 16px;
    font-family:monospace;
    font-size:12px;
    color:#94a3b8;
    max-height:280px;
    overflow-y:auto;
    white-space:pre-wrap;
    word-break:break-all;
}
.log-ok  { color:#10B981; }
.log-err { color:#EF4444; }
.log-inf { color:#60a5fa; }

/* Botones de paso */
.stButton>button { border-radius:8px; font-size:12px; padding:6px 12px; }
</style>
""", unsafe_allow_html=True)

# ── Definición de pasos ────────────────────────────────────────────────────────
PASOS = [
    {
        "id": "p01", "num": "01", "ico": "⚙️",
        "nombre": "Configuración",
        "desc": "Carga .env y crea engine SQLAlchemy",
        "script": "scripts/01_configuracion.py",
        "args": [],
    },
    {
        "id": "p02", "num": "02", "ico": "📥",
        "nombre": "Recolección",
        "desc": "Lee CSVs de muestra o raw",
        "script": "scripts/02_recoleccion_datos.py",
        "args": [],
    },
    {
        "id": "p03", "num": "03", "ico": "🧹",
        "nombre": "Limpieza",
        "desc": "Limpia datos y genera dataset_modelo.csv",
        "script": "scripts/03_limpieza_datos.py",
        "args": ["--solo-ejemplo"],
    },
    {
        "id": "p04", "num": "04", "ico": "🗃️",
        "nombre": "SQL Server",
        "desc": "Inserta datos en las 3 tablas principales",
        "script": "scripts/04_integracion_sql_server.py",
        "args": [],
    },
    {
        "id": "p05", "num": "05", "ico": "📈",
        "nombre": "Visualizaciones",
        "desc": "Genera 13 gráficos PNG del AED",
        "script": "scripts/07_visualizaciones.py",
        "args": [],
    },
    {
        "id": "p06", "num": "06", "ico": "🤖",
        "nombre": "Entrenamiento",
        "desc": "Compara 4 modelos y guarda el mejor .pkl",
        "script": "scripts/05_entrenamiento_modelo.py",
        "args": [],
    },
    {
        "id": "p07", "num": "07", "ico": "🔮",
        "nombre": "Predicciones",
        "desc": "Genera 910 predicciones y las guarda en SQL",
        "script": "scripts/06_generar_predicciones.py",
        "args": [],
    },
]

# ── Session state ─────────────────────────────────────────────────────────────
if "ps" not in st.session_state:
    st.session_state.ps = {
        p["id"]: {"estado": "pend", "dur": None, "log": "", "rc": None}
        for p in PASOS
    }

def estado_clase(pid):
    e = st.session_state.ps[pid]["estado"]
    return {"pend": "n-pend", "run": "n-run", "ok": "n-ok", "err": "n-err"}.get(e, "n-pend")

def estado_ico(pid):
    e = st.session_state.ps[pid]["estado"]
    return {"pend": "⬜", "run": "🔄", "ok": "✅", "err": "❌"}.get(e, "⬜")

def estado_label(pid):
    e = st.session_state.ps[pid]["estado"]
    dur = st.session_state.ps[pid]["dur"]
    if e == "pend": return "Pendiente"
    if e == "run":  return "Ejecutando…"
    if e == "ok":   return f"OK · {dur:.1f}s"
    if e == "err":  return f"Error · {dur:.1f}s"
    return ""

def nodo_html(p):
    pid = p["id"]
    cls = estado_clase(pid)
    ico = estado_ico(pid)
    lbl = estado_label(pid)
    dur = st.session_state.ps[pid]["dur"]
    dur_str = f"{dur:.1f}s" if dur else ""
    return f"""
<div class="siaq-node {cls}">
  <div class="num">{p['num']}</div>
  <div class="ico">{p['ico']}</div>
  <div class="name">{p['nombre']}</div>
  <div class="info">{ico} {lbl}</div>
  {f'<div class="dur">{dur_str}</div>' if dur_str else ''}
</div>"""

def render_diagrama():
    row1 = PASOS[:4]
    row2 = PASOS[4:]

    fila1 = '<span class="siaq-arrow">→</span>'.join(nodo_html(p) for p in row1)
    fila2 = '<span class="siaq-arrow">→</span>'.join(nodo_html(p) for p in row2)

    html = f"""
<div class="siaq-pipeline">
  <div style="text-align:center; color:#475569; font-size:11px; letter-spacing:2px;
              text-transform:uppercase; margin-bottom:20px;">
    Flujo de datos — Pipeline SIAQ
  </div>
  <div class="siaq-row">{fila1}</div>
  <div class="siaq-connector">↓</div>
  <div class="siaq-row" style="justify-content:flex-start; padding-left:calc(50% - 340px);">
    {fila2}
  </div>
</div>"""
    st.markdown(html, unsafe_allow_html=True)

def ejecutar_paso(paso, diagrama_placeholder):
    pid = paso["id"]
    script = ROOT / paso["script"]
    args   = paso.get("args", [])

    st.session_state.ps[pid]["estado"] = "run"
    st.session_state.ps[pid]["log"]    = ""

    with diagrama_placeholder:
        render_diagrama()

    t0  = time.time()
    env = {**os.environ, "PYTHONUTF8": "1"}
    cmd = [sys.executable, str(script)] + args

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            env=env,
            timeout=180,
        )
        dur = time.time() - t0
        output = (proc.stdout + "\n" + proc.stderr).strip()
        rc     = proc.returncode

        st.session_state.ps[pid]["estado"] = "ok" if rc == 0 else "err"
        st.session_state.ps[pid]["dur"]    = dur
        st.session_state.ps[pid]["log"]    = output
        st.session_state.ps[pid]["rc"]     = rc

    except subprocess.TimeoutExpired:
        dur = time.time() - t0
        st.session_state.ps[pid]["estado"] = "err"
        st.session_state.ps[pid]["dur"]    = dur
        st.session_state.ps[pid]["log"]    = "⏱ Timeout: el script tardó más de 3 minutos."
        st.session_state.ps[pid]["rc"]     = -1

    except Exception as ex:
        dur = time.time() - t0
        st.session_state.ps[pid]["estado"] = "err"
        st.session_state.ps[pid]["dur"]    = dur
        st.session_state.ps[pid]["log"]    = f"Error al lanzar el script:\n{ex}"
        st.session_state.ps[pid]["rc"]     = -1

    with diagrama_placeholder:
        render_diagrama()


# ── UI ────────────────────────────────────────────────────────────────────────
st.markdown("## ⚙️ Pipeline de datos — SIAQ")
st.caption(
    "Visualiza y ejecuta cada etapa del pipeline: "
    "desde la carga de datos hasta la generación de predicciones en SQL Server."
)

# Diagrama (placeholder para actualizar en tiempo real)
diagrama_ph = st.empty()
with diagrama_ph:
    render_diagrama()

# Leyenda de colores
leg1, leg2, leg3, leg4, _ = st.columns([1, 1, 1, 1, 5])
leg1.markdown("⬜ Pendiente")
leg2.markdown("🔄 Ejecutando")
leg3.markdown("✅ Completado")
leg4.markdown("❌ Error")

st.divider()

# ── Panel de control ──────────────────────────────────────────────────────────
st.markdown("### 🎮 Panel de control")

# Botón global
col_run_all, col_reset, _ = st.columns([2, 2, 6])

with col_run_all:
    if st.button("▶ Ejecutar pipeline completo", use_container_width=True):
        log_ph = st.empty()
        for paso in PASOS:
            with log_ph:
                st.info(f"⏳ Ejecutando paso {paso['num']}: **{paso['nombre']}**…")
            ejecutar_paso(paso, diagrama_ph)
            pid = paso["id"]
            if st.session_state.ps[pid]["estado"] == "err":
                with log_ph:
                    st.error(f"❌ Error en **{paso['nombre']}**. Pipeline detenido.")
                break
        else:
            with log_ph:
                st.success("✅ Pipeline completado exitosamente.")

with col_reset:
    if st.button("🔄 Reiniciar estados", use_container_width=True):
        for p in PASOS:
            st.session_state.ps[p["id"]] = {
                "estado": "pend", "dur": None, "log": "", "rc": None
            }
        st.rerun()

st.divider()

# ── Pasos individuales ────────────────────────────────────────────────────────
st.markdown("### 🔧 Ejecución paso a paso")

for i, paso in enumerate(PASOS):
    pid    = paso["id"]
    pstate = st.session_state.ps[pid]
    estado = pstate["estado"]

    # Color del expander según estado
    ico_exp = {"pend": "⬜", "run": "🔄", "ok": "✅", "err": "❌"}.get(estado, "⬜")

    with st.expander(
        f"{ico_exp} Paso {paso['num']} — {paso['nombre']}  ·  {paso['desc']}",
        expanded=(estado in ("run", "err")),
    ):
        col_info, col_btn = st.columns([5, 2])

        with col_info:
            st.caption(f"**Script:** `{paso['script']}`")
            if paso.get("args"):
                st.caption(f"**Args:** `{' '.join(paso['args'])}`")
            if estado == "ok":
                st.success(f"Completado en {pstate['dur']:.1f} segundos")
            elif estado == "err":
                st.error(f"Error (código {pstate['rc']}) · {pstate['dur']:.1f}s")
            elif estado == "pend":
                st.info("Pendiente de ejecución")

        with col_btn:
            btn_label = {
                "pend": f"▶ Ejecutar",
                "run":  "⏳ Corriendo…",
                "ok":   "🔁 Re-ejecutar",
                "err":  "🔁 Reintentar",
            }.get(estado, "▶ Ejecutar")

            disabled = (estado == "run")
            if st.button(btn_label, key=f"btn_{pid}", disabled=disabled, use_container_width=True):
                ejecutar_paso(paso, diagrama_ph)
                st.rerun()

        # Log output
        if pstate["log"]:
            st.markdown("**Salida:**")
            # Colorear líneas clave
            lines = pstate["log"].split("\n")
            log_html_lines = []
            for ln in lines:
                ln_esc = ln.replace("<", "&lt;").replace(">", "&gt;")
                if any(k in ln.lower() for k in ["error", "traceback", "exception", "failed"]):
                    log_html_lines.append(f'<span style="color:#EF4444">{ln_esc}</span>')
                elif any(k in ln.lower() for k in ["ok", "✅", "completado", "éxito", "guardado", "insertado"]):
                    log_html_lines.append(f'<span style="color:#10B981">{ln_esc}</span>')
                elif any(k in ln.lower() for k in ["warning", "advertencia", "warn"]):
                    log_html_lines.append(f'<span style="color:#F59E0B">{ln_esc}</span>')
                elif any(k in ln.lower() for k in ["info", "|", "→", "paso"]):
                    log_html_lines.append(f'<span style="color:#60a5fa">{ln_esc}</span>')
                else:
                    log_html_lines.append(ln_esc)

            log_html = "<br>".join(log_html_lines)
            st.markdown(
                f'<div class="log-box">{log_html}</div>',
                unsafe_allow_html=True,
            )

# ── Resumen de estado ─────────────────────────────────────────────────────────
st.divider()
st.markdown("### 📋 Resumen")

resumen = []
for p in PASOS:
    ps = st.session_state.ps[p["id"]]
    resumen.append({
        "Paso":   f"{p['num']} — {p['nombre']}",
        "Estado": {"pend": "⬜ Pendiente", "run": "🔄 Ejecutando",
                   "ok": "✅ Completado", "err": "❌ Error"}.get(ps["estado"], "—"),
        "Tiempo": f"{ps['dur']:.1f}s" if ps["dur"] else "—",
        "Script": p["script"],
    })

import pandas as pd
st.dataframe(
    pd.DataFrame(resumen),
    hide_index=True,
    use_container_width=True,
    column_config={
        "Paso":   st.column_config.TextColumn("Paso", width=200),
        "Estado": st.column_config.TextColumn("Estado", width=130),
        "Tiempo": st.column_config.TextColumn("Tiempo", width=80),
        "Script": st.column_config.TextColumn("Script"),
    },
)
