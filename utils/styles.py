"""
Componentes visuales compartidos para la interfaz Streamlit de SIAQ.

Este módulo concentra estilos y pequeños bloques HTML reutilizables para
mantener una identidad visual consistente sin duplicar CSS en cada página.
"""

from __future__ import annotations

from html import escape

import streamlit as st


PRIMARY = "#910048"
PRIMARY_DARK = "#6f0038"
NAVY = "#002d72"
INK = "#172033"
MUTED = "#667085"
SURFACE = "#ffffff"
PAGE_BG = "#f3f6fb"

CATEGORY_COLORS = {
    "Buena": "#2f9e44",
    "Moderada": "#d97706",
    "Mala": "#ea580c",
    "Muy mala": "#dc2626",
    "Peligrosa": "#7c3aed",
}

CATEGORY_ICONS = {
    "Buena": "●",
    "Moderada": "●",
    "Mala": "●",
    "Muy mala": "●",
    "Peligrosa": "●",
}


BASE_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {{
    --siaq-primary: {PRIMARY};
    --siaq-primary-dark: {PRIMARY_DARK};
    --siaq-navy: {NAVY};
    --siaq-ink: {INK};
    --siaq-muted: {MUTED};
    --siaq-surface: {SURFACE};
    --siaq-bg: {PAGE_BG};
    --siaq-border: #d9e2ef;
}}

html, body, [class*="css"] {{
    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}}

.stApp {{
    background:
        radial-gradient(circle at top left, rgba(0,45,114,0.08), transparent 28rem),
        linear-gradient(180deg, #f7f9fd 0%, var(--siaq-bg) 100%);
    color: var(--siaq-ink);
}}

.block-container {{
    padding-top: 1.2rem;
    padding-bottom: 2.5rem;
    max-width: 1280px;
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #061b3f 0%, #09285b 48%, #3d0630 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.08);
}}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div {{
    color: rgba(255,255,255,0.82) !important;
}}

[data-testid="stSidebarNav"] a {{
    border-radius: 10px;
    color: #ffffff !important;
    margin: 0.16rem 0.55rem;
    padding: 0.55rem 0.75rem;
    font-weight: 700;
}}

[data-testid="stSidebarNav"] a:hover {{
    background: rgba(255,255,255,0.12) !important;
}}

[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background: rgba(255,255,255,0.18) !important;
    border: 1px solid rgba(255,255,255,.16);
}}

h1, h2, h3, h4 {{
    color: var(--siaq-ink);
    letter-spacing: 0;
}}

label,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] > div {{
    color: #27364f !important;
    font-weight: 600 !important;
}}

[data-baseweb="select"] > div,
input,
textarea {{
    background: #ffffff !important;
    color: var(--siaq-ink) !important;
    border: 1px solid #cfd8e6 !important;
    border-radius: 10px !important;
}}

[data-baseweb="select"] span {{
    color: var(--siaq-ink) !important;
}}

[data-baseweb="popover"], [data-baseweb="menu"], ul[role="listbox"] {{
    background: #ffffff !important;
    border-radius: 10px !important;
}}

li[role="option"] {{
    background: #ffffff !important;
    color: var(--siaq-ink) !important;
}}

li[role="option"]:hover,
li[aria-selected="true"] {{
    background: #fff0f6 !important;
    color: var(--siaq-primary) !important;
}}

.stButton > button,
.stDownloadButton > button {{
    border: 0 !important;
    border-radius: 10px !important;
    background: var(--siaq-primary) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    min-height: 2.55rem;
    box-shadow: 0 8px 22px rgba(145, 0, 72, 0.16);
    transition: transform .18s ease, box-shadow .18s ease, background .18s ease;
}}

.stButton > button:hover,
.stDownloadButton > button:hover {{
    background: var(--siaq-primary-dark) !important;
    box-shadow: 0 12px 28px rgba(145, 0, 72, 0.24);
    transform: translateY(-1px);
}}

[data-testid="stMetric"] {{
    background: var(--siaq-surface);
    border: 1px solid var(--siaq-border);
    border-radius: 12px;
    padding: 18px 18px 16px;
    box-shadow: 0 10px 28px rgba(16, 24, 40, 0.06);
    border-left: 4px solid var(--siaq-primary);
}}

[data-testid="stMetricValue"] {{
    color: var(--siaq-primary) !important;
    font-weight: 800 !important;
}}

[data-testid="stMetricLabel"] {{
    color: var(--siaq-muted) !important;
    font-weight: 600 !important;
}}

[data-testid="stExpander"] {{
    background: #ffffff !important;
    border: 1px solid var(--siaq-border) !important;
    border-radius: 12px !important;
    box-shadow: 0 8px 22px rgba(16, 24, 40, 0.04);
}}

[data-testid="stDataFrame"] {{
    border-radius: 12px !important;
    overflow: hidden;
}}

hr {{
    border-color: #dfe7f2 !important;
}}

.siaq-sidebar-brand {{
    padding: 22px 12px 18px;
    text-align: center;
}}

.siaq-logo {{
    width: 58px;
    height: 58px;
    margin: 0 auto 12px;
    border-radius: 16px;
    display: grid;
    place-items: center;
    background: rgba(255,255,255,0.13);
    border: 1px solid rgba(255,255,255,0.18);
    font-size: 1.8rem;
}}

.siaq-brand-title {{
    color: #ffffff;
    font-size: 1.1rem;
    font-weight: 800;
    letter-spacing: .08em;
}}

.siaq-brand-subtitle {{
    color: rgba(255,255,255,.68);
    font-size: .76rem;
    line-height: 1.45;
    margin-top: 7px;
}}

.siaq-sidebar-line {{
    height: 1px;
    background: rgba(255,255,255,.14);
    margin: 0 10px 16px;
}}

.hero-panel {{
    background:
        linear-gradient(135deg, rgba(0,45,114,.97), rgba(83,5,59,.94)),
        linear-gradient(45deg, rgba(255,255,255,.08), rgba(255,255,255,0));
    border-radius: 18px;
    padding: 34px 34px;
    color: #ffffff;
    box-shadow: 0 18px 45px rgba(0, 45, 114, .22);
    border: 1px solid rgba(255,255,255,.12);
    margin-bottom: 22px;
}}

.hero-panel h1 {{
    color: #ffffff;
    font-size: 2.15rem;
    line-height: 1.12;
    margin: 0 0 10px;
}}

.hero-panel p {{
    color: rgba(255,255,255,.82);
    max-width: 760px;
    line-height: 1.65;
    margin: 0;
}}

.eyebrow {{
    color: #facc15;
    font-size: .74rem;
    font-weight: 800;
    letter-spacing: .12em;
    text-transform: uppercase;
    margin-bottom: 10px;
}}

.section-title {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 28px 0 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid #dce5f1;
}}

.section-title span {{
    width: 30px;
    height: 30px;
    display: grid;
    place-items: center;
    border-radius: 9px;
    background: #fff0f6;
    color: var(--siaq-primary);
    font-weight: 800;
}}

.section-title h3 {{
    margin: 0;
    font-size: 1.05rem;
    font-weight: 800;
}}

.info-box,
.tip-box,
.success-box,
.warning-box {{
    border-radius: 12px;
    padding: 15px 17px;
    margin: 12px 0;
    line-height: 1.6;
    font-size: .9rem;
    border: 1px solid;
}}

.info-box {{
    background: #eef6ff;
    border-color: #bfdbfe;
    color: #1e3a5f;
}}

.tip-box {{
    background: #fffbeb;
    border-color: #fde68a;
    color: #713f12;
}}

.success-box {{
    background: #ecfdf3;
    border-color: #bbf7d0;
    color: #14532d;
}}

.warning-box {{
    background: #fff7ed;
    border-color: #fed7aa;
    color: #7c2d12;
}}

.feature-card,
.chart-card,
.soft-card {{
    background: #ffffff;
    border: 1px solid var(--siaq-border);
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 10px 26px rgba(16, 24, 40, .05);
    height: 100%;
}}

.feature-card h4,
.chart-card h4,
.soft-card h4 {{
    margin: 0 0 8px;
    color: var(--siaq-ink);
    font-size: .98rem;
    font-weight: 800;
}}

.feature-card p,
.chart-card p,
.soft-card p {{
    margin: 0;
    color: var(--siaq-muted);
    font-size: .86rem;
    line-height: 1.55;
}}

.pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 999px;
    padding: 5px 11px;
    background: #ffffff;
    border: 1px solid #dde6f2;
    color: #344054;
    font-size: .78rem;
    font-weight: 700;
    margin: 3px 5px 3px 0;
}}

.result-card {{
    border-radius: 16px;
    padding: 26px 22px;
    text-align: center;
    border: 2px solid;
    background: #ffffff;
    box-shadow: 0 14px 34px rgba(16, 24, 40, .08);
}}

.result-title {{
    font-size: 1.8rem;
    font-weight: 800;
    margin: 8px 0 4px;
}}

.prob-row {{
    margin: 10px 0;
}}

.prob-label {{
    display: flex;
    justify-content: space-between;
    color: #475467;
    font-size: .82rem;
    font-weight: 700;
    margin-bottom: 5px;
}}

.prob-track {{
    height: 10px;
    background: #e5ebf3;
    border-radius: 999px;
    overflow: hidden;
}}

.prob-fill {{
    height: 100%;
    border-radius: 999px;
}}

.pipeline-grid {{
    display: grid;
    grid-template-columns: repeat(7, minmax(92px, 1fr));
    gap: 10px;
    margin: 12px 0;
}}

.pipeline-node {{
    background: #ffffff;
    border: 1px solid #dfe7f2;
    border-radius: 12px;
    padding: 13px 10px;
    text-align: center;
    min-height: 118px;
    box-shadow: 0 8px 20px rgba(16, 24, 40, .05);
}}

.pipeline-node strong {{
    display: block;
    color: var(--siaq-ink);
    font-size: .78rem;
    margin-top: 4px;
}}

.pipeline-node small {{
    color: var(--siaq-muted);
    font-size: .68rem;
}}

.state-pend {{ border-color: #cbd5e1; }}
.state-run {{ border-color: #f59e0b; background: #fffbeb; }}
.state-ok {{ border-color: #22c55e; background: #f0fdf4; }}
.state-err {{ border-color: #ef4444; background: #fef2f2; }}

.log-box {{
    background: #111827;
    color: #cbd5e1;
    border-radius: 12px;
    padding: 14px 16px;
    font-family: Consolas, 'Courier New', monospace;
    font-size: .78rem;
    line-height: 1.55;
    max-height: 280px;
    overflow: auto;
    white-space: pre-wrap;
    border: 1px solid #253044;
}}

.stCheckbox {{
    background: rgba(255,255,255,.72);
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 8px 12px;
}}

.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible {{
    outline: 3px solid rgba(250, 204, 21, .75) !important;
    outline-offset: 3px !important;
}}

.bento-grid {{
    display: grid;
    grid-template-columns: repeat(12, 1fr);
    gap: 14px;
    margin: 14px 0 22px;
}}

.bento-card {{
    grid-column: span 4;
    min-height: 160px;
    border-radius: 18px;
    padding: 20px;
    background: rgba(255,255,255,.86);
    border: 1px solid rgba(217,226,239,.95);
    box-shadow: 0 18px 42px rgba(16,24,40,.07);
    backdrop-filter: blur(10px);
}}

.bento-card.wide {{
    grid-column: span 8;
}}

.bento-card.full {{
    grid-column: span 12;
}}

.bento-kicker {{
    color: var(--siaq-primary);
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .1em;
    text-transform: uppercase;
    margin-bottom: 8px;
}}

.bento-card h4 {{
    margin: 0 0 10px;
    color: var(--siaq-ink);
    font-size: 1.05rem;
    font-weight: 850;
}}

.bento-card p,
.bento-card li {{
    color: var(--siaq-muted);
    font-size: .88rem;
    line-height: 1.58;
}}

.bento-card ul {{
    margin: 0;
    padding-left: 1rem;
}}

.mini-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 999px;
    background: #fff0f6;
    border: 1px solid #ffd6e8;
    color: var(--siaq-primary);
    padding: 5px 10px;
    font-size: .75rem;
    font-weight: 800;
    margin: 4px 6px 4px 0;
}}

.phase-track {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin: 14px 0 22px;
}}

.phase-card {{
    position: relative;
    border-radius: 16px;
    padding: 18px;
    background: #ffffff;
    border: 1px solid var(--siaq-border);
    box-shadow: 0 14px 32px rgba(16,24,40,.055);
}}

.phase-num {{
    width: 34px;
    height: 34px;
    display: grid;
    place-items: center;
    border-radius: 11px;
    background: #eff6ff;
    color: var(--siaq-navy);
    font-weight: 850;
    margin-bottom: 10px;
}}

.phase-card h4 {{
    margin: 0 0 7px;
    color: var(--siaq-ink);
    font-size: .96rem;
    font-weight: 850;
}}

.phase-card p {{
    margin: 0;
    color: var(--siaq-muted);
    font-size: .83rem;
    line-height: 1.5;
}}

.live-flow {{
    display: grid;
    grid-template-columns: repeat(7, minmax(108px, 1fr));
    gap: 12px;
    align-items: stretch;
    margin: 16px 0 8px;
}}

.live-step {{
    border-radius: 18px;
    padding: 46px 12px 14px;
    border: 1px solid #dbe4f0;
    background: #ffffff;
    box-shadow: 0 12px 28px rgba(16,24,40,.055);
    min-height: 154px;
    position: relative;
    overflow: hidden;
}}

.live-step::before {{
    content: "";
    position: absolute;
    top: 14px;
    left: 14px;
    width: 30px;
    height: 30px;
    border-radius: 11px;
    background: linear-gradient(135deg, #94a3b8, #cbd5e1);
    box-shadow: inset 0 0 0 1px rgba(255,255,255,.45);
}}

.live-step::after {{
    content: "";
    position: absolute;
    top: 28px;
    right: -8px;
    width: 18px;
    height: 2px;
    background: #cbd5e1;
}}

.live-step:last-child::after {{
    display: none;
}}

.live-step.done::before {{ background: linear-gradient(135deg, #22c55e, #14b8a6); }}
.live-step.active::before {{ background: linear-gradient(135deg, #f59e0b, #fb7185); }}
.live-step.error::before {{ background: linear-gradient(135deg, #ef4444, #be123c); }}

.live-step.done {{
    background: linear-gradient(180deg, #f0fdf4, #ffffff);
    border-color: #bbf7d0;
}}

.live-step.active {{
    background: linear-gradient(180deg, #fffbeb, #ffffff);
    border-color: #fde68a;
    box-shadow: 0 16px 34px rgba(245,158,11,.16);
}}

.live-step.error {{
    background: linear-gradient(180deg, #fef2f2, #ffffff);
    border-color: #fecaca;
}}

.live-step small {{
    display: block;
    color: var(--siaq-muted);
    font-size: .68rem;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
}}

.live-step strong {{
    display: block;
    margin: 6px 0;
    color: var(--siaq-ink);
    font-size: .86rem;
    font-weight: 850;
}}

.live-step span {{
    display: block;
    color: #667085;
    font-size: .74rem;
    line-height: 1.4;
}}

.live-status {{
    margin-top: 9px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 999px;
    padding: 4px 8px;
    background: #f8fafc;
    color: #475467;
    font-size: .68rem;
    font-weight: 800;
}}

.flow-summary {{
    border-radius: 20px;
    padding: 18px 20px;
    background: linear-gradient(135deg, #f8fbff, #fff5fb);
    border: 1px solid #dfe7f2;
    color: #344054;
    margin: 12px 0 18px;
}}

.flow-summary strong {{
    color: var(--siaq-ink);
}}

@media (max-width: 900px) {{
.hero-panel {{
        padding: 26px 22px;
    }}
    .hero-panel h1 {{
        font-size: 1.65rem;
    }}
    .pipeline-grid {{
        grid-template-columns: repeat(2, minmax(120px, 1fr));
    }}
    .product-shell,
    .problem-solution,
    .execution-grid,
    .metric-strip {{
        grid-template-columns: 1fr;
    }}
    .bento-grid,
    .phase-track,
    .live-flow {{
        grid-template-columns: 1fr;
    }}
    .bento-card,
    .bento-card.wide,
    .bento-card.full {{
        grid-column: span 1;
    }}
}}

.product-shell {{
    display: grid;
    grid-template-columns: minmax(0, 1.15fr) minmax(340px, .85fr);
    gap: 18px;
    align-items: stretch;
    margin: 10px 0 22px;
}}

.showcase-hero {{
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    min-height: 310px;
    padding: 34px 36px;
    color: #ffffff;
    background:
        radial-gradient(circle at 88% 16%, rgba(250,204,21,.24), transparent 16rem),
        radial-gradient(circle at 78% 76%, rgba(59,130,246,.22), transparent 18rem),
        linear-gradient(135deg, #11266e 0%, #4c1d95 48%, #9b174e 100%);
    border: 1px solid rgba(255,255,255,.16);
    box-shadow: 0 26px 60px rgba(47,37,118,.24);
}}

.showcase-hero::after {{
    content: "";
    position: absolute;
    right: -70px;
    bottom: -80px;
    width: 330px;
    height: 190px;
    opacity: .28;
    background:
        linear-gradient(90deg, transparent 0 10%, rgba(255,255,255,.75) 10% 11%, transparent 11% 100%),
        linear-gradient(0deg, rgba(255,255,255,.72) 0 8%, transparent 8% 100%);
    background-size: 56px 80px, 100% 42px;
    transform: skewX(-12deg);
}}

.showcase-hero h1 {{
    color: #ffffff;
    max-width: 720px;
    font-size: 2.45rem;
    line-height: 1.13;
    margin: 0 0 16px;
}}

.showcase-hero p {{
    color: rgba(255,255,255,.87);
    max-width: 760px;
    line-height: 1.64;
    font-size: .98rem;
    margin: 0;
}}

.hero-actions {{
    margin-top: 22px;
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
}}

.hero-chip {{
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 7px 12px;
    color: #ffffff;
    background: rgba(255,255,255,.13);
    border: 1px solid rgba(255,255,255,.18);
    font-size: .78rem;
    font-weight: 800;
}}

.glass-panel {{
    border-radius: 22px;
    background:
        linear-gradient(180deg, rgba(255,255,255,.94), rgba(255,255,255,.78));
    border: 1px solid rgba(217,226,239,.95);
    box-shadow: 0 22px 52px rgba(16,24,40,.10);
    padding: 20px;
}}

.glass-panel h3 {{
    font-size: 1.18rem;
    margin: 0 0 12px;
}}

.mini-flow {{
    display: grid;
    gap: 9px;
}}

.mini-flow-row {{
    display: grid;
    grid-template-columns: 38px minmax(0, 1fr) auto;
    gap: 10px;
    align-items: center;
    padding: 10px;
    border-radius: 14px;
    background: #f8fbff;
    border: 1px solid #e2e8f0;
}}

.mini-flow-ico {{
    width: 38px;
    height: 38px;
    display: grid;
    place-items: center;
    border-radius: 12px;
    color: #ffffff;
    font-weight: 900;
    background: linear-gradient(135deg, #2f80ed, var(--siaq-primary));
}}

.mini-flow-row strong {{
    display: block;
    color: var(--siaq-ink);
    font-size: .84rem;
}}

.mini-flow-row span {{
    color: var(--siaq-muted);
    font-size: .74rem;
}}

.mini-flow-tag {{
    border-radius: 999px;
    padding: 4px 8px;
    background: #fff0f6;
    color: var(--siaq-primary);
    font-size: .68rem;
    font-weight: 850;
}}

.metric-strip {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin: 18px 0 28px;
}}

.metric-card {{
    position: relative;
    overflow: hidden;
    min-height: 112px;
    border-radius: 18px;
    padding: 18px 18px 16px;
    background: #ffffff;
    border: 1px solid #dfe7f2;
    box-shadow: 0 16px 34px rgba(16,24,40,.07);
}}

.metric-card::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 16px;
    bottom: 16px;
    width: 4px;
    border-radius: 999px;
    background: linear-gradient(180deg, #2f80ed, var(--siaq-primary));
}}

.metric-card span {{
    display: block;
    color: var(--siaq-muted);
    font-size: .82rem;
    font-weight: 700;
}}

.metric-card strong {{
    display: block;
    color: var(--siaq-primary);
    font-size: 1.75rem;
    line-height: 1.1;
    margin-top: 12px;
    font-weight: 900;
}}

.problem-solution {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin: 16px 0 24px;
}}

.story-card {{
    min-height: 220px;
    border-radius: 22px;
    padding: 24px;
    background: linear-gradient(180deg, #ffffff, #fbf7ff);
    border: 1px solid #dfe7f2;
    box-shadow: 0 18px 42px rgba(16,24,40,.075);
    overflow: hidden;
    position: relative;
}}

.story-card.solution::after {{
    content: "";
    position: absolute;
    right: 0;
    bottom: 0;
    width: 46%;
    height: 90px;
    opacity: .36;
    background: linear-gradient(135deg, transparent 22%, #2f80ed 23% 26%, transparent 27% 43%, #7c3aed 44% 47%, transparent 48%);
}}

.story-card h4 {{
    margin: 14px 0 12px;
    font-size: 1.24rem;
    line-height: 1.28;
    color: var(--siaq-ink);
}}

.story-card p {{
    color: var(--siaq-muted);
    line-height: 1.6;
    margin: 0 0 14px;
}}

.side-note {{
    border-radius: 18px;
    padding: 16px;
    background: #f8fbff;
    border: 1px solid #dfe7f2;
    color: var(--siaq-muted);
    line-height: 1.55;
    font-size: .86rem;
}}

.execution-card {{
    border-radius: 22px;
    padding: 20px;
    background: #ffffff;
    border: 1px solid #dfe7f2;
    box-shadow: 0 18px 42px rgba(16,24,40,.07);
}}

.execution-grid {{
    display: grid;
    grid-template-columns: minmax(260px, .7fr) minmax(0, 1.3fr);
    gap: 18px;
    align-items: stretch;
    margin: 16px 0 22px;
}}

.operator-panel {{
    min-height: 220px;
    border-radius: 20px;
    padding: 20px;
    background:
        radial-gradient(circle at 78% 28%, rgba(145,0,72,.14), transparent 10rem),
        linear-gradient(180deg, #eef6ff, #ffffff);
    border: 1px solid #dbeafe;
}}

.operator-figure {{
    width: 135px;
    height: 120px;
    margin: 12px auto;
    border-radius: 28px 28px 12px 12px;
    background:
        linear-gradient(#172033 0 0) 64px 22px / 42px 14px no-repeat,
        linear-gradient(#2f80ed 0 0) 54px 44px / 54px 42px no-repeat,
        linear-gradient(#f59e0b 0 0) 75px 80px / 50px 10px no-repeat,
        linear-gradient(#64748b 0 0) 20px 94px / 104px 8px no-repeat,
        linear-gradient(135deg, #dbeafe, #ede9fe);
}}
</style>
"""


def apply_theme() -> None:
    """Aplica los estilos globales de la interfaz."""
    st.markdown(BASE_CSS, unsafe_allow_html=True)


def sidebar_brand(subtitle: str = "Sistema Inteligente de Análisis de Calidad del Aire") -> None:
    """Renderiza la marca común del menú lateral."""
    st.sidebar.markdown(
        f"""
        <div class="siaq-sidebar-brand">
            <div class="siaq-logo">☁</div>
            <div class="siaq-brand-title">SIAQ</div>
            <div class="siaq-brand-subtitle">{escape(subtitle)}</div>
        </div>
        <div class="siaq-sidebar-line"></div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.caption("UIDE · Maestría en Ciencia de Datos e IA")
    st.sidebar.caption("Irene Michelle Lozano Bayas · 2026")


def hero(title: str, body: str, eyebrow: str = "Proyecto académico UIDE 2026") -> None:
    """Muestra una cabecera principal con énfasis visual."""
    st.markdown(
        f"""
        <section class="hero-panel">
            <div class="eyebrow">{escape(eyebrow)}</div>
            <h1>{escape(title)}</h1>
            <p>{body}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def section(title: str, icon: str = "•") -> None:
    """Muestra un encabezado de sección homogéneo."""
    st.markdown(
        f"""
        <div class="section-title">
            <span>{escape(icon)}</span>
            <h3>{escape(title)}</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )


def box(kind: str, text: str) -> None:
    """Renderiza un bloque informativo; kind: info, tip, success o warning."""
    css_class = {
        "info": "info-box",
        "tip": "tip-box",
        "success": "success-box",
        "warning": "warning-box",
    }.get(kind, "info-box")
    st.markdown(f'<div class="{css_class}">{text}</div>', unsafe_allow_html=True)


def card(title: str, text: str, icon: str = "") -> None:
    """Renderiza una tarjeta informativa reutilizable."""
    prefix = f"{escape(icon)} " if icon else ""
    st.markdown(
        f"""
        <div class="feature-card">
            <h4>{prefix}{escape(title)}</h4>
            <p>{text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def category_pill(name: str, count: int | None = None, percent: float | None = None) -> str:
    """Devuelve una etiqueta HTML para una categoría de calidad del aire."""
    color = CATEGORY_COLORS.get(name, "#64748b")
    suffix = ""
    if count is not None:
        suffix += f": <strong>{count}</strong>"
    if percent is not None:
        suffix += f" ({percent:.1f}%)"
    return (
        '<span class="pill">'
        f'<span style="color:{color};font-size:1rem">●</span>'
        f'{escape(str(name))}{suffix}'
        "</span>"
    )


def probability_bar(label: str, value: float, color: str, marker: str = "") -> str:
    """Devuelve una barra de probabilidad para resultados del modelo."""
    safe_value = max(0.0, min(1.0, float(value)))
    return f"""
    <div class="prob-row">
        <div class="prob-label">
            <span>{escape(label)} {escape(marker)}</span>
            <span>{safe_value:.1%}</span>
        </div>
        <div class="prob-track">
            <div class="prob-fill" style="width:{safe_value * 100:.1f}%;background:{color};"></div>
        </div>
    </div>
    """
