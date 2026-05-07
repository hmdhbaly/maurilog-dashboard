"""MauriLog – GPS Tracking page."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from utils.helpers import (
    inject_css, load_gps, load_trucks, section_header,
    apply_layout, metric_card, alert, COLORS, page_header
)


STATUS_COLORS = {
    "En route":       "#C8922A",
    "Collecte active":"#1D9E75",
    "Retour dépôt":   "#7A8FA6",
    "Pause":          "#378ADD",
    "Panne":          "#E24B4A",
    "Maintenance":    "#F59E0B",
}

STATUS_ICONS = {
    "En route":        "🚛",
    "Collecte active": "♻️",
    "Retour dépôt":    "🔄",
    "Pause":           "☕",
    "Panne":           "🔴",
    "Maintenance":     "🔧",
}


def show():
    inject_css()
    page_header("🗺️ Suivi GPS Flotte — Temps réel",
                "Positions des camions · Statuts · Vitesse · Carburant")

    df_gps = load_gps()
    df_trucks = load_trucks()

    # Merge GPS with truck details
    df = df_gps.merge(df_trucks[["id","plate","model","type","driver"]], left_on="truck_id", right_on="id", how="left")

    # ── KPI bar ───────────────────────────────────────────────────────────────
    section_header("Statut flotte en temps réel")
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: st.markdown(metric_card("En route", str(len(df[df["status"]=="En route"])), None, "up", "🚛"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Collecte active", str(len(df[df["status"]=="Collecte active"])), None, "up", "♻️"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("Retour dépôt", str(len(df[df["status"]=="Retour dépôt"])), None, "up", "🔄"), unsafe_allow_html=True)
    with c4: st.markdown(metric_card("Pause/Stand-by", str(len(df[df["status"]=="Pause"])), None, "warn", "☕"), unsafe_allow_html=True)
    with c5: st.markdown(metric_card("Hors service", str(len(df_trucks[df_trucks["status"].isin(["Hors service","Maintenance"])])), None, "down", "🔧"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Map + fleet list ──────────────────────────────────────────────────────
    col_map, col_list = st.columns([2, 1])

    with col_map:
        section_header("Carte GPS — Réseau Mauritanie")
        fig = go.Figure()

        # Background map via scatter with openstreetmap
        for _, row in df.iterrows():
            color = STATUS_COLORS.get(row["status"], COLORS["muted"])
            fig.add_trace(go.Scattermapbox(
                lat=[row["lat"]],
                lon=[row["lon"]],
                mode="markers+text",
                marker=dict(size=14, color=color, opacity=.9),
                text=[row["truck_id"]],
                textposition="top right",
                textfont=dict(size=10, color=color),
                hovertemplate=(
                    f"<b>{row['truck_id']}</b><br>"
                    f"Modèle: {row.get('model','—')}<br>"
                    f"Chauffeur: {row.get('driver','—')}<br>"
                    f"Statut: {row['status']}<br>"
                    f"Vitesse: {row['speed_kmh']} km/h<br>"
                    f"Carburant: {row['fuel_pct']}%<br>"
                    f"Mise à jour: {row['last_update']}<extra></extra>"
                ),
                name=row["truck_id"],
                showlegend=False,
            ))

        fig.update_layout(
            mapbox=dict(
                style="carto-darkmatter",
                center=dict(lat=18.08, lon=-15.97),
                zoom=11,
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=0, b=0),
            height=420,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # Legend
        legend_html = "&nbsp;&nbsp;".join([
            f'<span style="display:inline-flex;align-items:center;gap:5px;font-size:11px;color:{COLORS["muted"]};">'
            f'<span style="width:10px;height:10px;border-radius:50%;background:{col};display:inline-block;"></span>{status}</span>'
            for status, col in STATUS_COLORS.items()
        ])
        st.markdown(f"<div style='margin-top:6px;'>{legend_html}</div>", unsafe_allow_html=True)

    with col_list:
        section_header("Flotte — statut détaillé")
        for _, row in df.iterrows():
            color  = STATUS_COLORS.get(row["status"], COLORS["muted"])
            icon   = STATUS_ICONS.get(row["status"], "🚛")
            fuel_color = COLORS["danger"] if row["fuel_pct"] < 30 else COLORS["warning"] if row["fuel_pct"] < 50 else COLORS["success"]
            speed_disp = f"{row['speed_kmh']} km/h" if row["speed_kmh"] > 0 else "Arrêté"
            st.markdown(f"""
            <div style="background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:10px;
                        padding:12px 14px;margin-bottom:8px;border-left:3px solid {color};">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
                    <div style="font-size:13px;font-weight:600;color:{COLORS['text']};">{icon} {row['truck_id']}</div>
                    <div style="font-size:10px;background:{color}22;color:{color};padding:2px 8px;border-radius:10px;font-weight:600;">{row['status']}</div>
                </div>
                <div style="font-size:11px;color:{COLORS['muted']};margin-bottom:3px;">🚘 {row.get('plate','—')} · {row.get('model','—')}</div>
                <div style="font-size:11px;color:{COLORS['muted']};margin-bottom:3px;">👤 {row.get('driver','—')}</div>
                <div style="display:flex;gap:12px;margin-top:5px;">
                    <span style="font-size:11px;color:{COLORS['text']};">⚡ {speed_disp}</span>
                    <span style="font-size:11px;color:{fuel_color};">⛽ {row['fuel_pct']}%</span>
                    <span style="font-size:11px;color:{COLORS['muted']};">🕐 {row['last_update']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Offline trucks
        offline = df_trucks[df_trucks["status"].isin(["Hors service","Maintenance"])]
        for _, row in offline.iterrows():
            color = COLORS["danger"] if row["status"] == "Hors service" else COLORS["warning"]
            st.markdown(f"""
            <div style="background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:10px;
                        padding:12px 14px;margin-bottom:8px;border-left:3px solid {color};opacity:.7;">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">
                    <div style="font-size:13px;font-weight:600;color:{COLORS['text']};">🔧 {row['id']}</div>
                    <div style="font-size:10px;background:{color}22;color:{color};padding:2px 8px;border-radius:10px;font-weight:600;">{row['status']}</div>
                </div>
                <div style="font-size:11px;color:{COLORS['muted']};">🚘 {row['plate']} · {row['model']}</div>
                <div style="font-size:11px;color:{COLORS['muted']};">👤 {row['driver']}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Fuel gauge row ─────────────────────────────────────────────────────────
    section_header("Niveaux de carburant — flotte active")
    fig_fuel = go.Figure()
    for _, row in df.iterrows():
        color = COLORS["danger"] if row["fuel_pct"] < 30 else COLORS["warning"] if row["fuel_pct"] < 50 else COLORS["success"]
        fig_fuel.add_trace(go.Bar(
            x=[row["fuel_pct"]], y=[row["truck_id"]], orientation="h",
            marker_color=color, name=row["truck_id"],
            text=f"{row['fuel_pct']}%", textposition="outside",
            showlegend=False,
        ))
    apply_layout(fig_fuel, height=220)
    fig_fuel.update_layout(xaxis=dict(range=[0,115], title="% carburant"), bargap=.3)
    # Add threshold lines
    fig_fuel.add_vline(x=30, line_dash="dot", line_color=COLORS["danger"], annotation_text="Critique 30%", annotation_font_size=9)
    fig_fuel.add_vline(x=50, line_dash="dot", line_color=COLORS["warning"], annotation_text="Alerte 50%", annotation_font_size=9)
    st.plotly_chart(fig_fuel, use_container_width=True, config={"displayModeBar": False})

    # ── Speed heatmap ──────────────────────────────────────────────────────────
    section_header("Tableau de bord vitesse / carburant")
    df_disp = df[["truck_id","plate","driver","status","speed_kmh","fuel_pct","last_update"]].copy()
    df_disp.columns = ["Camion","Plaque","Chauffeur","Statut","Vitesse (km/h)","Carburant (%)","Màj"]
    st.dataframe(df_disp, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)
    alert("⚠️ Les positions GPS sont simulées pour la démo. En production, intégrez une API GPS (Traccar / Wialon / API REST véhicule).", "warning")
