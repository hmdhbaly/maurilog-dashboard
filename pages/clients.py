"""MauriLog – Clients & Contracts page."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.helpers import (
    inject_css, load_transport, load_waste, load_clients,
    section_header, apply_layout, metric_card, alert, COLORS, page_header, SECTOR_COLORS
)


def show():
    inject_css()
    page_header("👥 Clients & Contrats",
                "Historique complet par client · Revenus · Fidélisation · Analyse secteur")

    df_t = load_transport()
    df_w = load_waste()
    df_c = load_clients()

    # ── Summary KPIs ──────────────────────────────────────────────────────────
    section_header("Vue d'ensemble portefeuille clients")
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.markdown(metric_card("Clients actifs", str(len(df_c)), None, "up", "🏢"), unsafe_allow_html=True)
    with c2: st.markdown(metric_card("Secteurs couverts", str(df_c["sector"].nunique()), None, "up", "🏭"), unsafe_allow_html=True)
    with c3:
        top_rev = df_t.groupby("client_name")["cost_mro"].sum().idxmax()
        short = top_rev.split("–")[0].strip()[:20] + "…"
        st.markdown(metric_card("Top client (CA)", short, None, "up", "🥇"), unsafe_allow_html=True)
    with c4:
        total_rev = (df_t["cost_mro"].sum() + df_w["cost_mro"].sum()) / 1e6
        st.markdown(metric_card("CA total portefeuille", f"{total_rev:.1f}M MRO", None, "up", "💼"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Client selector ───────────────────────────────────────────────────────
    section_header("Analyse client individuel")
    sel_client = st.selectbox("Sélectionner un client", sorted(df_c["name"].tolist()))
    cid = df_c[df_c["name"] == sel_client]["id"].values[0]

    ct  = df_t[df_t["client_id"] == cid]
    cw  = df_w[df_w["client_id"] == cid]
    meta = df_c[df_c["id"] == cid].iloc[0]

    # Client header card
    sector_color = SECTOR_COLORS.get(meta["sector"], COLORS["primary"])
    st.markdown(f"""
    <div style="background:{COLORS['card']};border:1px solid {COLORS['border']};border-radius:12px;
                padding:20px 24px;margin-bottom:16px;display:flex;align-items:flex-start;gap:20px;">
        <div style="width:56px;height:56px;background:{sector_color}22;border-radius:12px;
                    display:flex;align-items:center;justify-content:center;font-size:26px;flex-shrink:0;">🏢</div>
        <div style="flex:1">
            <div style="font-size:17px;font-weight:700;color:{COLORS['text']};margin-bottom:4px;">{meta['name']}</div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
                <span style="font-size:12px;color:{COLORS['muted']};">📍 {meta['city']}</span>
                <span style="font-size:12px;color:{COLORS['muted']};">🏭 {meta['sector']}</span>
                <span style="font-size:12px;color:{COLORS['muted']};">📄 Contrat {meta['contract']}</span>
                <span style="font-size:12px;color:{COLORS['muted']};">🆔 {meta['id']}</span>
            </div>
        </div>
        <div style="text-align:right;flex-shrink:0;">
            <div style="font-size:22px;font-weight:700;color:{sector_color};">{(ct['cost_mro'].sum()+cw['cost_mro'].sum())/1e6:.2f}M MRO</div>
            <div style="font-size:11px;color:{COLORS['muted']};">CA total toutes prestations</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    k1,k2,k3,k4,k5 = st.columns(5)
    with k1: st.markdown(metric_card("Trajets transport", str(len(ct)), None, "up", "🚛"), unsafe_allow_html=True)
    with k2: st.markdown(metric_card("Collectes déchets", str(len(cw)), None, "up", "♻️"), unsafe_allow_html=True)
    with k3: st.markdown(metric_card("Distance totale", f"{ct['distance_km'].sum()/1000:.1f}K km", None, "up", "📍"), unsafe_allow_html=True)
    with k4:
        pct = round((ct["status"]=="Livré").mean()*100,1) if len(ct) else 0
        st.markdown(metric_card("Ponctualité", f"{pct}%", None, "up", "⏱️"), unsafe_allow_html=True)
    with k5: st.markdown(metric_card("CO₂ généré", f"{cw['co2_tons'].sum():.1f} t", None, "warn", "🌍"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_l, col_r = st.columns(2)
    with col_l:
        section_header("Revenus mensuels — ce client")
        rt = ct.groupby("month")["cost_mro"].sum().reset_index()
        rw = cw.groupby("month")["cost_mro"].sum().reset_index()
        all_months = sorted(set(list(rt["month"]) + list(rw["month"])))
        fig = go.Figure()
        fig.add_trace(go.Bar(x=rt["month"], y=rt["cost_mro"]/1e6, name="Transport", marker_color=COLORS["primary"]))
        fig.add_trace(go.Bar(x=rw["month"], y=rw["cost_mro"]/1e6, name="Déchets", marker_color=COLORS["info"]))
        fig.update_layout(barmode="group")
        apply_layout(fig, height=260)
        fig.update_layout(yaxis_title="M MRO", legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_r:
        section_header("Tonnage déchets mensuel")
        tw = cw.groupby("month")["weight_tons"].sum().reset_index()
        fig2 = go.Figure(go.Scatter(
            x=tw["month"], y=tw["weight_tons"], mode="lines+markers",
            fill="tozeroy", fillcolor="rgba(55,138,221,.1)",
            line=dict(color=COLORS["info"], width=2.5), marker=dict(size=5)
        ))
        apply_layout(fig2, height=260)
        fig2.update_layout(yaxis_title="Tonnes")
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Comparative sector view ────────────────────────────────────────────────
    section_header("Comparaison — tous clients par secteur")
    all_rev = df_t.groupby(["client_name","client_sector"])["cost_mro"].sum().reset_index()
    all_rev = all_rev.sort_values("cost_mro", ascending=True).tail(20)
    fig3 = go.Figure(go.Bar(
        x=all_rev["cost_mro"]/1e6,
        y=all_rev["client_name"],
        orientation="h",
        marker_color=[SECTOR_COLORS.get(s, COLORS["muted"]) for s in all_rev["client_sector"]],
        text=[f"{v/1e6:.1f}M" for v in all_rev["cost_mro"]],
        textposition="outside",
    ))
    apply_layout(fig3, height=380)
    fig3.update_layout(xaxis_title="M MRO")
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # Legend
    sectors_present = all_rev["client_sector"].unique()
    legend_html = "&nbsp;&nbsp;".join([
        f'<span style="display:inline-flex;align-items:center;gap:5px;font-size:11px;color:{COLORS["muted"]};">'
        f'<span style="width:10px;height:10px;border-radius:2px;background:{SECTOR_COLORS.get(s,COLORS["muted"])};display:inline-block;"></span>{s}</span>'
        for s in sectors_present
    ])
    st.markdown(f"<div style='margin-top:4px;'>{legend_html}</div>", unsafe_allow_html=True)

    # ── Client directory table ─────────────────────────────────────────────────
    section_header("Répertoire clients complet")
    rev_all = df_t.groupby("client_id").agg(trajets=("trip_id","count"), ca_transport=("cost_mro","sum")).reset_index()
    waste_all = df_w.groupby("client_id").agg(collectes=("collect_id","count"), ca_dechets=("cost_mro","sum")).reset_index()
    full = df_c.merge(rev_all, left_on="id", right_on="client_id", how="left").fillna(0)
    full = full.merge(waste_all, left_on="id", right_on="client_id", how="left").fillna(0)
    full["CA total"] = ((full["ca_transport"] + full["ca_dechets"]) / 1e6).round(2).astype(str) + " M MRO"
    full["Trajets"] = full["trajets"].astype(int)
    full["Collectes"] = full["collectes"].astype(int)
    display = full[["id","name","sector","city","contract","Trajets","Collectes","CA total"]]
    display.columns = ["ID","Client","Secteur","Ville","Contrat","Trajets","Collectes","CA Total"]
    st.dataframe(display, use_container_width=True, hide_index=True)
