"""MauriLog – Waste Tracking page."""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from utils.helpers import (
    inject_css, load_waste, section_header, apply_layout,
    metric_card, alert, badge, COLORS, page_header
)

DISPOSAL_COLORS = {
    "Traitement certifié":      "#1D9E75",
    "Incinération contrôlée":   "#F59E0B",
    "Centre de recyclage":      "#378ADD",
    "Enfouissement technique":  "#E24B4A",
    "Valorisation énergétique": "#A78BFA",
}


def show():
    inject_css()
    page_header("♻️ Suivi & Historique Déchets",
                "Gestion environnementale · Traçabilité complète · Conformité réglementaire")

    df = load_waste()

    # ── Sidebar filters ────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("---")
        st.markdown(f"<div style='font-size:11px;font-weight:600;color:#7A8FA6;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px;'>Filtres Déchets</div>", unsafe_allow_html=True)
        sel_years   = st.multiselect("Année", sorted(df["year"].unique(), reverse=True), default=list(df["year"].unique()))
        sel_types   = st.multiselect("Type de déchet", sorted(df["waste_type"].unique()), default=list(df["waste_type"].unique()))
        sel_dispose = st.multiselect("Mode de traitement", sorted(df["disposal_method"].unique()), default=list(df["disposal_method"].unique()))
        sel_comply  = st.multiselect("Conformité", df["compliance"].unique(), default=list(df["compliance"].unique()))

    mask = (
        df["year"].isin(sel_years) &
        df["waste_type"].isin(sel_types) &
        df["disposal_method"].isin(sel_dispose) &
        df["compliance"].isin(sel_comply)
    )
    d = df[mask].copy()

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section_header("Indicateurs environnementaux")
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    non_conform = (d["compliance"] == "Non conforme").sum()
    with c1: st.markdown(metric_card("Collectes", f"{len(d):,}", None, "up", "♻️"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Tonnage total", f"{d['weight_tons'].sum():.0f} t", None, "up", "⚖️"), unsafe_allow_html=True)
    with c3: st.markdown(metric_card("CO₂ émis", f"{d['co2_tons'].sum():.1f} t", None, "warn", "🌍"), unsafe_allow_html=True)
    with c4: st.markdown(metric_card("Coût traitement", f"{d['cost_mro'].sum()/1e6:.2f}M MRO", None, "up", "💰"), unsafe_allow_html=True)
    with c5:
        recycled_pct = round((d["disposal_method"] == "Centre de recyclage").mean() * 100, 1)
        st.markdown(metric_card("Taux recyclage", f"{recycled_pct}%", "+4% vs objectif", "up", "🔄"), unsafe_allow_html=True)
    with c6:
        st.markdown(metric_card("Non-conformités", str(non_conform),
                                "⚠️ Action requise" if non_conform > 0 else "Tout conforme",
                                "down" if non_conform > 0 else "up", "🔍"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Compliance alert ───────────────────────────────────────────────────────
    if non_conform > 0:
        alert(f"⛔ {non_conform} collecte(s) non conforme(s) détectée(s) — Vérification et certification requises immédiatement.", "danger")

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Analyse volumes", "🌍 Impact environnemental", "📋 Conformité", "📁 Données"])

    # Tab 1 – Volumes
    with tab1:
        col_l, col_r = st.columns(2)
        with col_l:
            section_header("Tonnage mensuel par type de déchet")
            wm = d.groupby(["month","waste_type"])["weight_tons"].sum().reset_index()
            fig = px.bar(wm, x="month", y="weight_tons", color="waste_type",
                         color_discrete_sequence=px.colors.qualitative.Set2)
            apply_layout(fig, height=300)
            fig.update_layout(showlegend=True, legend=dict(font=dict(size=9), orientation="h",
                                                            yanchor="bottom", y=1.02))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with col_r:
            section_header("Répartition par mode de traitement")
            disp = d["disposal_method"].value_counts().reset_index()
            disp.columns = ["method","count"]
            fig2 = go.Figure(go.Pie(
                labels=disp["method"], values=disp["count"], hole=.52,
                marker_colors=[DISPOSAL_COLORS.get(m, COLORS["muted"]) for m in disp["method"]],
                textfont_size=10,
            ))
            apply_layout(fig2, height=300)
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

        section_header("Zones de collecte — Analyse du taux de remplissage moyen")
        zone_fill = d.groupby("zone")["fill_level_pct"].mean().sort_values(ascending=False).reset_index()
        fig3 = go.Figure(go.Bar(
            x=zone_fill["fill_level_pct"], y=zone_fill["zone"], orientation="h",
            marker_color=[COLORS["danger"] if v >= 85 else COLORS["warning"] if v >= 65 else COLORS["success"]
                          for v in zone_fill["fill_level_pct"]],
            text=[f"{v:.0f}%" for v in zone_fill["fill_level_pct"]],
            textposition="outside",
        ))
        apply_layout(fig3, height=340)
        fig3.update_layout(xaxis=dict(range=[0, 115]))
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # Tab 2 – Environnement
    with tab2:
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            section_header("CO₂ mensuel (tonnes)")
            co2m = d.groupby("month")["co2_tons"].sum().reset_index()
            fig_c = go.Figure(go.Scatter(x=co2m["month"], y=co2m["co2_tons"],
                                          mode="lines+markers", fill="tozeroy",
                                          fillcolor=f"rgba(226,75,74,.12)",
                                          line=dict(color=COLORS["danger"], width=2.5),
                                          marker=dict(size=5)))
            apply_layout(fig_c, height=220)
            st.plotly_chart(fig_c, use_container_width=True, config={"displayModeBar": False})

        with col_b:
            section_header("CO₂ par type de déchet (t CO₂/t déchet)")
            co2_type = d.groupby("waste_type").apply(
                lambda x: (x["co2_tons"].sum() / x["weight_tons"].sum()) if x["weight_tons"].sum()>0 else 0
            ).reset_index()
            co2_type.columns = ["waste_type", "co2_intensity"]
            co2_type = co2_type.sort_values("co2_intensity")
            fig_ct = go.Figure(go.Bar(x=co2_type["co2_intensity"], y=co2_type["waste_type"],
                                       orientation="h", marker_color=COLORS["warning"]))
            apply_layout(fig_ct, height=220)
            st.plotly_chart(fig_ct, use_container_width=True, config={"displayModeBar": False})

        with col_c:
            section_header("Certificats émis")
            cert_ok  = d["certificate_issued"].sum()
            cert_no  = (~d["certificate_issued"]).sum()
            fig_cert = go.Figure(go.Pie(
                labels=["Certifié","Non certifié"],
                values=[cert_ok, cert_no],
                hole=.6,
                marker_colors=[COLORS["success"], COLORS["danger"]],
            ))
            apply_layout(fig_cert, height=220)
            fig_cert.add_annotation(text=f"{round(cert_ok/(cert_ok+cert_no)*100)}%",
                                     x=.5, y=.5, showarrow=False,
                                     font=dict(size=20, color=COLORS["success"]))
            st.plotly_chart(fig_cert, use_container_width=True, config={"displayModeBar": False})

        section_header("Évolution recyclage vs enfouissement (mensuel)")
        d_rec = d[d["disposal_method"]=="Centre de recyclage"].groupby("month")["weight_tons"].sum()
        d_enf = d[d["disposal_method"]=="Enfouissement technique"].groupby("month")["weight_tons"].sum()
        all_months = sorted(d["month"].unique())
        fig_env = go.Figure()
        fig_env.add_trace(go.Scatter(x=all_months, y=[d_rec.get(m,0) for m in all_months],
                                      name="Recyclage", line=dict(color=COLORS["success"], width=2.5),
                                      fill="tozeroy", fillcolor="rgba(29,158,117,.1)"))
        fig_env.add_trace(go.Scatter(x=all_months, y=[d_enf.get(m,0) for m in all_months],
                                      name="Enfouissement", line=dict(color=COLORS["danger"], width=2.5),
                                      fill="tozeroy", fillcolor="rgba(226,75,74,.1)"))
        apply_layout(fig_env, height=260)
        st.plotly_chart(fig_env, use_container_width=True, config={"displayModeBar": False})

    # Tab 3 – Conformité
    with tab3:
        section_header("Tableau de conformité réglementaire")
        comp_cnt = d["compliance"].value_counts().reset_index()
        comp_cnt.columns = ["compliance","count"]
        cmap2 = {"Conforme": COLORS["success"], "Avertissement": COLORS["warning"], "Non conforme": COLORS["danger"]}
        col_comp_l, col_comp_r = st.columns(2)
        with col_comp_l:
            fig_comp = go.Figure(go.Bar(
                x=comp_cnt["count"], y=comp_cnt["compliance"], orientation="h",
                marker_color=[cmap2.get(s, COLORS["muted"]) for s in comp_cnt["compliance"]],
                text=comp_cnt["count"], textposition="outside",
            ))
            apply_layout(fig_comp, height=220)
            st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})

        with col_comp_r:
            comp_monthly = d.groupby(["month","compliance"]).size().unstack(fill_value=0).reset_index()
            fig_cm = go.Figure()
            for col in [c for c in comp_monthly.columns if c != "month"]:
                fig_cm.add_trace(go.Scatter(x=comp_monthly["month"], y=comp_monthly[col],
                                             name=col, line=dict(color=cmap2.get(col, COLORS["muted"]), width=2),
                                             mode="lines+markers"))
            apply_layout(fig_cm, "Conformité mensuelle", 220)
            st.plotly_chart(fig_cm, use_container_width=True, config={"displayModeBar": False})

        section_header("Collectes non conformes — Détail")
        nc = d[d["compliance"].isin(["Non conforme","Avertissement"])][
            ["collect_id","date","client_name","zone","waste_type","weight_tons","compliance","certificate_issued"]
        ].sort_values("compliance")
        if len(nc) > 0:
            st.dataframe(nc, use_container_width=True, hide_index=True)
        else:
            alert("✅ Aucune non-conformité dans la sélection actuelle.", "success")

    # Tab 4 – Raw
    with tab4:
        section_header(f"Données brutes — {len(d):,} collectes")
        cols_show = ["collect_id","date","client_name","zone","waste_type","weight_tons",
                     "fill_level_pct","cost_mro","co2_tons","disposal_method","compliance","certificate_issued"]
        st.dataframe(d[cols_show].sort_values("date",ascending=False),
                     use_container_width=True, hide_index=True, height=440)
        csv = d[cols_show].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️  Exporter CSV", csv, "dechets_maurilog.csv", "text/csv")
