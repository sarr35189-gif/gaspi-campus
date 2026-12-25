"""Habillage : image de fond pour toute l'application (facultatif)."""
import base64
from pathlib import Path

import streamlit as st

FOND = Path(__file__).parent / "assets" / "fond.jpg"

# Voile blanc par-dessus la photo : 0.0 = photo pure, 1.0 = fond tout blanc.
# Plus le nombre est grand, plus le texte est lisible.
VOILE = 0.65


@st.cache_data
def _image_en_texte(chemin: str) -> str:
    return base64.b64encode(Path(chemin).read_bytes()).decode()


def fond():
    """Met assets/fond.jpg en fond de page. Ne fait rien si l'image n'existe pas."""
    if not FOND.exists():
        return
    img = _image_en_texte(str(FOND))
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
                linear-gradient(rgba(255,255,255,{VOILE}), rgba(255,255,255,{VOILE})),
                url("data:image/jpeg;base64,{img}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        [data-testid="stHeader"] {{ background: transparent; }}
        </style>
        """,
        unsafe_allow_html=True,
    )