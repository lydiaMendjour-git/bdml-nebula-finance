"""Téléchargement des données brutes via l'API data.gouv.fr.

Les adresses des fichiers sont lues dans les métadonnées des jeux de données
(API data.gouv.fr), jamais écrites en dur. Les fichiers sont mis en cache dans
``data/raw/`` et décrits dans ``data/raw/manifeste.json``.

* Ratios financiers (BCE / INPI) : la ressource pointe vers le portail
  data.economie.gouv.fr ; on demande l'export Parquet limité aux exercices
  clos de 2020 à 2024 (environ 3,4 millions de lignes).
* Base Sirene (Insee) : les fichiers Parquet complets pèsent près de 3 Go.
  DuckDB les lit à distance en ne transférant que les colonnes utiles et ne
  garde que les entreprises présentes dans les ratios.

Utilisation ::

    python scripts/telecharger_donnees.py              # cache local
    python scripts/telecharger_donnees.py --rafraichir # force la mise à jour
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from src import config  # noqa: E402

DELAI = 3600


class TelechargeurDonnees:
    """Récupère les sources et tient le manifeste à jour."""

    def __init__(self, rafraichir: bool = False) -> None:
        self.rafraichir = rafraichir
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "projet-etudiant-bdml/1.0"
        config.DOSSIER_BRUT.mkdir(parents=True, exist_ok=True)
        config.DOSSIER_GEO.mkdir(parents=True, exist_ok=True)
        self.manifeste = (json.loads(config.FICHIER_MANIFESTE.read_text(encoding="utf-8"))
                          if config.FICHIER_MANIFESTE.exists() else {"fichiers": {}})

    def _a_faire(self, chemin: Path) -> bool:
        if chemin.exists() and not self.rafraichir:
            print(f"  [cache] {chemin.name}")
            return False
        print(f"  [téléchargement] {chemin.name}")
        return True

    def _noter(self, chemin: Path, source: str, url: str) -> None:
        self.manifeste["fichiers"][chemin.name] = {
            "source": source, "url": url, "octets": chemin.stat().st_size,
            "telecharge_le": datetime.now().isoformat(timespec="seconds"),
        }

    def metadonnees(self, id_jeu: str) -> dict:
        reponse = self.session.get(config.API_DATAGOUV.format(id=id_jeu), timeout=120)
        reponse.raise_for_status()
        return reponse.json()

    def _flux(self, url: str, destination: Path, params: dict | None = None) -> None:
        temporaire = destination.with_suffix(".part")
        with self.session.get(url, params=params, stream=True, timeout=DELAI) as reponse:
            reponse.raise_for_status()
            with open(temporaire, "wb") as f:
                for bloc in reponse.iter_content(chunk_size=1 << 20):
                    f.write(bloc)
        temporaire.replace(destination)

    # ------------------------------------------------------------------ ratios
    def ratios(self) -> None:
        print("Ratios financiers (BCE / INPI) :")
        meta = self.metadonnees(config.ID_JEU_RATIOS)
        ressource = next(r for r in meta["resources"] if r["url"].lower().split("?")[0].endswith("/csv"))
        # L'export CSV référencé sur data.gouv.fr est remplacé par l'export Parquet du même portail.
        url = ressource["url"].split("?")[0].rsplit("/", 1)[0] + "/parquet"
        filtre = (f"date_cloture_exercice >= date'{config.ANNEE_MIN}-01-01' and "
                  f"date_cloture_exercice < date'{config.ANNEE_MAX + 1}-01-01'")
        if self._a_faire(config.BRUT_RATIOS):
            self._flux(url, config.BRUT_RATIOS, params={"where": filtre})
        self._noter(config.BRUT_RATIOS, f"data.gouv.fr/{config.ID_JEU_RATIOS}", f"{url}?where={filtre}")

    # ------------------------------------------------------------------ Sirene
    def sirene(self) -> None:
        print("Base Sirene (Insee) :")
        if not (self._a_faire(config.BRUT_UNITES) | self._a_faire(config.BRUT_SIEGES)):
            return
        import duckdb

        meta = self.metadonnees(config.ID_JEU_SIRENE)

        def url_parquet(motif: str) -> str:
            candidats = [r for r in meta["resources"] if r["url"].endswith(".parquet") and motif in r["url"]]
            return max(candidats, key=lambda r: r.get("last_modified") or "")["url"]

        url_ul = url_parquet("stockunitelegale-parquet")
        url_et = url_parquet("stocketablissement-parquet")
        con = duckdb.connect()
        con.sql("INSTALL httpfs; LOAD httpfs;")
        con.sql(f"CREATE TABLE sirens AS SELECT DISTINCT CAST(siren AS VARCHAR) AS siren "
                f"FROM read_parquet('{config.BRUT_RATIOS.as_posix()}')")
        print("    unités légales…")
        con.sql(f"""
            COPY (
              SELECT u.siren, u.statutDiffusionUniteLegale, u.dateCreationUniteLegale,
                     u.trancheEffectifsUniteLegale, u.categorieEntreprise, u.etatAdministratifUniteLegale,
                     u.dateDebut, u.denominationUniteLegale, u.categorieJuridiqueUniteLegale,
                     u.activitePrincipaleUniteLegale, u.nomenclatureActivitePrincipaleUniteLegale
              FROM read_parquet('{url_ul}') u SEMI JOIN sirens s ON u.siren = s.siren
            ) TO '{config.BRUT_UNITES.as_posix()}' (FORMAT PARQUET)""")
        self._noter(config.BRUT_UNITES, f"data.gouv.fr/{config.ID_JEU_SIRENE}", url_ul)
        print("    établissements sièges…")
        con.sql(f"""
            COPY (
              SELECT e.siren, e.codeCommuneEtablissement, e.codePostalEtablissement
              FROM read_parquet('{url_et}') e SEMI JOIN sirens s ON e.siren = s.siren
              WHERE e.etablissementSiege
            ) TO '{config.BRUT_SIEGES.as_posix()}' (FORMAT PARQUET)""")
        self._noter(config.BRUT_SIEGES, f"data.gouv.fr/{config.ID_JEU_SIRENE}", url_et)

    def fond_de_carte(self) -> None:
        print("Fond de carte :")
        if self._a_faire(config.FICHIER_GEOJSON):
            self._flux(config.URL_GEOJSON, config.FICHIER_GEOJSON)
            self._noter(config.FICHIER_GEOJSON, "github france-geojson", config.URL_GEOJSON)

    def executer(self) -> None:
        self.ratios()
        self.sirene()
        self.fond_de_carte()
        self.manifeste["mis_a_jour"] = datetime.now().isoformat(timespec="seconds")
        config.FICHIER_MANIFESTE.write_text(json.dumps(self.manifeste, indent=2, ensure_ascii=False),
                                            encoding="utf-8")
        print("Terminé.")


def main() -> None:
    parseur = argparse.ArgumentParser(description="Télécharge les données brutes (API data.gouv.fr).")
    parseur.add_argument("--rafraichir", action="store_true", help="retélécharge même si le cache existe")
    TelechargeurDonnees(parseur.parse_args().rafraichir).executer()


if __name__ == "__main__":
    main()
