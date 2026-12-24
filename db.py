"""Fonctions de base de données (SQLite) pour Gaspi'Campus."""
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "gaspi.db"
UPLOADS_DIR = BASE_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)

STATUTS = ["Nouveau", "En cours", "Résolu", "Non justifié"]
TYPES = [
    "Lumières allumées",
    "Ordinateurs allumés",
    "Chauffage / clim fenêtre ouverte",
    "Projecteur ou écran en marche",
]
EXTENSIONS_PHOTO = {".jpg", ".jpeg", ".png", ".webp"}
TAILLE_MAX_PHOTO = 5 * 1024 * 1024  # 5 Mo


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS signalements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date_heure TEXT NOT NULL,
                type TEXT NOT NULL,
                batiment TEXT NOT NULL,
                salle TEXT,
                commentaire TEXT,
                photo TEXT,
                statut TEXT NOT NULL DEFAULT 'Nouveau',
                date_traitement TEXT,
                commentaire_gestionnaire TEXT
            )"""
        )


def sauver_photo(fichier):
    """Enregistre la photo téléversée et renvoie son chemin relatif, ou None."""
    if fichier is None:
        return None
    ext = Path(fichier.name).suffix.lower()
    if ext not in EXTENSIONS_PHOTO:
        raise ValueError("Format de photo non accepté (jpg, png ou webp).")
    donnees = fichier.getvalue()
    if len(donnees) > TAILLE_MAX_PHOTO:
        raise ValueError("Photo trop lourde (5 Mo maximum).")
    nom = f"{uuid.uuid4().hex}{ext}"
    (UPLOADS_DIR / nom).write_bytes(donnees)
    return f"uploads/{nom}"


def ajouter_signalement(type_, batiment, salle, commentaire, photo=None):
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """INSERT INTO signalements
               (date_heure, type, batiment, salle, commentaire, photo)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                datetime.now().isoformat(timespec="minutes"),
                type_,
                batiment.strip(),
                salle.strip(),
                commentaire.strip(),
                photo,
            ),
        )


def lister_signalements():
    with closing(get_conn()) as conn:
        return pd.read_sql(
            "SELECT * FROM signalements ORDER BY date_heure DESC", conn
        )


def maj_statut(id_, statut, commentaire_gestionnaire):
    date_traitement = (
        datetime.now().isoformat(timespec="minutes")
        if statut in ("Résolu", "Non justifié")
        else None
    )
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """UPDATE signalements
               SET statut = ?, commentaire_gestionnaire = ?, date_traitement = ?
               WHERE id = ?""",
            (statut, commentaire_gestionnaire.strip(), date_traitement, id_),
        )


init_db()
