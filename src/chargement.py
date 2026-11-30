"""Chargement des fichiers traités et du modèle, avec mise en cache Streamlit."""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pandas as pd
import streamlit as st

from src import config
from src.modele import ModeleRisque, construire_matrice


class ChargeurDonnees:
    """Point d'accès unique aux données de l'application (lecture seule)."""

    @staticmethod
    def donnees_disponibles() -> bool:
        return all(p.exists() for p in (config.FICHIER_COMPTES, config.FICHIER_ENTREPRISES,
                                        config.FICHIER_QUALITE, config.FICHIER_MODELE))

    # Les grandes tables sont partagées sans copie entre les exécutions (st.cache_resource) ;
    # les pages ne doivent donc jamais les modifier en place.
    @staticmethod
    @st.cache_resource(show_spinner=False)
    def comptes() -> pd.DataFrame:
        return pd.read_parquet(config.FICHIER_COMPTES)

    @staticmethod
    @st.cache_resource(show_spinner=False)
    def entreprises() -> pd.DataFrame:
        return pd.read_parquet(config.FICHIER_ENTREPRISES)

    @staticmethod
    @st.cache_resource(show_spinner=False)
    def matrice() -> pd.DataFrame:
        """Variables du modèle pour chaque exercice (fiche, simulateur, segmentation)."""
        return construire_matrice(ChargeurDonnees.comptes(), ChargeurDonnees.entreprises())

    @staticmethod
    @st.cache_resource(show_spinner=False)
    def modele() -> ModeleRisque:
        """Charge le modèle entraîné ; s'il est illisible (versions de bibliothèques
        différentes, par exemple sur un hébergement en ligne), il est réentraîné à
        partir des fichiers traités (environ une minute)."""
        try:
            modele = ModeleRisque.charger()
            modele.probabilite(ChargeurDonnees.matrice().head(5))
            return modele
        except Exception:
            modele = ModeleRisque()
            modele.entrainer(ChargeurDonnees.matrice())
            return modele

    @staticmethod
    @st.cache_data(show_spinner=False)
    def qualite() -> dict:
        return json.loads(config.FICHIER_QUALITE.read_text(encoding="utf-8"))

    @staticmethod
    @st.cache_data(show_spinner=False)
    def geojson() -> dict:
        return json.loads(config.FICHIER_GEOJSON.read_text(encoding="utf-8"))

    @staticmethod
    @st.cache_data(show_spinner=False)
    def noms_departements() -> dict[str, str]:
        geo = json.loads(config.FICHIER_GEOJSON.read_text(encoding="utf-8"))
        noms = {f["properties"]["code"]: f["properties"]["nom"] for f in geo["features"]}
        noms.update({"971": "Guadeloupe", "972": "Martinique", "973": "Guyane", "974": "La Réunion",
                     "976": "Mayotte"})
        return noms

    @staticmethod
    def manifeste() -> dict | None:
        if config.FICHIER_MANIFESTE.exists():
            return json.loads(config.FICHIER_MANIFESTE.read_text(encoding="utf-8"))
        return None

    @staticmethod
    def rafraichir() -> tuple[bool, str]:
        """Retélécharge les sources (API data.gouv.fr), relance la préparation et vide les caches."""
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        for script, options in (("telecharger_donnees.py", ["--rafraichir"]), ("preparer_donnees.py", [])):
            resultat = subprocess.run([sys.executable, str(config.RACINE / "scripts" / script), *options],
                                      capture_output=True, text=True, env=env, cwd=config.RACINE,
                                      encoding="utf-8", errors="replace")
            if resultat.returncode != 0:
                return False, (resultat.stderr or resultat.stdout)[-800:]
        st.cache_data.clear()
        st.cache_resource.clear()
        return True, ""
