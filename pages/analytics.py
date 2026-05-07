"""MauriLog – Analytics & Reports page."""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.helpers import (
    inject_css, load_transport, load_waste, section_header,
    apply_layout, metric_card, COLORS, page_header, SECTOR_COLORS
)


def show():
    inject_css()
    page_header("📊 Analyse & Rapports",
                "Tableaux croisés · KPIs avancés · Optimisation coûts · Export")

    df_t = load_transport()
    df_w = load_waste()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Performance globale",
        "💰 Analyse financière",
        "🌍 Environnement & CO₂",
        "🏆 Classements & Benchmark",
    ])

    # Tab 1 – Performance
    with tab1:
        section_header("Taux de ponctualité — tendance mensuelle")
        monthly_pct = df_t.groupby("month").apply(
            lambda x: round((x["status"]=="Livré").mean()*100,1)
        ).reset_index()
        monthly_pct.columns = ["month","pct"]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=monthly_pct["month"], y=monthly_pct["pct"],
                                  mode="lines+markers+text",
                                  line=dict(color=COLORS["success"], width=2.5),
                                  marker=dict(size=6, color=COLORS["success"]),
                                  text=[f"{v}%" for v in monthly_pct["pct"]],
                                  textposition="top center", textfont=dict(size=9),
                                  fill="tozeroy", fillcolor="rgba(29,158,117,.08)"))
        fig.add_hline(y=90, line_dash="dash", line_color=COLORS["warning"],
                      annotation_text="Objectif 90%", annotation_font_size=10)
        apply_layout(fig, height=260)
        fig.update_layout(yaxis=dict(range=[0,105], title="%"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        col_l, col_r = st.columns(2)
        with col_l:
            section_header("Durée moyenne de trajet par type de camion")
            by_type = df_t.groupby("truck_type")["duration_h"].mean().sort_values().reset_index()
            fig2 = go.Figure(go.Bar(
                x=by_type["duration_h"], y=by_type["truck_type"], orientation="h",
                marker_color=COLORS["primary"],
                text=[f"{v:.1f}h" for v in by_type["duration_h"]],
                textposition="outside",
            ))
            apply_layout(fig2, height=220)
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

        with col_r:
            section_header("Retard moyen mensuel (minutes)")
            delay_m = df_t.groupby("month")["delay_min"].mean().reset_index()
            fig3 = go.Figure(go.Scatter(
                x=delay_m["month"], y=delay_m["delay_min"],
                mode="lines+markers", fill="tozeroy",
                fillcolor="rgba(245,158,11,.1)",
                line=dict(color=COLORS["warning"], width=2),
                marker=dict(size=5),
            ))
            fig3.add_hline(y=20, line_dash="dot", line_color=COLORS["danger"],
                           annotation_text="Seuil 20min", annotation_font_size=9)
            apply_layout(fig3, height=220)
            st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

        section_header("Matrice : Volume vs Distance par secteur")
        scatter_data = df_t.groupby("client_sector").agg(
            distance=("distance_km","mean"),
            volume=("volume_m3","mean"),
            revenus=("cost_mro","sum"),
        ).reset_index()
        fig4 = go.Figure()
        for _, row in scatter_data.iterrows():
            fig4.add_trace(go.Scatter(
                x=[row["distance"]], y=[row["volume"]],
                mode="markers+text",
                marker=dict(size=row["revenus"]/scatter_data["revenus"].max()*60+10,
                             color=SECTOR_COLORS.get(row["client_sector"], COLORS["muted"]),
                             opacity=.75, line=dict(width=1, color="rgba(255,255,255,.3)")),
                text=[row["client_sector"]], textposition="top center",
                textfont=dict(size=10),
                name=row["client_sector"], showlegend=False,
            ))
        apply_layout(fig4, height=320)
        fig4.update_layout(xaxis_title="Distance moyenne (km)", yaxis_title="Volume moyen (m³)",
                           title=dict(text="Taille des bulles = CA total", font=dict(size=11)))
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

    # Tab 2 – Finance
    with tab2:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            section_header("Coût par km — distribution par camion")
            df_t["cost_km"] = df_t["cost_mro"] / df_t["distance_km"].replace(0,1)
            box_data = df_t.groupby("truck_id")["cost_km"].apply(list).reset_index()
            fig_box = go.Figure()
            for _, row in box_data.iterrows():
                fig_box.add_trace(go.Box(y=row["cost_km"], name=row["truck_id"],
                                          marker_color=COLORS["primary"], line_color=COLORS["primary"],
                                          fillcolor=f"rgba(200,146,42,.25)", showlegend=False))
            apply_layout(fig_box, height=300)
            fig_box.update_layout(yaxis_title="MRO / km")
            st.plotly_chart(fig_box, use_container_width=True, config={"displayModeBar": False})

        with col_f2:
            section_header("Répartition coûts transport vs déchets")
            labels = ["Transport", "Collecte déchets"]
            values = [df_t["cost_mro"].sum(), df_w["cost_mro"].sum()]
            fig_p = go.Figure(go.Pie(labels=labels, values=values, hole=.55,
                                      marker_colors=[COLORS["primary"], COLORS["info"]]))
            apply_layout(fig_p, height=300)
            fig_p.add_annotation(text=f"{sum(values)/1e6:.1f}M\nMRO",
                                   x=.5, y=.5, showarrow=False,
                                   font=dict(size=14, color=COLORS["text"]))
            st.plotly_chart(fig_p, use_container_width=True, config={"displayModeBar": False})

        section_header("Évolution coût opérationnel total (mensuel)")
        rev_t = df_t.groupby("month")["cost_mro"].sum()
        rev_w = df_w.groupby("month")["cost_mro"].sum()
        all_months = sorted(set(list(rev_t.index) + list(rev_w.index)))
        total = [(rev_t.get(m,0) + rev_w.get(m,0))/1e6 for m in all_months]
        cum = np.cumsum(total)
        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(x=all_months, y=total, name="Mensuel",
                                  marker_color=COLORS["primary"], opacity=.8))
        fig_rev.add_trace(go.Scatter(x=all_months, y=cum, name="Cumulé",
                                      line=dict(color=COLORS["info"], width=2, dash="dot"),
                                      yaxis="y2", mode="lines+markers", marker=dict(size=4)))
        apply_layout(fig_rev, height=280)
        fig_rev.update_layout(
            yaxis=dict(title="M MRO"),
            yaxis2=dict(overlaying="y", side="right", title="Cumulé (M MRO)",
                        gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_rev, use_container_width=True, config={"displayModeBar": False})

        section_header("Coût moyen par collecte de déchets — par type")
        wtype_cost = df_w.groupby("waste_type").agg(
            cout_moy=("cost_mro","mean"),
            tonnage_moy=("weight_tons","mean"),
        ).reset_index().sort_values("cout_moy")
        fig_wc = go.Figure()
        fig_wc.add_trace(go.Bar(x=wtype_cost["cout_moy"], y=wtype_cost["waste_type"],
                                 orientation="h", marker_color=COLORS["info"],
                                 name="Coût moyen (MRO)"))
        apply_layout(fig_wc, height=280)
        fig_wc.update_layout(xaxis_title="MRO / collecte")
        st.plotly_chart(fig_wc, use_container_width=True, config={"displayModeBar": False})

    # Tab 3 – Environnement
    with tab3:
        c1,c2,c3 = st.columns(3)
        total_co2 = df_w["co2_tons"].sum()
        recycled_t = df_w[df_w["disposal_method"]=="Centre de recyclage"]["weight_tons"].sum()
        buried_t   = df_w[df_w["disposal_method"]=="Enfouissement technique"]["weight_tons"].sum()
        total_w    = df_w["weight_tons"].sum()
        with c1: st.markdown(metric_card("CO₂ total émis", f"{total_co2:.0f} t", None, "warn", "🌍"), unsafe_allow_html=True)
        with c2: st.markdown(metric_card("Taux recyclage", f"{recycled_t/total_w*100:.1f}%", "Objectif 50%", "up", "♻️"), unsafe_allow_html=True)
        with c3: st.markdown(metric_card("Réduction enfouissement", f"{100-buried_t/total_w*100:.0f}%", "vs baseline", "up", "🌱"), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        col_e1, col_e2 = st.columns(2)
        with col_e1:
            section_header("CO₂ par mode de traitement")
            co2_disp = df_w.groupby("disposal_method")["co2_tons"].sum().sort_values().reset_index()
            cmap_disp = {"Traitement certifié":"#1D9E75","Incinération contrôlée":"#F59E0B",
                         "Centre de recyclage":"#378ADD","Enfouissement technique":"#E24B4A",
                         "Valorisation énergétique":"#A78BFA"}
            fig_e = go.Figure(go.Bar(
                x=co2_disp["co2_tons"], y=co2_disp["disposal_method"], orientation="h",
                marker_color=[cmap_disp.get(d, COLORS["muted"]) for d in co2_disp["disposal_method"]],
                text=[f"{v:.1f} t" for v in co2_disp["co2_tons"]], textposition="outside",
            ))
            apply_layout(fig_e, height=260)
            st.plotly_chart(fig_e, use_container_width=True, config={"displayModeBar": False})

        with col_e2:
            section_header("Score environnemental mensuel")
            monthly_env = df_w.groupby("month").apply(
                lambda x: round(
                    (x[x["disposal_method"]=="Centre de recyclage"]["weight_tons"].sum() +
                     x[x["disposal_method"]=="Valorisation énergétique"]["weight_tons"].sum()) /
                    x["weight_tons"].sum() * 100 if x["weight_tons"].sum() > 0 else 0, 1
                )
            ).reset_index()
            monthly_env.columns = ["month","score"]
            fig_sc = go.Figure(go.Scatter(
                x=monthly_env["month"], y=monthly_env["score"],
                mode="lines+markers", fill="tozeroy",
                fillcolor="rgba(55,138,221,.1)",
                line=dict(color=COLORS["info"], width=2.5),
                marker=dict(size=6, color=COLORS["info"]),
            ))
            fig_sc.add_hline(y=50, line_dash="dash", line_color=COLORS["success"],
                              annotation_text="Cible 50%", annotation_font_size=9)
            apply_layout(fig_sc, height=260)
            fig_sc.update_layout(yaxis=dict(range=[0,100], title="% déchets valorisés"))
            st.plotly_chart(fig_sc, use_container_width=True, config={"displayModeBar": False})

    # Tab 4 – Benchmark
    with tab4:
        section_header("Top 5 chauffeurs — ponctualité")
        drv = df_t.groupby("driver").agg(
            trajets=("trip_id","count"),
            ponctualite=("status", lambda x: round((x=="Livré").mean()*100,1)),
            retard=("delay_min","mean"),
            distance=("distance_km","sum"),
        ).reset_index().sort_values("ponctualite",ascending=False).head(5)
        fig_drv = go.Figure(go.Bar(
            x=drv["ponctualite"], y=drv["driver"], orientation="h",
            marker_color=[COLORS["success"] if v>=90 else COLORS["warning"] if v>=75 else COLORS["danger"]
                          for v in drv["ponctualite"]],
            text=[f"{v}%" for v in drv["ponctualite"]], textposition="outside",
        ))
        apply_layout(fig_drv, height=240)
        fig_drv.update_layout(xaxis=dict(range=[0,105]))
        st.plotly_chart(fig_drv, use_container_width=True, config={"displayModeBar": False})

        section_header("Benchmark secteurs — coût / distance / ponctualité")
        bench = df_t.groupby("client_sector").agg(
            trajets=("trip_id","count"),
            cout_km=("cost_mro", lambda x: round(x.sum()/df_t.loc[x.index,"distance_km"].sum(),0)),
            ponctualite=("status", lambda x: round((x=="Livré").mean()*100,1)),
            dist_moy=("distance_km","mean"),
            rev_total=("cost_mro","sum"),
        ).reset_index()
        bench["Revenus"] = bench["rev_total"].apply(lambda x: f"{x/1e6:.2f}M MRO")
        bench["Coût/km"] = bench["cout_km"].apply(lambda x: f"{x:.0f} MRO")
        bench["Ponctualité"] = bench["ponctualite"].apply(lambda x: f"{x}%")
        bench["Dist. moy."] = bench["dist_moy"].apply(lambda x: f"{x:.0f} km")
        display = bench[["client_sector","trajets","Revenus","Coût/km","Ponctualité","Dist. moy."]]
        display.columns = ["Secteur","Trajets","Revenus","Coût / km","Ponctualité","Distance moy."]
        st.dataframe(display, use_container_width=True, hide_index=True)

        section_header("Export rapports")
        col_x1, col_x2, col_x3 = st.columns(3)
        with col_x1:
            csv_t = df_t.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️  Transport complet (CSV)", csv_t, "maurilog_transport.csv", "text/csv", use_container_width=True)
        with col_x2:
            csv_w = df_w.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️  Déchets complet (CSV)", csv_w, "maurilog_dechets.csv", "text/csv", use_container_width=True)
        with col_x3:
            combined = pd.concat([
                df_t.assign(source="Transport"),
                df_w.rename(columns={"collect_id":"trip_id","weight_tons":"volume_m3","zone":"origin"}).assign(source="Déchets")
            ], ignore_index=True)
            csv_all = combined.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️  Données consolidées", csv_all, "maurilog_complet.csv", "text/csv", use_container_width=True)
