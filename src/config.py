"""Configuration centrale : chemins, sources de données, référentiels et réglages.

Toutes les constantes partagées par les scripts et l'application sont ici.
"""

from __future__ import annotations

from pathlib import Path

NOM_APP = "NEBULA"
# Adresse de l'application en ligne (Streamlit Community Cloud), à compléter après déploiement
URL_APPLICATION = "https://<nom>.streamlit.app"
SOUS_NOM = "Risk Intelligence"

# ---------------------------------------------------------------------------
# Chemins
# ---------------------------------------------------------------------------
RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DONNEES = RACINE / "data"
DOSSIER_BRUT = DOSSIER_DONNEES / "raw"
DOSSIER_TRAITE = DOSSIER_DONNEES / "processed"
DOSSIER_GEO = DOSSIER_DONNEES / "geo"
DOSSIER_MODELES = RACINE / "models"
FICHIER_CSS = RACINE / "assets" / "style.css"

FICHIER_MANIFESTE = DOSSIER_BRUT / "manifeste.json"
BRUT_RATIOS = DOSSIER_BRUT / "ratios_2020_2024.parquet"
BRUT_UNITES = DOSSIER_BRUT / "sirene_unites_legales.parquet"
BRUT_SIEGES = DOSSIER_BRUT / "sirene_sieges.parquet"

FICHIER_ENTREPRISES = DOSSIER_TRAITE / "entreprises.parquet"
FICHIER_COMPTES = DOSSIER_TRAITE / "comptes.parquet"
FICHIER_QUALITE = DOSSIER_TRAITE / "qualite.json"
FICHIER_MODELE = DOSSIER_MODELES / "modele_risque.joblib"
FICHIER_GEOJSON = DOSSIER_GEO / "departements.geojson"

# ---------------------------------------------------------------------------
# Sources (Licence Ouverte / Etalab 2.0)
# ---------------------------------------------------------------------------
API_DATAGOUV = "https://www.data.gouv.fr/api/1/datasets/{id}/"

ID_JEU_RATIOS = "63cb2e29b22886911440440d"  # Ratios financiers (BCE / INPI)
PAGE_JEU_RATIOS = "https://www.data.gouv.fr/datasets/ratios-financiers-bce-inpi"
ID_JEU_SIRENE = "5b7ffc618b4c4169d30727e0"  # Base Sirene (Insee)
PAGE_JEU_SIRENE = ("https://www.data.gouv.fr/datasets/"
                   "base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret")
URL_GEOJSON = ("https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/"
               "departements-version-simplifiee.geojson")

# Exercices retenus (date de clôture) : 2025 est encore très incomplet.
ANNEE_MIN, ANNEE_MAX = 2020, 2024
ANNEES = list(range(ANNEE_MIN, ANNEE_MAX + 1))

# ---------------------------------------------------------------------------
# Échantillon et modèle
# ---------------------------------------------------------------------------
TAILLE_ECHANTILLON = 120_000      # entreprises tirées au hasard (graine fixe)
GRAINE = 42
HORIZON_CESSATION_MOIS = 24       # cible : cessation dans les 24 mois suivant la clôture
NIVEAUX = ["faible", "modere", "eleve", "critique"]
SEUILS_SCORE = [25, 45, 65]       # score de risque sur 100
COULEURS_NIVEAU = {"faible": "#22C55E", "modere": "#F59E0B", "eleve": "#EF4444", "critique": "#C026D3"}

# Ratios financiers fournis par la source (montants en euros, ratios en % ou en jours)
RATIOS = [
    "chiffre_d_affaires", "marge_brute", "ebe", "ebit", "resultat_net", "taux_d_endettement",
    "ratio_de_liquidite", "ratio_de_vetuste", "autonomie_financiere", "poids_bfr_exploitation_sur_ca",
    "couverture_des_interets", "caf_sur_ca", "capacite_de_remboursement", "marge_ebe",
    "resultat_courant_avant_impots_sur_ca", "poids_bfr_exploitation_sur_ca_jours",
    "rotation_des_stocks_jours", "credit_clients_jours", "credit_fournisseurs_jours",
]
MONTANTS = ["chiffre_d_affaires", "marge_brute", "ebe", "ebit", "resultat_net"]

# ---------------------------------------------------------------------------
# Référentiels
# ---------------------------------------------------------------------------
REGIONS_DEPARTEMENTS = {
    "Auvergne-Rhône-Alpes": ["01", "03", "07", "15", "26", "38", "42", "43", "63", "69", "73", "74"],
    "Bourgogne-Franche-Comté": ["21", "25", "39", "58", "70", "71", "89", "90"],
    "Bretagne": ["22", "29", "35", "56"],
    "Centre-Val de Loire": ["18", "28", "36", "37", "41", "45"],
    "Corse": ["2A", "2B"],
    "Grand Est": ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"],
    "Hauts-de-France": ["02", "59", "60", "62", "80"],
    "Île-de-France": ["75", "77", "78", "91", "92", "93", "94", "95"],
    "Normandie": ["14", "27", "50", "61", "76"],
    "Nouvelle-Aquitaine": ["16", "17", "19", "23", "24", "33", "40", "47", "64", "79", "86", "87"],
    "Occitanie": ["09", "11", "12", "30", "31", "32", "34", "46", "48", "65", "66", "81", "82"],
    "Pays de la Loire": ["44", "49", "53", "72", "85"],
    "Provence-Alpes-Côte d'Azur": ["04", "05", "06", "13", "83", "84"],
    "Outre-mer": ["971", "972", "973", "974", "976"],
}
DEPARTEMENT_VERS_REGION = {d: r for r, deps in REGIONS_DEPARTEMENTS.items() for d in deps}

# Sections de la nomenclature NAF rév. 2 : divisions (2 premiers chiffres) → section
SECTIONS_NAF = {
    "A": range(1, 4), "B": range(5, 10), "C": range(10, 34), "D": range(35, 36), "E": range(36, 40),
    "F": range(41, 44), "G": range(45, 48), "H": range(49, 54), "I": range(55, 57), "J": range(58, 64),
    "K": range(64, 67), "L": range(68, 69), "M": range(69, 76), "N": range(77, 83), "O": range(84, 85),
    "P": range(85, 86), "Q": range(86, 89), "R": range(90, 94), "S": range(94, 97), "T": range(97, 99),
    "U": range(99, 100),
}
DIVISION_VERS_SECTION = {f"{d:02d}": s for s, plage in SECTIONS_NAF.items() for d in plage}

# Tranches d'effectif salarié Sirene regroupées
TRANCHES_EFFECTIF = {
    "NN": "0", "00": "0", "01": "1-9", "02": "1-9", "03": "1-9", "11": "10-49", "12": "10-49",
    "21": "50-249", "22": "50-249", "31": "250+", "32": "250+", "41": "250+", "42": "250+",
    "51": "250+", "52": "250+", "53": "250+",
}
CLASSES_EFFECTIF = ["0", "1-9", "10-49", "50-249", "250+"]
