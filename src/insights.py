"""Génération des constats chiffrés et des recommandations à partir des données filtrées."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import config
from src.i18n import Traducteur
from src.indicateurs import CalculateurKPI

ORDRE = {"haute": 0, "moyenne": 1, "normale": 2}


@dataclass
class Constat:
    titre: str
    preuve: str
    priorite: str = "normale"


@dataclass
class Recommandation:
    titre: str
    levier: str
    indicateur: str
    priorite: str


class GenerateurInsights:
    def __init__(self, t: Traducteur) -> None:
        self.t = t
        self.calc = CalculateurKPI()
        self.mesures: dict[str, float] = {}

    def constats(self, ent: pd.DataFrame, comptes: pd.DataFrame, toutes: pd.DataFrame, paquet: dict,
                 noms_deps: dict, annee: int, dep_filtre: bool) -> list[Constat]:
        t, calc, res = self.t, self.calc, []
        local = toutes[toutes["siren"].isin(ent["siren"])]
        m, m_prec = calc.mesures(local[local["annee"] == annee]), calc.mesures(local[local["annee"] == annee - 1])
        if m["entreprises"]:
            d = (m["part_risque"] - m_prec["part_risque"]) * 100 if m_prec["entreprises"] else 0.0
            res.append(Constat(
                t("ins.risque_t", pct=t.pct(m["part_risque"], 0), sens=t("ins.hausse") if d > 0 else t("ins.baisse"),
                  d=t.nombre(abs(d), 1)),
                t("ins.risque_p", score=t.nombre(m["score"], 1), annee=annee, cess=t.pct(calc.mesures(comptes)["cessation"], 1)),
                "haute" if d > 0 else "moyenne"))
            self.mesures["part_risque"] = m["part_risque"]

        dernier = calc.dernier_exercice(comptes)
        secteurs = calc.par_groupe(dernier, ent, "section").sort_values("score", ascending=False)
        if len(secteurs) >= 2:
            tete = secteurs.iloc[0]
            suivants = ", ".join(f"{t.libelle('section', r.section)} ({t.nombre(r.score, 1)})"
                                 for r in secteurs.iloc[1:3].itertuples())
            res.append(Constat(t("ins.secteur_t", secteur=t.libelle("section", tete["section"]), v=t.nombre(tete["score"], 1)),
                               t("ins.secteur_p", moy=t.nombre(dernier["score"].mean(), 1), suivants=suivants), "haute"))

        if not dep_filtre:
            deps = calc.par_groupe(dernier, ent, "dep").sort_values("part_risque", ascending=False)
            if len(deps) >= 5:
                tete = deps.iloc[0]
                res.append(Constat(t("ins.territoire_t", dep=f"{noms_deps.get(str(tete['dep']), tete['dep'])} ({tete['dep']})",
                                     pct=t.pct(tete["part_risque"], 0)),
                                   t("ins.territoire_p", nat=t.pct(deps["part_risque"].mean(), 0)), "moyenne"))

        observable = comptes[comptes["annee"] <= config.ANNEE_MAX - 2]
        fp = observable[observable["fonds_propres_negatifs"]]["cessation_24m"].mean()
        autres = observable[~observable["fonds_propres_negatifs"]]["cessation_24m"].mean()
        if len(observable) > 100 and autres and not np.isnan(fp):
            res.append(Constat(t("ins.fp_t", pct=t.pct(dernier["fonds_propres_negatifs"].mean(), 0)),
                               t("ins.fp_p", ratio=t.nombre(fp / autres, 1), a=t.pct(fp, 1), b=t.pct(autres, 1)), "haute"))
            self.mesures["ratio_fp"] = fp / autres

        tailles = calc.par_groupe(dernier, ent, "taille", effectif_min=20).set_index("taille")
        if "0" in tailles.index and {"50-249", "250+"} & set(tailles.index):
            grandes = tailles.loc[[x for x in ("50-249", "250+") if x in tailles.index], "score"].mean()
            res.append(Constat(t("ins.taille_t", v=t.nombre(tailles.loc["0", "score"], 1)),
                               t("ins.taille_p", v=t.nombre(grandes, 1)), "moyenne"))

        meilleur = paquet["meilleur"]
        mm = paquet["metriques"][meilleur]
        cm = np.asarray(paquet["confusion"][meilleur])
        res.append(Constat(t("ins.modele_t", rappel=t.pct(mm["Rappel"], 0), part=t.pct(cm[:, 1].sum() / cm.sum(), 0)),
                           t("ins.modele_p", modele=meilleur, auc=t.nombre(mm["AUC-ROC"], 3)), "normale"))

        alertes = calc.alertes_entreprises(local[local["annee"].between(annee - 1, annee)])
        alertes = alertes[alertes["annee"] == annee]
        if len(alertes):
            motifs = pd.Series([x for ms in alertes["motifs"] for x in ms]).value_counts()
            res.append(Constat(t("ins.alertes_t", n=t.nombre(len(alertes))),
                               t("ins.alertes_p", fp=t.nombre(motifs.get("fonds_propres_negatifs", 0)),
                                 saut=t.nombre(motifs.get("saut_score", 0))), "moyenne"))
        return sorted(res, key=lambda c: ORDRE[c.priorite])

    def implications(self) -> list[str]:
        return [self.t(f"imp.{i}") for i in range(1, 4)]

    def recommandations(self) -> list[Recommandation]:
        t, m = self.t, self.mesures
        priorites = {1: "haute" if m.get("part_risque", 0) >= 0.15 else "moyenne",
                     2: "haute" if m.get("ratio_fp", 0) >= 2 else "moyenne",
                     3: "moyenne", 4: "moyenne", 5: "moyenne", 6: "normale"}
        recos = [Recommandation(t(f"rec.{i}_t"), t(f"rec.{i}_l"), t(f"rec.{i}_k"), p) for i, p in priorites.items()]
        return sorted(recos, key=lambda r: ORDRE[r.priorite])
