"""Estimation de l'impact (kWh et CO2) des gaspillages résolus, avec fourchette.

ATTENTION : ces valeurs sont des ORDRES DE GRANDEUR, des hypothèses.
À vérifier et à sourcer (Base Empreinte de l'ADEME : base-empreinte.ademe.fr)
avant de les citer dans le dossier. Ce sont des estimations, pas des mesures.

Formules :
    énergie évitée (kWh) = puissance (kW) x durée évitée (h)
    CO2 évité (kg)       = kWh x facteur d'émission (kg CO2e / kWh)

La durée évitée est incertaine : on utilise donc 3 scénarios
    prudent  (durée courte), probable (durée moyenne), haut (durée longue).
"""
import pandas as pd

# Facteurs d'émission (kg CO2e par kWh) - À VÉRIFIER dans la Base Empreinte
FACTEURS = {
    "électricité": 0.052,  # ADEME Base Empreinte, mix moyen France continentale 2024
    "gaz": 0.215,          # ADEME Base Empreinte, gaz naturel mix moyen 2022 (kWh PCS)
}

# Production annuelle d'un panneau solaire (kWh/an) - À VÉRIFIER
KWH_PAR_PANNEAU_AN = 600

# Les 3 scénarios de durée
SCENARIOS = ["prudent", "probable", "haut"]

# Une ligne par type de signalement (les noms doivent être identiques à db.TYPES)
# duree_h = {"prudent": ..., "probable": ..., "haut": ...}  (en heures)
HYPOTHESES = {
    "Lumières allumées": {
        "puissance_kw": 1.0, "energie": "électricité",
        "duree_h": {"prudent": 1.0, "probable": 3.0, "haut": 6.0},
        "hypothese": "Éclairage d'une salle (environ 1 kW)",
    },
    "Ordinateurs allumés": {
        "puissance_kw": 0.1, "energie": "électricité",
        "duree_h": {"prudent": 2.0, "probable": 4.0, "haut": 8.0},
        "hypothese": "Un poste (environ 100 W)",
    },
    "Chauffage / clim fenêtre ouverte": {
        "puissance_kw": 1.5, "energie": "gaz",
        "duree_h": {"prudent": 1.0, "probable": 2.0, "haut": 4.0},
        "hypothese": "Estimation prudente : environ 1,5 kW",
    },
    "Projecteur ou écran en marche": {
        "puissance_kw": 0.25, "energie": "électricité",
        "duree_h": {"prudent": 1.0, "probable": 3.0, "haut": 5.0},
        "hypothese": "Vidéoprojecteur (environ 250 W)",
    },
}


def estimer(type_, scenario="probable"):
    """Renvoie (kWh, kg CO2) évités pour un signalement résolu de ce type."""
    h = HYPOTHESES.get(type_)
    if h is None:
        return 0.0, 0.0
    kwh = h["puissance_kw"] * h["duree_h"][scenario]
    co2 = kwh * FACTEURS[h["energie"]]
    return kwh, co2


def ajouter_impact(df):
    """Ajoute les colonnes d'impact (non nulles seulement si statut = Résolu).

    kwh, co2_kg                 : scénario probable
    kwh_min, co2_min_kg         : scénario prudent
    kwh_max, co2_max_kg         : scénario haut
    """
    df = df.copy()
    colonnes = {
        "probable": ("kwh", "co2_kg"),
        "prudent": ("kwh_min", "co2_min_kg"),
        "haut": ("kwh_max", "co2_max_kg"),
    }
    for scenario, (col_kwh, col_co2) in colonnes.items():
        valeurs = df["type"].map(lambda t: estimer(t, scenario))
        df[col_kwh] = [v[0] for v in valeurs]
        df[col_co2] = [v[1] for v in valeurs]
    non_resolu = df["statut"] != "Résolu"
    toutes = [c for paire in colonnes.values() for c in paire]
    df.loc[non_resolu, toutes] = 0.0
    return df


def tableau_hypotheses():
    """Tableau des hypothèses, pour l'afficher dans l'application."""
    lignes = []
    for type_, h in HYPOTHESES.items():
        d = h["duree_h"]
        kwh_min, co2_min = estimer(type_, "prudent")
        kwh, co2 = estimer(type_, "probable")
        kwh_max, co2_max = estimer(type_, "haut")
        lignes.append({
            "Type": type_,
            "Hypothèse": h["hypothese"],
            "Durée évitée (h)": f"{d['prudent']:g} / {d['probable']:g} / {d['haut']:g}",
            "kWh évités": f"{kwh_min:g} / {kwh:g} / {kwh_max:g}",
            "kg CO₂ évités": f"{co2_min:.3f} / {co2:.3f} / {co2_max:.3f}",
        })
    return pd.DataFrame(lignes)
