"""MauriLog – Executive Dashboard."""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from utils.helpers import (
    inject_css, load_transport, load_waste, load_clients, load_trucks,
    metric_card, section_header, apply_layout, alert, COLORS, page_header, SECTOR_COLORS
)


def show():
    inject_css()
    page_header("MAURILOG — Tableau de bord exécutif",
                "Direction Générale · Oil & Gas Transportation · Mauritanie")

    df_t = load_transport()
    df_w = load_waste()
    df_c = load_clients()
    df_tr = load_trucks()

    # ── Filters row ────────────────────────────────────────────────────────────
    col_f1, col_f2, col_f3, _ = st.columns([1, 1, 1, 3])
    years = sorted(df_t["year"].unique(), reverse=True)
    with col_f1:
        sel_year = st.selectbox("Année", ["Toutes"] + [str(y) for y in years])
    with col_f2:
        months = sorted(df_t["month"].unique(), reverse=True)
        sel_month = st.selectbox("Mois", ["Tous"] + list(months))
    with col_f3:
        sel_sector = st.selectbox("Secteur", ["Tous"] + list(df_t["client_sector"].unique()))

    mask_t = pd.Series([True] * len(df_t))
    mask_w = pd.Series([True] * len(df_w))
    if sel_year != "Toutes":
        mask_t &= df_t["year"] == int(sel_year)
        mask_w &= df_w["year"] == int(sel_year)
    if sel_month != "Tous":
        mask_t &= df_t["month"] == sel_month
        mask_w &= df_w["month"] == sel_month
    if sel_sector != "Tous":
        mask_t &= df_t["client_sector"] == sel_sector
        mask_w &= df_w["client_sector"] == sel_sector

    dt = df_t[mask_t]
    dw = df_w[mask_w]

    # ── KPI row 1 ──────────────────────────────────────────────────────────────
    section_header("Indicateurs clés de performance")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    total_trips  = len(dt)
    total_rev    = dt["cost_mro"].sum()
    total_dist   = dt["distance_km"].sum()
    total_waste  = dw["weight_tons"].sum()
    on_time_pct  = round((dt["status"] == "Livré").mean() * 100, 1)
    active_trucks = len(df_tr[df_tr["status"] == "Actif"])

    with c1: st.markdown(metric_card("Trajets réalisés", f"{total_trips:,}", "+12% vs N-1", "up", "🚛"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Chiffre d'affaires", f"{total_rev/1e6:.1f}M MRO", "+8% vs N-1", "up", "💰"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("Km parcourus", f"{total_dist/1000:.0f}K km", "+5% vs N-1", "up", "📍"), unsafe_allow_html=True)
    with c4: st.markdown(metric_card("Déchets collectés", f"{total_waste:.0f} t", "+19% vs N-1", "up", "♻️"), unsafe_allow_html=True)
    with c5: st.markdown(metric_card("Taux ponctualité", f"{on_time_pct}%", "–2pts vs N-1", "warn", "⏱️"), unsafe_allow_html=True)
    with c6: st.markdown(metric_card("Camions actifs", f"{active_trucks}/8", "75% disponibilité", "up", "🔧"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row: Revenue trend + Sector pie ───────────────────────────────────────
    col_l, col_r = st.columns([2, 1])

    with col_l:
        section_header("Revenus mensuels — Transport & Déchets")
        rev_t = dt.groupby("month")["cost_mro"].sum().reset_index()
        rev_w = dw.groupby("month")["cost_mro"].sum().reset_index()
        merged = rev_t.merge(rev_w, on="month", how="outer", suffixes=("_transport", "_dechets")).fillna(0).sort_values("month")
        fig = go.Figure()
        fig.add_trace(go.Bar(x=merged["month"], y=merged["cost_mro_transport"]/1e6, name="Transport", marker_color=COLORS["primary"], opacity=.9))
        fig.add_trace(go.Bar(x=merged["month"], y=merged["cost_mro_dechets"]/1e6, name="Déchets", marker_color=COLORS["info"], opacity=.9))
        fig.update_layout(barmode="stack", **{**apply_layout(fig, height=280).layout.to_plotly_json()})
        apply_layout(fig, height=280)
        fig.update_layout(yaxis_title="M MRO", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_r:
        section_header("Répartition par secteur")
        rev_sector = dt.groupby("client_sector")["cost_mro"].sum().reset_index()
        fig2 = go.Figure(go.Pie(
            labels=rev_sector["client_sector"],
            values=rev_sector["cost_mro"],
            hole=.55,
            marker_colors=[SECTOR_COLORS.get(s, COLORS["muted"]) for s in rev_sector["client_sector"]],
            textfont_size=10,
        ))
        apply_layout(fig2, height=280)
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=True, legend=dict(font=dict(size=10), orientation="v"))
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Row: Trips over time + On-time rate ────────────────────────────────────
    col_a, col_b = st.columns([2, 1])
    with col_a:
        section_header("Volume de trajets — série temporelle")
        trips_m = dt.groupby("month").size().reset_index(name="trips")
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(x=trips_m["month"], y=trips_m["trips"], mode="lines+markers",
                                  line=dict(color=COLORS["primary"], width=2.5),
                                  marker=dict(size=5, color=COLORS["primary"]),
                                  fill="tozeroy", fillcolor=f"rgba(200,146,42,.12)", name="Trajets"))
        apply_layout(fig3, height=240)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    with col_b:
        section_header("Statut des livraisons")
        status_cnt = dt["status"].value_counts().reset_index()
        status_cnt.columns = ["status", "count"]
        cmap = {"Livré": COLORS["success"], "Retard": COLORS["warning"], "Annulé": COLORS["danger"]}
        fig4 = go.Figure(go.Bar(
            x=status_cnt["count"], y=status_cnt["status"],
            orientation="h",
            marker_color=[cmap.get(s, COLORS["muted"]) for s in status_cnt["status"]],
        ))
        apply_layout(fig4, height=240)
        fig4.update_layout(xaxis_title="Nombre")
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

    # ── Alerts ─────────────────────────────────────────────────────────────────
    section_header("Alertes & notifications")
    col_al1, col_al2, col_al3 = st.columns(3)
    with col_al1:
        alert("🔴 Camion ML-T008 hors service — révision majeure en cours", "danger")
        alert("🟡 ML-T004 en maintenance préventive — retour prévu 24h", "warning")
    with col_al2:
        alert("🔵 3 nouveaux contrats signés ce trimestre", "info")
        alert("🟢 Taux de recyclage déchets : +4% vs objectif", "success")
    with col_al3:
        alert("🟡 Retard détecté sur Route Zouerate — embouteillage RN1", "warning")
        alert("🔵 Rapport mensuel disponible — Export PDF recommandé", "info")

    # ── Top clients table ──────────────────────────────────────────────────────
    section_header("Top clients par revenus")
    top = dt.groupby("client_name").agg(
        trajets=("trip_id","count"),
        revenus=("cost_mro","sum"),
        distance=("distance_km","sum"),
        ponctualite=("status", lambda x: round((x=="Livré").mean()*100,1))
    ).reset_index().sort_values("revenus", ascending=False).head(8)
    top["revenus"] = top["revenus"].apply(lambda x: f"{x/1e6:.2f}M MRO")
    top["distance"] = top["distance"].apply(lambda x: f"{x:,.0f} km")
    top["ponctualite"] = top["ponctualite"].apply(lambda x: f"{x}%")
    top.columns = ["Client", "Trajets", "Revenus", "Distance", "Ponctualité"]
    st.dataframe(top, use_container_width=True, hide_index=True,
                 column_config={"Revenus": st.column_config.TextColumn(width="medium"),
                                "Client": st.column_config.TextColumn(width="large")})
