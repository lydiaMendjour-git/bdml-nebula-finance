"""Préparation des données et entraînement du modèle de risque.

Produit dans ``data/processed/`` :

* ``comptes.parquet`` : une ligne par entreprise et par exercice (ratios
  nettoyés, variables dérivées, cible, probabilité et score de risque) ;
* ``entreprises.parquet`` : une ligne par entreprise (Sirene + dernier score) ;
* ``qualite.json`` : journal des contrôles de qualité ;

et dans ``models/`` le paquet ``modele_risque.joblib`` (modèles, métriques,
courbes ROC, matrices de confusion, importances, valeurs SHAP).

Utilisation ::

    python scripts/preparer_donnees.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src import config  # noqa: E402
from src.modele import ModeleRisque, construire_matrice  # noqa: E402
from src.nettoyage import PreparateurDonnees  # noqa: E402


def main() -> None:
    debut = time.time()
    config.DOSSIER_TRAITE.mkdir(parents=True, exist_ok=True)

    print("Nettoyage et jointures…")
    preparateur = PreparateurDonnees()
    comptes, entreprises = preparateur.construire()

    print("Entraînement des modèles…")
    matrice = construire_matrice(comptes, entreprises)
    modele = ModeleRisque()
    paquet = modele.entrainer(matrice)
    for nom, m in paquet["metriques"].items():
        print(f"  {nom:24s} AUC={m['AUC-ROC']:.3f}  AUC-PR={m['AUC-PR']:.3f}  "
              f"précision={m['Précision']:.2f}  rappel={m['Rappel']:.2f}")
    print("  modèle retenu :", paquet["meilleur"])
    modele.sauvegarder()

    # Score de chaque exercice avec le modèle retenu
    scores = modele.scorer(matrice)
    comptes[["proba", "score", "niveau"]] = scores.values
    comptes["proba"] = comptes["proba"].astype("float32")
    comptes["score"] = comptes["score"].astype("float32")
    dernier = comptes.sort_values("annee").drop_duplicates("siren", keep="last")
    entreprises = entreprises.merge(dernier[["siren", "proba", "score", "niveau"]], on="siren", how="left")
    preparateur.qualite.controle("modele", meilleur=paquet["meilleur"], taux_cessation=paquet["taux_moyen"])

    comptes.to_parquet(config.FICHIER_COMPTES, index=False)
    entreprises.to_parquet(config.FICHIER_ENTREPRISES, index=False)
    preparateur.qualite.sauvegarder(config.FICHIER_QUALITE)
    print(f"  comptes : {len(comptes):,} lignes · entreprises : {len(entreprises):,}")
    print(f"Terminé en {time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
