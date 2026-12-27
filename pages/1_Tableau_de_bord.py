import pandas as pd
import plotly.express as px
import streamlit as st

import db
import style
import impact

st.set_page_config(page_title="Tableau de bord", page_icon="📊")
style.fond()
st.title("📊 Tableau de bord")

df = db.lister_signalements()

if df.empty:
    st.info("Aucun signalement pour le moment.")
    st.stop()

df = impact.ajouter_impact(df)

total = len(df)
traites = int(df["statut"].isin(["Résolu", "Non justifié"]).sum())
resolus = int((df["statut"] == "Résolu").sum())

c1, c2, c3 = st.columns(3)
c1.metric("Signalements", total)
c2.metric("Résolus", resolus)
c3.metric("Taux de traitement", f"{round(100 * traites / total)} %")

st.subheader("Impact estimé (signalements résolus)")
kwh = df["kwh"].sum()
co2 = df["co2_kg"].sum()
kwh_min, kwh_max = df["kwh_min"].sum(), df["kwh_max"].sum()
co2_min, co2_max = df["co2_min_kg"].sum(), df["co2_max_kg"].sum()

c4, c5, c6 = st.columns(3)
c4.metric("Énergie évitée (probable)", f"{kwh:.1f} kWh")
c4.caption(f"Fourchette : {kwh_min:.1f} à {kwh_max:.1f} kWh")
c5.metric("CO₂ évité (probable)", f"{co2:.2f} kg")
c5.caption(f"Fourchette : {co2_min:.2f} à {co2_max:.2f} kg")
c6.metric("Panneau solaire (1 an)", f"{kwh / impact.KWH_PAR_PANNEAU_AN:.2f}")
c6.caption(
    f"Fourchette : {kwh_min / impact.KWH_PAR_PANNEAU_AN:.2f} "
    f"à {kwh_max / impact.KWH_PAR_PANNEAU_AN:.2f}"
)
st.caption(
    "Ce sont des estimations basées sur des hypothèses, pas des mesures. "
    "La fourchette va du scénario prudent (durée évitée courte) au scénario haut "
    "(durée évitée longue). Dernière métrique : énergie évitée rapportée à la "
    "production annuelle d'un panneau solaire."
)
with st.expander("Hypothèses de calcul"):
    st.caption("Les valeurs sont données sous la forme : prudent / probable / haut.")
    st.dataframe(impact.tableau_hypotheses(), hide_index=True)

st.subheader("Par bâtiment et par type")
st.plotly_chart(px.histogram(df, x="batiment", color="type"), width="stretch")

st.subheader("Par semaine")
df["date_heure"] = pd.to_datetime(df["date_heure"])
df["semaine"] = df["date_heure"].dt.to_period("W").apply(
    lambda p: p.start_time.strftime("%Y-%m-%d")
)
par_semaine = df.groupby("semaine").size().reset_index(name="signalements")
st.plotly_chart(px.bar(par_semaine, x="semaine", y="signalements"), width="stretch")

st.subheader("Par statut")
st.plotly_chart(px.pie(df, names="statut"), width="stretch")
