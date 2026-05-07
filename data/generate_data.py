import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# ── Clients ────────────────────────────────────────────────────────────────────
CLIENTS = [
    {"id": "CLI-001", "name": "SMHPM – Société Mauritanienne des Hydrocarbures", "sector": "Hydrocarbures", "city": "Nouakchott", "contract": "Annuel"},
    {"id": "CLI-002", "name": "Kinross Tasiast Gold Mine", "sector": "Minier", "city": "Inchiri", "contract": "Trimestriel"},
    {"id": "CLI-003", "name": "Mauritanie Électricité (SOMELEC)", "sector": "Énergie", "city": "Nouakchott", "contract": "Annuel"},
    {"id": "CLI-004", "name": "Port Autonome de Nouakchott (PAN)", "sector": "Logistique", "city": "Nouakchott", "contract": "Mensuel"},
    {"id": "CLI-005", "name": "Cimenterie de Mauritanie (CIMAURITANIE)", "sector": "Industrie", "city": "Nouakchott", "contract": "Annuel"},
    {"id": "CLI-006", "name": "Société Nationale Industrielle et Minière (SNIM)", "sector": "Minier", "city": "Zouerate", "contract": "Annuel"},
    {"id": "CLI-007", "name": "Total Mauritanie", "sector": "Hydrocarbures", "city": "Nouakchott", "contract": "Trimestriel"},
    {"id": "CLI-008", "name": "GE Power Mauritanie", "sector": "Énergie", "city": "Nouadhibou", "contract": "Mensuel"},
]

TRUCKS = [
    {"id": "ML-T001", "plate": "NKT-1142-A", "model": "Scania R500", "type": "Citerne 30m³", "driver": "Mokhtar Ould Ahmed", "status": "Actif"},
    {"id": "ML-T002", "plate": "NKT-2287-B", "model": "Mercedes Actros 2545", "type": "Plateau 20T", "driver": "Sidi Mohamed Ould Brahim", "status": "Actif"},
    {"id": "ML-T003", "plate": "NKT-3391-C", "model": "Volvo FH16", "type": "Citerne 40m³", "driver": "Abdallahi Ould Cheikh", "status": "Actif"},
    {"id": "ML-T004", "plate": "NDH-4450-D", "model": "MAN TGX 26.540", "type": "Benne déchets 15m³", "driver": "Ahmed Ould Vall", "status": "Maintenance"},
    {"id": "ML-T005", "plate": "NKT-5512-E", "model": "Scania P410", "type": "Citerne 25m³", "driver": "Isselmou Ould Mohamed", "status": "Actif"},
    {"id": "ML-T006", "plate": "ZRT-6621-F", "model": "Renault T520", "type": "Benne déchets 20m³", "driver": "Cheikh Ould Diallo", "status": "Actif"},
    {"id": "ML-T007", "plate": "NKT-7734-G", "model": "Volvo FMX 460", "type": "Plateau 30T", "driver": "Mamadou Sy", "status": "Actif"},
    {"id": "ML-T008", "plate": "NDH-8845-H", "model": "Mercedes Actros 3348", "type": "Citerne 35m³", "driver": "Brahim Ould Cheikh", "status": "Hors service"},
]

ZONES = ["Zone Industrielle NKT", "Port Autonome", "Tevragh Zeina", "El Mina", "Dar Naim",
         "Inchiri Mine Site", "Zouerate SNIM", "Nouadhibou Nord", "Route Nationale 1",
         "Zone Franche de Nouadhibou"]

WASTE_TYPES = ["Hydrocarbures usagés", "Boues de forage", "Déchets industriels solides",
               "Eaux usées industrielles", "Déchets chimiques", "Résidus métalliques",
               "Emballages contaminés", "Déchets électroniques"]


def generate_transport_history(n=800):
    rows = []
    start = datetime(2023, 1, 1)
    for i in range(n):
        client = random.choice(CLIENTS)
        truck = random.choice([t for t in TRUCKS if t["status"] == "Actif"])
        dep_date = start + timedelta(days=random.randint(0, 540))
        duration_h = round(random.uniform(2, 18), 1)
        distance_km = round(random.uniform(40, 850), 1)
        volume = round(random.uniform(5, 35), 1)
        base_cost = distance_km * 420 + volume * 1200
        cost = round(base_cost * random.uniform(0.9, 1.15))
        fuel_l = round(distance_km * random.uniform(0.28, 0.42), 1)
        delay_min = max(0, int(np.random.normal(0, 25)))
        statuses = ["Livré", "Livré", "Livré", "Livré", "Retard", "Annulé"]
        rows.append({
            "trip_id": f"TR-{2023+i//365}-{str(i).zfill(5)}",
            "date": dep_date.strftime("%Y-%m-%d"),
            "month": dep_date.strftime("%Y-%m"),
            "year": dep_date.year,
            "client_id": client["id"],
            "client_name": client["name"],
            "client_sector": client["sector"],
            "truck_id": truck["id"],
            "truck_model": truck["model"],
            "truck_type": truck["type"],
            "driver": truck["driver"],
            "origin": random.choice(ZONES),
            "destination": random.choice(ZONES),
            "distance_km": distance_km,
            "duration_h": duration_h,
            "volume_m3": volume,
            "fuel_liters": fuel_l,
            "cost_mro": cost,
            "delay_min": delay_min,
            "status": random.choice(statuses),
            "cargo_type": "Hydrocarbures" if client["sector"] == "Hydrocarbures" else random.choice(["Minerai", "Équipements", "Carburant", "Matériaux"]),
        })
    return pd.DataFrame(rows)


def generate_waste_history(n=600):
    rows = []
    start = datetime(2023, 1, 1)
    for i in range(n):
        client = random.choice(CLIENTS)
        truck = random.choice([t for t in TRUCKS if "Benne" in t["type"] or "Citerne" in t["type"]])
        col_date = start + timedelta(days=random.randint(0, 540))
        waste_t = round(random.uniform(0.5, 18), 2)
        zone = random.choice(ZONES)
        wtype = random.choice(WASTE_TYPES)
        fill_pct = round(random.uniform(30, 100), 1)
        cost = round(waste_t * random.uniform(8500, 14000))
        co2 = round(waste_t * random.uniform(0.8, 2.1), 2)
        disposals = ["Traitement certifié", "Incinération contrôlée", "Centre de recyclage", "Enfouissement technique", "Valorisation énergétique"]
        rows.append({
            "collect_id": f"WC-{2023+i//365}-{str(i).zfill(5)}",
            "date": col_date.strftime("%Y-%m-%d"),
            "month": col_date.strftime("%Y-%m"),
            "year": col_date.year,
            "client_id": client["id"],
            "client_name": client["name"],
            "client_sector": client["sector"],
            "truck_id": truck["id"],
            "truck_model": truck["model"],
            "driver": truck["driver"],
            "zone": zone,
            "waste_type": wtype,
            "weight_tons": waste_t,
            "fill_level_pct": fill_pct,
            "cost_mro": cost,
            "co2_tons": co2,
            "disposal_method": random.choice(disposals),
            "compliance": random.choices(["Conforme", "Conforme", "Conforme", "Avertissement", "Non conforme"], weights=[70, 15, 5, 8, 2])[0],
            "certificate_issued": random.choice([True, True, True, False]),
        })
    return pd.DataFrame(rows)


def generate_truck_gps():
    rows = []
    # Nouakchott area bounding box approx: lat 17.9-18.2, lon -16.1 to -15.8
    base_positions = [
        (18.079, -15.965, "ML-T001"), (18.093, -15.980, "ML-T002"),
        (18.065, -15.955, "ML-T003"), (18.110, -15.970, "ML-T005"),
        (18.055, -15.990, "ML-T006"), (18.120, -15.960, "ML-T007"),
    ]
    statuses = ["En route", "Collecte active", "Retour dépôt", "En route", "En route", "Pause"]
    for i, (lat, lon, tid, status) in enumerate(zip(*zip(*base_positions), statuses)):
        rows.append({
            "truck_id": tid,
            "lat": lat + random.uniform(-0.01, 0.01),
            "lon": lon + random.uniform(-0.01, 0.01),
            "speed_kmh": round(random.uniform(0, 75), 1) if status not in ["Collecte active", "Pause"] else 0,
            "fuel_pct": round(random.uniform(25, 95), 1),
            "status": status,
            "last_update": (datetime.now() - timedelta(minutes=random.randint(1, 15))).strftime("%H:%M"),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df_transport = generate_transport_history()
    df_waste = generate_waste_history()
    df_gps = generate_truck_gps()
    df_clients = pd.DataFrame(CLIENTS)
    df_trucks = pd.DataFrame(TRUCKS)

if __name__ == "__main__":
    output_dir = "data"

    df_transport = generate_transport_history()
    df_waste = generate_waste_history()
    df_gps = generate_truck_gps()
    df_clients = pd.DataFrame(CLIENTS)
    df_trucks = pd.DataFrame(TRUCKS)

    df_transport.to_csv(f"{output_dir}/transport_history.csv", index=False)
    df_waste.to_csv(f"{output_dir}/waste_history.csv", index=False)
    df_gps.to_csv(f"{output_dir}/truck_gps.csv", index=False)
    df_clients.to_csv(f"{output_dir}/clients.csv", index=False)
    df_trucks.to_csv(f"{output_dir}/trucks.csv", index=False)

    print("✅ Données générées avec succès")
    print(f"  Transport : {len(df_transport)} trajets")
    print(f"  Déchets   : {len(df_waste)} collectes")
    print(f"  Camions GPS: {len(df_gps)} positions")
