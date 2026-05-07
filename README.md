# 🛢️ MauriLog — Dashboard Streamlit

**Oil & Gas Transportation Dashboard**  
Mauritanie · Suivi transport · Gestion déchets · Clients · GPS

---

## 🚀 Installation rapide

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Générer les données de démonstration
python data/generate_data.py

# 3. Lancer le dashboard
streamlit run app.py
```

Le dashboard s'ouvre automatiquement sur **http://localhost:8501**

---

## 📁 Structure du projet

```
maurilog/
├── app.py                    # Point d'entrée principal
├── requirements.txt
├── .streamlit/
│   └── config.toml           # Thème dark MauriLog
├── data/
│   ├── generate_data.py      # Générateur de données historiques
│   ├── transport_history.csv # 800 trajets (auto-généré)
│   ├── waste_history.csv     # 600 collectes déchets (auto-généré)
│   ├── truck_gps.csv         # Positions GPS flotte
│   ├── clients.csv           # 8 clients (SMHPM, Tasiast, SNIM...)
│   └── trucks.csv            # 8 camions flotte
├── pages/
│   ├── dashboard.py          # 🏠 Tableau de bord exécutif
│   ├── transport.py          # 🚛 Historique transport
│   ├── waste.py              # ♻️  Suivi & historique déchets
│   ├── clients.py            # 👥 Clients & contrats
│   ├── gps.py                # 🗺️  Suivi GPS temps réel
│   └── analytics.py          # 📊 Analyse & rapports
└── utils/
    └── helpers.py            # Thème, loaders, KPI cards
```

---

## 📊 Pages du dashboard

| Page | Contenu |
|------|---------|
| **Tableau de bord exécutif** | KPIs globaux, revenus, ponctualité, alertes |
| **Historique Transport** | 800 trajets filtrables, perf camions, chauffeurs |
| **Gestion Déchets** | 600 collectes, conformité, CO₂, recyclage |
| **Clients & Contrats** | 8 clients mauritaniens, analyse individuelle |
| **Suivi GPS** | Carte Mapbox, statuts temps réel, carburant |
| **Analyse & Rapports** | Finance, environnement, benchmark, export CSV |

---

## 🔗 Intégration données réelles

Pour connecter vos données réelles, modifiez `data/generate_data.py` ou remplacez les CSV par vos propres fichiers en respectant le même schéma de colonnes.

Pour le GPS temps réel, intégrez votre API dans `pages/gps.py` (Traccar, Wialon, etc.)

---

*MauriLog v2.4 · © 2025 · Développé avec Streamlit + Plotly*
