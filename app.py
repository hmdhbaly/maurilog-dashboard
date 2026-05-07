"""MauriLog — Main Streamlit entry point."""
import streamlit as st
from utils.helpers import set_page_config, inject_css, COLORS

set_page_config()
inject_css()

# ── Sidebar brand ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("maurilog_logo.png", width=100)

    st.markdown(f"""
    <div style="text-align:left; padding: 10px  24px;">
        <div style="font-size:20px; font-weight:700; color:{COLORS['primary']}; letter-spacing:.05em;">MAURILOG</div>
        <div style="font-size:11px; color:{COLORS['muted']}; margin-top:2px;">Oil & Gas Transportation</div>
        <div style="font-size:10px; color:{COLORS['muted']}; margin-top:2px;">Nouakchott · Mauritanie</div>
        <div style="height:1px; background:{COLORS['border']}; margin-top:18px;"></div>
    </div>
    """, unsafe_allow_html=True)

    page = st.selectbox(
        "Navigation",
        [
            "🏠  Tableau de bord exécutif",
            "🚛  Transport historique",
            "♻️  Gestion des déchets",
            "👥  Clients & Contrats",
            "🗺️  Suivi GPS temps réel",
            "📊  Analyse & Rapports",
        ],
        label_visibility="collapsed"
    )

    st.markdown(f"""
    <div style="margin-top:24px; padding:12px; background:{COLORS['card']}; border:1px solid {COLORS['border']}; border-radius:10px;">
        <div style="font-size:10px; color:{COLORS['muted']}; text-transform:uppercase; letter-spacing:.06em; margin-bottom:8px;">Statut Flotte</div>
        <div style="display:flex; justify-content:space-between; margin-bottom:5px;">
            <span style="font-size:12px; color:{COLORS['text']};">🟢 Actifs</span>
            <span style="font-size:12px; color:{COLORS['success']}; font-weight:600;">6 / 8</span>
        </div>
        <div style="display:flex; justify-content:space-between; margin-bottom:5px;">
            <span style="font-size:12px; color:{COLORS['text']};">🔴 Incidents</span>
            <span style="font-size:12px; color:{COLORS['danger']}; font-weight:600;">1</span>
        </div>
        <div style="display:flex; justify-content:space-between;">
            <span style="font-size:12px; color:{COLORS['text']};">🔧 Maintenance</span>
            <span style="font-size:12px; color:{COLORS['warning']}; font-weight:600;">1</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="position:fixed; bottom:16px; font-size:10px; color:{COLORS['muted']}; text-align:center; width:200px;">
        MauriLog v2.4 · © 2025<br>Dernière sync : <span style="color:{COLORS['success']};">Il y a 3 min</span>
    </div>
    """, unsafe_allow_html=True)

# ── Route to pages ─────────────────────────────────────────────────────────────
if "Tableau de bord" in page:
    from pages import dashboard
    dashboard.show()
elif "Transport" in page:
    from pages import transport
    transport.show()
elif "déchets" in page:
    from pages import waste
    waste.show()
elif "Clients" in page:
    from pages import clients
    clients.show()
elif "GPS" in page:
    from pages import gps
    gps.show()
elif "Analyse" in page:
    from pages import analytics
    analytics.show()
