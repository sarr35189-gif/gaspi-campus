import hmac
from pathlib import Path

import streamlit as st

import db
import style
import recap

st.set_page_config(page_title="Espace gestionnaire", page_icon="🔧")
style.fond()
st.title("🔧 Espace gestionnaire")

try:
    mot_de_passe = st.secrets["MANAGER_PASSWORD"]
except Exception:
    st.error(
        "Mot de passe non configuré. Crée le fichier .streamlit/secrets.toml "
        "(voir secrets.toml.example)."
    )
    st.stop()

if not st.session_state.get("gestionnaire"):
    saisie = st.text_input("Mot de passe", type="password")
    if st.button("Se connecter"):
        if hmac.compare_digest(saisie, str(mot_de_passe)):
            st.session_state["gestionnaire"] = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")
    st.stop()

df = db.lister_signalements()

if not df.empty:
    with st.expander("📧 Récapitulatif hebdomadaire (à copier dans un e-mail)"):
        texte = recap.recap_hebdo(df)
        st.text_area("Texte du récapitulatif", texte, height=300)
        st.download_button("Télécharger (.txt)", texte.encode("utf-8"), "recapitulatif.txt")

col1, col2 = st.columns([3, 1])
filtre = col1.multiselect("Filtrer par statut", db.STATUTS, default=["Nouveau", "En cours"])
col2.download_button(
    "Export CSV",
    df.to_csv(index=False).encode("utf-8"),
    "signalements.csv",
    "text/csv",
)

vue = df[df["statut"].isin(filtre)] if filtre else df
st.write(f"{len(vue)} signalement(s)")

for _, s in vue.iterrows():
    titre = f"#{s['id']} · {s['batiment']} {s['salle'] or ''} · {s['type']} · {s['statut']}"
    with st.expander(titre):
        st.write(f"🕒 {s['date_heure']}")
        if s["commentaire"]:
            st.write(f"💬 {s['commentaire']}")
        if s["photo"]:
            chemin = Path(db.BASE_DIR) / s["photo"]
            if chemin.exists():
                st.image(str(chemin), width=300)
        with st.form(f"form_{s['id']}"):
            statut = st.selectbox(
                "Statut", db.STATUTS, index=db.STATUTS.index(s["statut"])
            )
            note = st.text_input(
                "Commentaire du gestionnaire",
                value=s["commentaire_gestionnaire"] or "",
            )
            if st.form_submit_button("Enregistrer"):
                db.maj_statut(int(s["id"]), statut, note)
                st.rerun()

if st.button("Se déconnecter"):
    st.session_state["gestionnaire"] = False
    st.rerun()
