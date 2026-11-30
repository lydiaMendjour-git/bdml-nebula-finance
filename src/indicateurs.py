"""Indicateurs (mesures calculées), agrégations, classements et détection d'anomalies."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src import config

SEUIL_SAUT_SCORE = 15      # hausse du score d'une année sur l'autre qui déclenche une alerte
SEUIL_Z = 2.0              # écart (en écarts-types) au-delà duquel un territoire est atypique
EFFECTIF_MIN = 30          # effectif minimal pour comparer un groupe


def _med(s: pd.Series) -> float:
    s = s.dropna()
    return float(s.median()) if len(s) else np.nan


class CalculateurKPI:
    """Formules communes à toutes les pages (voir page Méthodologie)."""

    @staticmethod
    def mesures(comptes: pd.DataFrame) -> dict:
        """Indicateurs d'un ensemble d'exercices (en général une seule année)."""
        n = len(comptes)
        if n == 0:
            return {k: np.nan for k in ["entreprises", "ca_total", "ca_median", "marge_ebe", "part_perte",
                                        "part_fp_negatifs", "endettement", "liquidite", "delai_clients",
                                        "score", "part_risque", "cessation"]} | {"entreprises": 0}
        observable = comptes[comptes["annee"] <= config.ANNEE_MAX - 2]
        return {
            "entreprises": comptes["siren"].nunique(),
            "ca_total": float(comptes["chiffre_d_affaires"].sum()),
            "ca_median": _med(comptes["chiffre_d_affaires"]),
            "marge_ebe": _med(comptes["marge_ebe"]),
            "part_perte": float(comptes["perte"].mean()),
            "part_fp_negatifs": float(comptes["fonds_propres_negatifs"].mean()),
            "endettement": _med(comptes["taux_d_endettement"]),
            "liquidite": _med(comptes["ratio_de_liquidite"]),
            "delai_clients": _med(comptes["credit_clients_jours"]),
            "score": float(comptes["score"].mean()),
            "part_risque": float(comptes["niveau"].isin(["eleve", "critique"]).mean()),
            "cessation": float(observable["cessation_24m"].mean()) if len(observable) else np.nan,
        }

    @classmethod
    def par_annee(cls, comptes: pd.DataFrame) -> pd.DataFrame:
        lignes = [{"annee": int(a), **cls.mesures(g)} for a, g in comptes.groupby("annee")]
        return pd.DataFrame(lignes).set_index("annee") if lignes else pd.DataFrame()

    @staticmethod
    def dernier_exercice(comptes: pd.DataFrame) -> pd.DataFrame:
        """Dernier exercice disponible de chaque entreprise dans la période."""
        return comptes.sort_values("annee").drop_duplicates("siren", keep="last")

    @staticmethod
    def par_groupe(comptes: pd.DataFrame, entreprises: pd.DataFrame, colonne: str,
                   effectif_min: int = EFFECTIF_MIN) -> pd.DataFrame:
        """Indicateurs par secteur, région ou département (dernier exercice de chaque entreprise)."""
        d = comptes.merge(entreprises[["siren", colonne]], on="siren")
        if colonne == "dep":  # hors des 101 départements (collectivités d'outre-mer, sièges non localisés)
            d = d[d["dep"].astype(str).isin(config.DEPARTEMENT_VERS_REGION)]
        g = d.groupby(colonne, observed=True)
        res = pd.DataFrame({
            "entreprises": g["siren"].nunique(),
            "score": g["score"].mean(),
            "part_risque": g["niveau"].apply(lambda s: s.isin(["eleve", "critique"]).mean()),
            "marge_ebe": g["marge_ebe"].median(),
            "part_perte": g["perte"].mean(),
            "part_fp_negatifs": g["fonds_propres_negatifs"].mean(),
            "endettement": g["taux_d_endettement"].median(),
            "delai_clients": g["credit_clients_jours"].median(),
            "ca_median": g["chiffre_d_affaires"].median(),
        })
        res = res[res["entreprises"] >= effectif_min]
        res["rang_score"] = res["score"].rank(ascending=False, method="min")
        return res.reset_index()

    @staticmethod
    def croisement(comptes: pd.DataFrame, entreprises: pd.DataFrame, lignes: str, colonnes: str,
                   valeur: str = "score", effectif_min: int = EFFECTIF_MIN) -> pd.DataFrame:
        d = comptes.merge(entreprises[["siren", lignes, colonnes]], on="siren")
        g = d.groupby([lignes, colonnes], observed=True)
        table = g[valeur].mean().where(g.size() >= effectif_min)
        return table.unstack(colonnes)

    # ------------------------------------------------------------------ anomalies et alertes
    @staticmethod
    def alertes_entreprises(comptes: pd.DataFrame) -> pd.DataFrame:
        """Entreprises dont la situation se dégrade nettement d'un exercice au suivant."""
        d = comptes.sort_values(["siren", "annee"])
        annee = d["annee"].astype(float)
        prec = d.groupby("siren")[["score", "fonds_propres_negatifs"]].shift(1)
        annee_prec = annee.groupby(d["siren"]).shift(1)
        consecutif = (annee_prec == annee - 1).to_numpy()
        variation = (d["score"].astype(float) - prec["score"].astype(float))
        d = d.assign(score_prec=prec["score"], variation=variation)
        fp = d["fonds_propres_negatifs"].fillna(False).astype(bool).to_numpy()
        fp_prec = prec["fonds_propres_negatifs"].astype(float).to_numpy() == 0
        motifs = pd.DataFrame({
            "saut_score": consecutif & (variation.to_numpy() >= SEUIL_SAUT_SCORE),
            "fonds_propres_negatifs": consecutif & fp & fp_prec,
            "chute_ca": consecutif & (d["evolution_ca"].astype(float).to_numpy() <= -0.3),
        }, index=d.index)
        d["nb_motifs"] = motifs.sum(axis=1)
        d["motifs"] = motifs.apply(lambda r: [m for m, v in r.items() if v], axis=1)
        return d[d["nb_motifs"] > 0].sort_values(["nb_motifs", "variation"], ascending=False)

    @staticmethod
    def territoires_atypiques(groupe: pd.DataFrame, valeur: str = "score") -> pd.DataFrame:
        """Groupes dont l'indicateur s'écarte de plus de 2 écarts-types de la moyenne des groupes."""
        if len(groupe) < 5:
            return groupe.iloc[0:0]
        z = (groupe[valeur] - groupe[valeur].mean()) / groupe[valeur].std(ddof=0)
        return groupe.assign(z=z)[z.abs() > SEUIL_Z].sort_values("z", ascending=False)
