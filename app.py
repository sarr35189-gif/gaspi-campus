import streamlit as st

import db

st.set_page_config(page_title="Gaspi'Campus", page_icon="💡")

st.title("💡 Gaspi'Campus")
st.write("Signale un gaspillage d'énergie en 30 secondes.")

with st.form("signalement", clear_on_submit=True):
    type_ = st.selectbox("Type de gaspillage", db.TYPES)
    batiment = st.text_input("Bâtiment *", placeholder="Ex : Bâtiment A")
    salle = st.text_input("Salle", placeholder="Ex : Amphi 2")
    commentaire = st.text_area("Commentaire (facultatif)")
    photo = st.file_uploader(
        "Photo (facultative)", type=["jpg", "jpeg", "png", "webp"]
    )
    st.caption(
        "📷 Merci d'éviter les photos montrant des personnes : "
        "on signale des situations, jamais des personnes."
    )
    envoyer = st.form_submit_button("Envoyer")

if envoyer:
    if not batiment.strip():
        st.error("Merci d'indiquer le bâtiment.")
    else:
        try:
            chemin = db.sauver_photo(photo)
            db.ajouter_signalement(type_, batiment, salle, commentaire, chemin)
            st.success("Merci ! Ton signalement est transmis au gestionnaire.")
        except ValueError as e:
            st.error(str(e))

st.divider()
with st.expander("Données personnelles"):
    st.write(
        "Le signalement est anonyme : aucun compte ni nom n'est demandé. "
        "Seuls le lieu, l'heure, le type, ton commentaire et ta photo "
        "éventuelle sont conservés, pour la durée du projet pilote, "
        "et uniquement pour traiter les gaspillages signalés."
    )
