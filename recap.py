"""Récapitulatif hebdomadaire à envoyer au gestionnaire."""
from datetime import datetime, timedelta

import pandas as pd

import impact


def recap_hebdo(df, jours=7):
    """Renvoie un texte prêt à copier dans un e-mail."""
    fin = datetime.now()
    debut = fin - timedelta(days=jours)
    d = df.copy()
    d["date_heure"] = pd.to_datetime(d["date_heure"])
    recents = d[d["date_heure"] >= debut]

    lignes = [
        "Bonjour,",
        "",
        f"Voici le récapitulatif Gaspi'Campus du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}.",
        "",
        f"Nouveaux signalements sur la période : {len(recents)}",
    ]

    a_traiter = d[d["statut"].isin(["Nouveau", "En cours"])].sort_values("date_heure")
    lignes.append(f"Signalements à traiter (au total) : {len(a_traiter)}")
    lignes.append("")

    if a_traiter.empty:
        lignes.append("Aucun signalement en attente. Merci !")
    else:
        lignes.append("Signalements à traiter :")
        for _, s in a_traiter.iterrows():
            salle = f" - {s['salle']}" if s["salle"] else ""
            lignes.append(
                f"- {s['date_heure']:%d/%m %H:%M} | {s['batiment']}{salle} | "
                f"{s['type']} | {s['statut']}"
            )

    resolus = impact.ajouter_impact(d)
    resolus = resolus[resolus["statut"] == "Résolu"]
    lignes += [
        "",
        f"Signalements résolus (au total) : {len(resolus)}",
        f"Impact estimé : {resolus['kwh'].sum():.1f} kWh et "
        f"{resolus['co2_kg'].sum():.2f} kg de CO2 évités (estimations, pas des mesures).",
        "",
        "Merci pour votre aide,",
        "L'équipe Gaspi'Campus",
    ]
    return "\n".join(lignes)
