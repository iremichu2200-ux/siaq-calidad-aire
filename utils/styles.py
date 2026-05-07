"""
Shared CSS for all SIAQ Streamlit pages.
Uses Google Fonts @import (reliable inside <style>).
Replaces Font Awesome with emoji for reliability.
"""

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

/* ── Base ── */
html, body, [class*="css"] { font-family: 'Poppins', sans-serif !important; }
.main { background: #f4f6f9 !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #002d72 0%, #001a44 100%) !important;
}
[data-testid="stSidebar"] * { color: rgba(255,255,255,0.75) !important; }
[data-testid="stSidebar"] strong { color: #ffffff !important; }
[data-testid="stSidebar"] .stMarkdown h3 { color: #ffffff !important; }
[data-testid="stSidebarNav"] a span { color: #ffffffcc !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,0.1) !important; }

/* ── CRITICAL: Widget label visibility ── */
label,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] > div,
.stSlider > label,
.stSelectbox > label,
.stMultiSelect > label {
    color: #2d3748 !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
}

/* ── CRITICAL: Selectbox light theme ── */
[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #1a202c !important;
    border: 1.5px solid #cbd5e0 !important;
    border-radius: 8px !important;
}
[data-baseweb="select"] svg { fill: #718096 !important; }
[data-baseweb="select"] span { color: #1a202c !important; }
[data-baseweb="popover"] { background: #ffffff !important; }
[data-baseweb="menu"]   { background: #ffffff !important; }
ul[role="listbox"]      { background: #ffffff !important; border: 1px solid #e2e8f0 !important; border-radius: 8px !important; }
li[role="option"]       { background: #ffffff !important; color: #1a202c !important; }
li[role="option"]:hover,
li[aria-selected="true"] { background: #fce4ee !important; color: #910048 !important; }

/* ── Input fields ── */
input, textarea {
    background: #ffffff !important;
    color: #1a202c !important;
    border-color: #cbd5e0 !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: white; border-radius: 12px; padding: 20px;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    border-left: 4px solid #910048;
}
[data-testid="stMetricValue"] { color: #910048 !important; font-size: 1.8rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #718096 !important; font-size: 0.85rem !important; }
[data-testid="stMetricDelta"] { color: #38a169 !important; }

/* ── Buttons ── */
.stButton > button {
    background: #910048 !important; color: white !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; font-family: 'Poppins', sans-serif !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #7a003c !important;
    box-shadow: 0 4px 12px rgba(145,0,72,0.35) !important;
    transform: translateY(-1px) !important;
}
.stDownloadButton > button { background: #002d72 !important; }
.stDownloadButton > button:hover { background: #001a44 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: white !important; border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary { color: #1a202c !important; font-weight: 600 !important; }
[data-testid="stExpander"] summary:hover { color: #910048 !important; }

/* ── Divider & Caption ── */
hr { border-color: #e2e8f0 !important; }
[data-testid="stCaptionContainer"] p { color: #718096 !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border-radius: 10px !important; overflow: hidden; }

/* ── Alerts ── */
[data-testid="stAlert"] { border-radius: 10px !important; }

/* ── Shared content blocks ── */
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
.success-box {
    background: #f0fff4; border-left: 4px solid #38a169;
    border-radius: 0 10px 10px 0; padding: 14px 18px; margin: 12px 0;
    font-size: 0.87rem; color: #22543d; line-height: 1.65;
}
.sec-head {
    display: flex; align-items: center; gap: 10px;
    margin: 28px 0 14px; padding-bottom: 10px;
    border-bottom: 2px solid #e2e8f0;
}
.sec-head .sh-ico { font-size: 1.2rem; }
.sec-head h3 { font-size: 1.1rem; font-weight: 700; color: #1a202c; margin: 0; }
</style>
"""
