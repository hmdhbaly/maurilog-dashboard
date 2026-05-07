"""MauriLog – shared utilities (theme, data loaders, chart helpers)."""
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from pathlib import Path
import os

# ── Paths ──────────────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent.parent / "data"

# ── Brand colours ──────────────────────────────────────────────────────────────
COLORS = {
    "primary":   "#C8922A",   # amber-gold (oil & gas)
    "secondary": "#1A2B4A",   # deep navy
    "accent":    "#E8F0FE",
    "success":   "#1D9E75",
    "warning":   "#F59E0B",
    "danger":    "#E24B4A",
    "info":      "#378ADD",
    "bg":        "#0D1B2A",
    "card":      "#112233",
    "border":    "#1E3450",
    "text":      "#E8ECF0",
    "muted":     "#7A8FA6",
}

SECTOR_COLORS = {
    "Hydrocarbures": "#C8922A",
    "Minier":        "#378ADD",
    "Énergie":       "#1D9E75",
    "Logistique":    "#A78BFA",
    "Industrie":     "#F59E0B",
}

# ── Global page config ─────────────────────────────────────────────────────────
def set_page_config():
    st.set_page_config(
        page_title="MauriLog – Dashboard",
        page_icon="maurilog_logo.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )

# ── CSS injection ──────────────────────────────────────────────────────────────
def inject_css():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        background-color: {COLORS['bg']};
        color: {COLORS['text']};
    }}
    .stApp {{ background-color: {COLORS['bg']}; }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0A1628 0%, #112233 100%);
        border-right: 1px solid {COLORS['border']};
    }}
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stDateInput label,
    [data-testid="stSidebar"] p {{ color: {COLORS['muted']} !important; font-size: 12px; }}

    /* Metric cards */
    .metric-card {{
        background: {COLORS['card']};
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 0;
    }}
    .metric-label {{
        font-size: 11px;
        font-weight: 500;
        color: {COLORS['muted']};
        text-transform: uppercase;
        letter-spacing: .06em;
        margin-bottom: 6px;
    }}
    .metric-value {{
        font-size: 26px;
        font-weight: 700;
        color: {COLORS['text']};
        line-height: 1;
        margin-bottom: 4px;
    }}
    .metric-delta {{
        font-size: 12px;
        font-weight: 500;
    }}
    .delta-up   {{ color: {COLORS['success']}; }}
    .delta-down {{ color: {COLORS['danger']}; }}
    .delta-warn {{ color: {COLORS['warning']}; }}

    /* Section header */
    .section-header {{
        font-size: 13px;
        font-weight: 600;
        color: {COLORS['muted']};
        text-transform: uppercase;
        letter-spacing: .08em;
        margin: 24px 0 12px;
        padding-bottom: 6px;
        border-bottom: 1px solid {COLORS['border']};
    }}

    /* Status badges */
    .badge {{
        display: inline-block;
        font-size: 10px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 20px;
        letter-spacing: .04em;
    }}
    .badge-success {{ background: #0D3A2A; color: #1D9E75; }}
    .badge-warning {{ background: #3A2A0A; color: #F59E0B; }}
    .badge-danger  {{ background: #3A0D0D; color: #E24B4A; }}
    .badge-info    {{ background: #0D1E3A; color: #378ADD; }}
    .badge-gray    {{ background: #1E2A3A; color: #7A8FA6; }}

    /* Alert boxes */
    .alert-danger  {{ background: #3A0D0D; border-left: 3px solid {COLORS['danger']}; padding: 10px 14px; border-radius: 6px; margin: 6px 0; font-size: 13px; color: #F5ACAC; }}
    .alert-warning {{ background: #3A2A0A; border-left: 3px solid {COLORS['warning']}; padding: 10px 14px; border-radius: 6px; margin: 6px 0; font-size: 13px; color: #FDE68A; }}
    .alert-info    {{ background: #0D1E3A; border-left: 3px solid {COLORS['info']}; padding: 10px 14px; border-radius: 6px; margin: 6px 0; font-size: 13px; color: #93C5FD; }}
    .alert-success {{ background: #0D3A2A; border-left: 3px solid {COLORS['success']}; padding: 10px 14px; border-radius: 6px; margin: 6px 0; font-size: 13px; color: #6EE7B7; }}

    /* Page title */
    .page-title {{
        font-size: 22px;
        font-weight: 700;
        color: {COLORS['text']};
        margin-bottom: 4px;
    }}
    .page-subtitle {{
        font-size: 13px;
        color: {COLORS['muted']};
        margin-bottom: 20px;
    }}

    /* Chart containers */
    .chart-card {{
        background: {COLORS['card']};
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        padding: 16px 18px;
    }}
    .chart-title {{
        font-size: 13px;
        font-weight: 600;
        color: {COLORS['muted']};
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: .05em;
    }}

    /* Streamlit overrides */
    .stMetric {{ background: transparent; }}
    div[data-testid="metric-container"] {{
        background: {COLORS['card']};
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        padding: 16px;
    }}
    div[data-testid="metric-container"] label {{ color: {COLORS['muted']} !important; font-size: 12px !important; }}
    div[data-testid="metric-container"] [data-testid="stMetricValue"] {{ color: {COLORS['text']} !important; font-size: 26px !important; font-weight: 700 !important; }}
    div[data-testid="metric-container"] [data-testid="stMetricDelta"] {{ font-size: 12px !important; }}

    [data-testid="stSelectbox"] > div > div {{
        background: {COLORS['card']};
        border: 1px solid {COLORS['border']};
        color: {COLORS['text']};
        border-radius: 8px;
    }}
    .stDataFrame {{ background: {COLORS['card']}; border-radius: 12px; }}
    .stTabs [data-baseweb="tab-list"] {{ background: {COLORS['card']}; border-radius: 8px; padding: 4px; }}
    .stTabs [data-baseweb="tab"] {{ color: {COLORS['muted']}; font-size: 13px; font-weight: 500; }}
    .stTabs [aria-selected="true"] {{ background: {COLORS['secondary']}; color: {COLORS['primary']} !important; border-radius: 6px; }}
    hr {{ border-color: {COLORS['border']}; }}
    </style>
    """, unsafe_allow_html=True)


# ── Data loaders ───────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_transport():
    df = pd.read_csv(DATA_DIR / "transport_history.csv", parse_dates=["date"])
    return df

@st.cache_data(ttl=300)
def load_waste():
    df = pd.read_csv(DATA_DIR / "waste_history.csv", parse_dates=["date"])
    return df

@st.cache_data(ttl=300)
def load_clients():
    return pd.read_csv(DATA_DIR / "clients.csv")

@st.cache_data(ttl=300)
def load_trucks():
    return pd.read_csv(DATA_DIR / "trucks.csv")

@st.cache_data(ttl=60)
def load_gps():
    return pd.read_csv(DATA_DIR / "truck_gps.csv")


# ── Plotly dark theme defaults ─────────────────────────────────────────────────
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color=COLORS["muted"], size=11),
    margin=dict(l=0, r=0, t=30, b=0),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11, color=COLORS["muted"])),
    xaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"], tickfont=dict(size=10)),
    yaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"], tickfont=dict(size=10)),
)

def apply_layout(fig, title="", height=300):
    fig.update_layout(**PLOT_LAYOUT, title=dict(text=title, font=dict(size=13, color=COLORS["muted"]), x=0), height=height)
    return fig


# ── HTML helpers ───────────────────────────────────────────────────────────────
def metric_card(label, value, delta=None, delta_type="up", icon="📊"):
    delta_class = {"up": "delta-up", "down": "delta-down", "warn": "delta-warn"}.get(delta_type, "delta-up")
    delta_icon  = {"up": "▲", "down": "▼", "warn": "●"}.get(delta_type, "")
    delta_html = f'<div class="metric-delta {delta_class}">{delta_icon} {delta}</div>' if delta else ""
    return f"""
    <div class="metric-card">
        <div class="metric-label">{icon} &nbsp;{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>"""

def section_header(title):
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)

def alert(msg, kind="info"):
    st.markdown(f'<div class="alert-{kind}">{msg}</div>', unsafe_allow_html=True)

def badge(text, kind="info"):
    return f'<span class="badge badge-{kind}">{text}</span>'

def page_header(title, subtitle=""):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)
