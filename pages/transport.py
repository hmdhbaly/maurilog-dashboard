"""MauriLog – Transport History page."""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from utils.helpers import (
    inject_css, load_transport, load_trucks,
    section_header, apply_layout, metric_card, COLORS, page_header, SECTOR_COLORS
)


def show():
    inject_css()
    page_header("🚛 Historique Transport",
                "Analyse complète des trajets · Pétrole, gaz & logistique industrielle")

    df = load_transport()
    df_tr = load_trucks()

    # ── Sidebar filters ────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("---")
        st.markdown(f"<div style='font-size:11px;font-weight:600;color:#7A8FA6;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px;'>Filtres Transport</div>", unsafe_allow_html=True)
        sel_years  = st.multiselect("Année", sorted(df["year"].unique(), reverse=True), default=sorted(df["year"].unique(), reverse=True))
        sel_sectors = st.multiselect("Secteur client", sorted(df["client_sector"].unique()), default=list(df["client_sector"].unique()))
        sel_status = st.multiselect("Statut", df["status"].unique(), default=list(df["status"].unique()))
        sel_trucks = st.multiselect("Camion", sorted(df["truck_id"].unique()), default=list(df["truck_id"].unique()))

    mask = (
        df["year"].isin(sel_years) &
        df["client_sector"].isin(sel_sectors) &
        df["status"].isin(sel_status) &
        df["truck_id"].isin(sel_trucks)
    )
    d = df[mask].copy()

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section_header("Synthèse période sélectionnée")
    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: st.markdown(metric_card("Trajets", f"{len(d):,}", None, "up", "🚛"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Distance totale", f"{d['distance_km'].sum()/1000:.1f}K km", None, "up", "📍"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("Revenus", f"{d['cost_mro'].sum()/1e6:.2f}M MRO", None, "up", "💰"), unsafe_allow_html=True)
    with c4: st.markdown(metric_card("Carburant", f"{d['fuel_liters'].sum()/1000:.1f}K L", None, "warn", "⛽"), unsafe_allow_html=True)
    with c5: st.markdown(metric_card("Ponctualité", f"{(d['status']=='Livré').mean()*100:.1f}%", None, "up", "✅"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Tendances", "🚛 Performance camions", "🗺️ Origines/Destinations", "📋 Données brutes"])

    # Tab 1 – Tendances
    with tab1:
        col_l, col_r = st.columns(2)
        with col_l:
            section_header("Trajets par mois")
            tm = d.groupby(["month","status"]).size().unstack(fill_value=0).reset_index()
            fig = go.Figure()
            cmap = {"Livré": COLORS["success"], "Retard": COLORS["warning"], "Annulé": COLORS["danger"]}
            for col in [c for c in tm.columns if c != "month"]:
                fig.add_trace(go.Bar(x=tm["month"], y=tm[col], name=col, marker_color=cmap.get(col, COLORS["muted"])))
            fig.update_layout(barmode="stack")
            apply_layout(fig, height=280)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with col_r:
            section_header("Distance & Carburant mensuels")
            dm = d.groupby("month").agg(dist=("distance_km","sum"), fuel=("fuel_liters","sum")).reset_index()
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=dm["month"], y=dm["dist"], name="Distance (km)",
                                      line=dict(color=COLORS["primary"], width=2), yaxis="y1"))
            fig2.add_trace(go.Scatter(x=dm["month"], y=dm["fuel"], name="Carburant (L)",
                                      line=dict(color=COLORS["info"], width=2, dash="dot"), yaxis="y2"))
            apply_layout(fig2, height=280)
            fig2.update_layout(yaxis2=dict(overlaying="y", side="right", gridcolor=COLORS["border"],
                                           tickfont=dict(size=10), title="Litres"))
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

        section_header("Coût moyen par tonne / km — par secteur")
        d["cost_per_km"] = d["cost_mro"] / d["distance_km"].replace(0,1)
        sect_cost = d.groupby("client_sector")["cost_per_km"].mean().reset_index().sort_values("cost_per_km")
        fig3 = go.Figure(go.Bar(
            x=sect_cost["cost_per_km"], y=sect_cost["client_sector"],
            orientation="h",
            marker_color=[SECTOR_COLORS.get(s, COLORS["muted"]) for s in sect_cost["client_sector"]],
            text=[f"{v:.0f} MRO/km" for v in sect_cost["cost_per_km"]],
            textposition="outside",
        ))
        apply_layout(fig3, height=240)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # Tab 2 – Camions
    with tab2:
        section_header("Performance par camion")
        truck_perf = d.groupby("truck_id").agg(
            trajets=("trip_id","count"),
            distance=("distance_km","sum"),
            revenus=("cost_mro","sum"),
            fuel=("fuel_liters","sum"),
            retards=("delay_min","mean"),
        ).reset_index().sort_values("revenus", ascending=False)

        col_left, col_right = st.columns([1.2, 1])
        with col_left:
            fig_t = go.Figure()
            fig_t.add_trace(go.Bar(x=truck_perf["truck_id"], y=truck_perf["revenus"]/1e6,
                                   marker_color=COLORS["primary"], name="Revenus (M MRO)"))
            fig_t.add_trace(go.Scatter(x=truck_perf["truck_id"], y=truck_perf["trajets"],
                                       mode="markers+lines", marker=dict(color=COLORS["info"], size=8),
                                       line=dict(color=COLORS["info"], width=1.5, dash="dot"),
                                       name="Trajets", yaxis="y2"))
            apply_layout(fig_t, height=300)
            fig_t.update_layout(yaxis=dict(title="M MRO"),
                                 yaxis2=dict(overlaying="y", side="right", title="Trajets",
                                             gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10)))
            st.plotly_chart(fig_t, use_container_width=True, config={"displayModeBar": False})

        with col_right:
            section_header("Retard moyen par camion (min)")
            fig_d = go.Figure(go.Bar(
                x=truck_perf["retards"], y=truck_perf["truck_id"],
                orientation="h",
                marker_color=[COLORS["warning"] if v > 20 else COLORS["success"] for v in truck_perf["retards"]],
                text=[f"{v:.0f} min" for v in truck_perf["retards"]],
                textposition="outside",
            ))
            apply_layout(fig_d, height=300)
            st.plotly_chart(fig_d, use_container_width=True, config={"displayModeBar": False})

        # Driver leaderboard
        section_header("Classement chauffeurs")
        drv = d.groupby("driver").agg(
            trajets=("trip_id","count"),
            distance=("distance_km","sum"),
            ponctualite=("status", lambda x: round((x=="Livré").mean()*100,1)),
            retard_moy=("delay_min","mean"),
        ).reset_index().sort_values("ponctualite", ascending=False)
        drv["distance"] = drv["distance"].apply(lambda x: f"{x:,.0f} km")
        drv["ponctualite"] = drv["ponctualite"].apply(lambda x: f"{x}%")
        drv["retard_moy"] = drv["retard_moy"].apply(lambda x: f"{x:.0f} min")
        drv.columns = ["Chauffeur", "Trajets", "Distance", "Ponctualité", "Retard moyen"]
        st.dataframe(drv, use_container_width=True, hide_index=True)

    # Tab 3 – Origine/Dest
    with tab3:
        section_header("Top origines")
        top_ori = d["origin"].value_counts().head(10).reset_index()
        top_ori.columns = ["zone", "count"]
        fig_o = go.Figure(go.Bar(x=top_ori["count"], y=top_ori["zone"], orientation="h",
                                  marker_color=COLORS["primary"]))
        apply_layout(fig_o, height=320)
        st.plotly_chart(fig_o, use_container_width=True, config={"displayModeBar": False})

        section_header("Top destinations")
        top_dst = d["destination"].value_counts().head(10).reset_index()
        top_dst.columns = ["zone", "count"]
        fig_d2 = go.Figure(go.Bar(x=top_dst["count"], y=top_dst["zone"], orientation="h",
                                   marker_color=COLORS["info"]))
        apply_layout(fig_d2, height=320)
        st.plotly_chart(fig_d2, use_container_width=True, config={"displayModeBar": False})

    # Tab 4 – Raw data
    with tab4:
        section_header(f"Données brutes — {len(d):,} trajets")
        search = st.text_input("🔍 Rechercher (client, zone, camion...)", "")
        display = d if not search else d[d.apply(lambda row: search.lower() in str(row).lower(), axis=1)]
        cols_show = ["trip_id","date","client_name","truck_id","driver","origin","destination",
                     "distance_km","volume_m3","cost_mro","status","delay_min"]
        st.dataframe(display[cols_show].sort_values("date",ascending=False),
                     use_container_width=True, hide_index=True, height=420)
        csv = display[cols_show].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️  Exporter CSV", csv, "transport_maurilog.csv", "text/csv")
