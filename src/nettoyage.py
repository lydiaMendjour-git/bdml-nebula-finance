"""Nettoyage, validation et jointure des données financières et Sirene.

* :class:`QualiteDonnees` : journal des contrôles (étapes, lignes avant/après,
  valeurs manquantes, doublons, valeurs aberrantes, confidentialité), sauvegardé
  dans ``data/processed/qualite.json`` et affiché dans l'application.
* :class:`PreparateurDonnees` : construit deux tables analytiques compactes,
  ``comptes`` (une ligne par entreprise et par exercice) et ``entreprises``
  (une ligne par entreprise, avec secteur, taille, localisation et statut).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from src import config

# Ratios exprimés en % ou en jours : winsorisation aux 1er et 99e centiles
RATIOS_A_BORNER = [r for r in config.RATIOS if r not in config.MONTANTS]
PRIORITE_BILAN = {"C": 0, "S": 1, "K": 2}  # complet > simplifié > consolidé


@dataclass
class QualiteDonnees:
    """Journal des contrôles de qualité."""

    etapes: list[dict] = field(default_factory=list)
    manquants: dict[str, float] = field(default_factory=dict)
    controles: dict[str, dict] = field(default_factory=dict)
    hypotheses: list[str] = field(default_factory=list)

    def etape(self, table: str, nom: str, avant: int, apres: int, detail: str = "") -> None:
        self.etapes.append({"table": table, "etape": nom, "lignes_avant": int(avant),
                            "lignes_apres": int(apres), "ecart": int(apres - avant), "detail": detail})

    def controle(self, nom: str, **valeurs) -> None:
        propre = {}
        for cle, v in valeurs.items():
            if isinstance(v, (np.integer, np.floating)):
                v = v.item()
            propre[cle] = v
        self.controles.setdefault(nom, {}).update(propre)

    def sauvegarder(self, chemin: Path) -> None:
        chemin.write_text(json.dumps(self.__dict__, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


class PreparateurDonnees:
    """Chaîne complète : lecture → contrôles → dédoublonnage → échantillon → jointures."""

    def __init__(self) -> None:
        self.qualite = QualiteDonnees()

    # ------------------------------------------------------------------ ratios
    def lire_ratios(self) -> pd.DataFrame:
        df = pd.read_parquet(config.BRUT_RATIOS)
        self.qualite.etape("ratios", "lecture (exercices 2020-2024)", 0, len(df), config.BRUT_RATIOS.name)
        df["siren"] = df["siren"].astype(str).str.strip().str.zfill(9)
        df["date_cloture"] = pd.to_datetime(df["date_cloture_exercice"], errors="coerce")
        df["annee"] = df["date_cloture"].dt.year.astype("Int16")

        avant = len(df)
        valides = df["siren"].str.fullmatch(r"\d{9}") & df["annee"].between(config.ANNEE_MIN, config.ANNEE_MAX)
        self.qualite.controle("validite", siren_ou_date_invalides=int((~valides).sum()))
        df = df[valides]
        self.qualite.etape("ratios", "SIREN et date de clôture valides", avant, len(df))

        avant = len(df)
        df = df.drop_duplicates(subset=["siren", "date_cloture", "type_bilan"] + config.RATIOS)
        self.qualite.etape("ratios", "suppression des doublons exacts", avant, len(df))
        self.qualite.controle("doublons", lignes_identiques=avant - len(df))

        # Plusieurs bilans pour une même entreprise et une même année (type C/S/K,
        # exercice décalé) : on garde un seul bilan, le plus complet et le plus récent.
        avant = len(df)
        df = df.assign(_prio=df["type_bilan"].map(PRIORITE_BILAN).fillna(3))
        df = df.sort_values(["siren", "annee", "_prio", "date_cloture"], ascending=[True, True, True, False])
        df = df.drop_duplicates(subset=["siren", "annee"]).drop(columns="_prio")
        self.qualite.etape("ratios", "un bilan par entreprise et par année", avant, len(df),
                           "priorité : complet (C) > simplifié (S) > consolidé (K)")
        self.qualite.controle("doublons", bilans_multiples_ecartes=avant - len(df))
        self.qualite.controle("confidentialite", **df["confidentiality"].fillna("Non renseigné")
                              .value_counts().to_dict())
        self.qualite.controle("types_bilan", **df["type_bilan"].fillna("?").value_counts().to_dict())
        return df

    def echantillonner(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tirage aléatoire simple d'entreprises (graine fixe) pour garder l'application rapide."""
        sirens = df["siren"].unique()
        rng = np.random.default_rng(config.GRAINE)
        tirage = rng.choice(sirens, size=min(config.TAILLE_ECHANTILLON, len(sirens)), replace=False)
        avant = len(df)
        df = df[df["siren"].isin(set(tirage))].copy()
        self.qualite.etape("ratios", f"échantillon aléatoire de {len(tirage):,} entreprises".replace(",", " "),
                           avant, len(df), f"{len(sirens):,} entreprises disponibles".replace(",", " "))
        self.qualite.controle("echantillon", entreprises_disponibles=len(sirens), entreprises_tirees=len(tirage))
        return df

    def nettoyer_valeurs(self, df: pd.DataFrame) -> pd.DataFrame:
        """Valeurs impossibles, comptes vides et valeurs extrêmes."""
        ca_negatif = df["chiffre_d_affaires"] < 0
        df.loc[ca_negatif, "chiffre_d_affaires"] = np.nan
        vide = df[config.RATIOS].isna() | (df[config.RATIOS] == 0)
        df["compte_vide"] = vide.all(axis=1)
        self.qualite.controle("valeurs_impossibles", chiffre_affaires_negatif=int(ca_negatif.sum()),
                              comptes_entierement_vides=int(df["compte_vide"].sum()))
        # Un ratio en % ou en jours n'a pas de sens si le CA est nul : il est mis à vide.
        sans_ca = df["chiffre_d_affaires"].fillna(0) <= 0
        ratios_sur_ca = ["marge_ebe", "caf_sur_ca", "poids_bfr_exploitation_sur_ca",
                         "resultat_courant_avant_impots_sur_ca", "poids_bfr_exploitation_sur_ca_jours",
                         "credit_clients_jours", "rotation_des_stocks_jours"]
        df.loc[sans_ca, ratios_sur_ca] = np.nan
        self.qualite.controle("valeurs_impossibles", ratios_sur_ca_sans_ca=int(sans_ca.sum()))

        bornes = {}
        for col in RATIOS_A_BORNER:
            serie = df[col]
            bas, haut = serie.quantile(0.01), serie.quantile(0.99)
            hors = ((serie < bas) | (serie > haut)).sum()
            df[col] = serie.clip(bas, haut)
            bornes[col] = {"p1": round(float(bas), 3), "p99": round(float(haut), 3), "valeurs_bornees": int(hors)}
        self.qualite.controles["winsorisation"] = bornes
        return df

    def variables_derivees(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.sort_values(["siren", "annee"])
        precedent = df.groupby("siren")["chiffre_d_affaires"].shift(1)
        annee_prec = df.groupby("siren")["annee"].shift(1)
        evol = (df["chiffre_d_affaires"] - precedent) / precedent.where(precedent > 0)
        df["evolution_ca"] = evol.where(annee_prec == df["annee"] - 1).clip(-1, 3)
        df["marge_nette"] = (df["resultat_net"] / df["chiffre_d_affaires"].where(df["chiffre_d_affaires"] > 0)
                             * 100).clip(-200, 100)
        df["fonds_propres_negatifs"] = df["autonomie_financiere"] < 0
        df["perte"] = df["resultat_net"] < 0
        return df

    # ------------------------------------------------------------------ Sirene
    def lire_sirene(self, sirens: set[str]) -> pd.DataFrame:
        ul = pd.read_parquet(config.BRUT_UNITES)
        ul = ul[ul["siren"].isin(sirens)].drop_duplicates("siren")
        sieges = pd.read_parquet(config.BRUT_SIEGES).drop_duplicates("siren")
        ent = ul.merge(sieges, on="siren", how="left")

        naf = ent["activitePrincipaleUniteLegale"].fillna("")
        ent["naf"] = naf
        ent["division"] = naf.str[:2]
        ent["section"] = ent["division"].map(config.DIVISION_VERS_SECTION)
        ent["taille"] = ent["trancheEffectifsUniteLegale"].map(config.TRANCHES_EFFECTIF).fillna("0")
        ent["categorie"] = ent["categorieEntreprise"].fillna("ND")
        ent["date_creation"] = pd.to_datetime(ent["dateCreationUniteLegale"], errors="coerce")
        ent["cessee"] = ent["etatAdministratifUniteLegale"] == "C"
        ent["date_cessation"] = pd.to_datetime(ent["dateDebut"], errors="coerce").where(ent["cessee"])
        commune = ent["codeCommuneEtablissement"].fillna("")
        ent["dep"] = np.where(commune.str.startswith("97"), commune.str[:3], commune.str[:2])
        ent["region"] = ent["dep"].map(config.DEPARTEMENT_VERS_REGION)
        # Le nom n'est affiché que pour les personnes morales en diffusion publique :
        # les entrepreneurs individuels et les unités en diffusion partielle restent anonymes.
        publiable = (ent["statutDiffusionUniteLegale"] == "O") & (ent["categorieJuridiqueUniteLegale"] != 1000)
        ent["nom"] = ent["denominationUniteLegale"].where(publiable)
        self.qualite.controle(
            "jointure_sirene", entreprises_echantillon=len(sirens), trouvees_dans_sirene=len(ent),
            sans_siege_localise=int((ent["region"].isna()).sum()), sans_secteur=int(ent["section"].isna().sum()),
            noms_masques=int((~publiable).sum()), cessees=int(ent["cessee"].sum()))
        return ent[["siren", "nom", "naf", "division", "section", "taille", "categorie", "date_creation",
                    "cessee", "date_cessation", "dep", "region"]]

    # ------------------------------------------------------------------ assemblage
    def construire(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        comptes = self.lire_ratios()
        comptes = self.echantillonner(comptes)
        comptes = self.nettoyer_valeurs(comptes)
        comptes = self.variables_derivees(comptes)
        entreprises = self.lire_sirene(set(comptes["siren"]))

        avant = len(comptes)
        comptes = comptes[comptes["siren"].isin(entreprises["siren"])]
        self.qualite.etape("comptes", "jointure avec Sirene", avant, len(comptes), "clé SIREN")
        avant = len(comptes)
        comptes = comptes[~comptes["compte_vide"]]
        self.qualite.etape("comptes", "suppression des comptes vides", avant, len(comptes))

        # Cible : cessation de l'entreprise dans les 24 mois suivant la clôture
        dates = comptes[["siren", "date_cloture"]].merge(entreprises[["siren", "date_cessation"]], on="siren")
        delai = (dates["date_cessation"] - dates["date_cloture"]).dt.days
        comptes["cessation_24m"] = ((delai > 0) & (delai <= config.HORIZON_CESSATION_MOIS * 30.5)).values

        entreprises["age"] = ((pd.Timestamp(f"{config.ANNEE_MAX}-12-31") - entreprises["date_creation"]).dt.days
                              / 365.25).round(1)
        derniere = comptes.groupby("siren")["annee"].max().rename("derniere_annee")
        nb = comptes.groupby("siren").size().rename("nb_exercices")
        entreprises = entreprises.join(derniere, on="siren").join(nb, on="siren")
        entreprises = entreprises[entreprises["nb_exercices"].notna()]

        colonnes = ["siren", "annee", "date_cloture", "type_bilan", "confidentiality"] + config.RATIOS + [
            "evolution_ca", "marge_nette", "fonds_propres_negatifs", "perte", "cessation_24m"]
        comptes = comptes[colonnes].rename(columns={"confidentiality": "confidentialite"})
        self.qualite.manquants = {c: round(float(comptes[c].isna().mean() * 100), 2)
                                  for c in config.RATIOS + ["evolution_ca"]}
        self.qualite.controle("volumes_finaux", comptes=len(comptes), entreprises=len(entreprises))
        self.qualite.hypotheses = ["echantillon", "bilans", "winsorisation", "confidentialite", "cible",
                                   "sirene_actuel", "noms", "sans_defaillance"]
        for c in ["section", "taille", "categorie", "dep", "region"]:
            entreprises[c] = entreprises[c].astype("category")
        return comptes.reset_index(drop=True), entreprises.reset_index(drop=True)
