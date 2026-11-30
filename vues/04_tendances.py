"""Page 4 — Tendances : indicateurs par année, niveaux de risque, migrations, secteurs."""

import streamlit as st

from src import config
from src.composants import aide, aucune_donnee, entete, panneau, voir_donnees
from src.contexte import contexte

ctx = contexte()
t, calc, graph = ctx.t, ctx.calc, ctx.graph
entete(t("p.tendances.surtitre"), t("p.tendances.titre"), t("p.tendances.intro"))
ctx.filtres.barre_page("tendances")

ent, comptes = ctx.filtres.donnees()
if comptes["annee"].nunique() < 2:
    aucune_donnee(t)
par_annee = calc.par_annee(comptes)

with panneau("multiples"):
    indicateurs = {
        "marge_ebe": (t("kpi.marge_ebe") + " (%)", "nombre"),
        "part_perte": (t("kpi.part_perte"), "pct"),
        "part_fp_negatifs": (t("kpi.part_fp_negatifs"), "pct"),
        "endettement": (t("kpi.endettement") + " (%)", "nombre"),
        "delai_clients": (t("kpi.delai_clients") + t("unite.jours"), "nombre"),
        "score": (t("kpi.score"), "nombre"),
    }
    graph.afficher(graph.petits_multiples(par_annee, indicateurs, colonnes_grille=3), t("p.tendances.multiples_t"))
    aide(t("p.tendances.multiples_aide"))

g, d = st.columns([1.2, 1], gap="medium")
with g, panneau("aires"):
    parts = par_annee["part_risque"]
    ecart = (parts.iloc[-1] - parts.iloc[0]) * 100
    phrase = t("p.tendances.scores_hausse" if ecart > 0 else "p.tendances.scores_baisse", d=t.nombre(abs(ecart), 1),
               debut=parts.index[0], fin=parts.index[-1])
    graph.afficher(graph.aire_niveaux(comptes), t("p.tendances.scores_t", phrase=phrase))
    aide(t("p.tendances.scores_aide"))
with d, panneau("migrations"):
    # Migration des niveaux de risque entre les deux dernières années disponibles
    a1, a2 = sorted(comptes["annee"].unique())[-2:]
    paires = comptes[comptes["annee"] == a1][["siren", "niveau"]].merge(
        comptes[comptes["annee"] == a2][["siren", "niveau"]], on="siren", suffixes=("_1", "_2"))
    flux = paires.groupby(["niveau_1", "niveau_2"]).size()
    noms = [f"{t.libelle('niveau', n)} {a1}" for n in config.NIVEAUX] + [f"{t.libelle('niveau', n)} {a2}" for n in config.NIVEAUX]
    couleurs = [config.COULEURS_NIVEAU[n] for n in config.NIVEAUX] * 2
    sources, cibles, valeurs = [], [], []
    for (n1, n2), v in flux.items():
        sources.append(config.NIVEAUX.index(n1))
        cibles.append(4 + config.NIVEAUX.index(n2))
        valeurs.append(int(v))
    degrades = sum(v for (n1, n2), v in flux.items() if config.NIVEAUX.index(n2) > config.NIVEAUX.index(n1))
    graph.afficher(graph.sankey(noms, sources, cibles, valeurs, couleurs, hauteur=360),
                   t("p.tendances.migration_t", pct=t.pct(degrades / max(len(paires), 1), 0), a1=a1, a2=a2))
    aide(t("p.tendances.migration_aide"))

with panneau("secteurs_annees"):
    d = comptes.merge(ent[["siren", "section"]], on="siren")
    principaux = d["section"].value_counts().head(7).index
    table = d[d["section"].isin(principaux)].groupby(["section", "annee"], observed=True)["perte"].mean().unstack() * 100
    table.index = [t.libelle("section", s) for s in table.index]
    graph.afficher(graph.barres_groupees_annees(table, t("kpi.part_perte") + " (%)"), t("p.tendances.secteurs_t"))

tableau = par_annee.reset_index()[["annee", "entreprises", "ca_median", "marge_ebe", "part_perte",
                                   "part_fp_negatifs", "endettement", "liquidite", "delai_clients", "score",
                                   "part_risque", "cessation"]].round(3)
voir_donnees(t, tableau, "synthese_annuelle")


# ------------------------------------------------------------------ visuels complémentaires
v1, v2 = st.columns(2, gap="medium")
with v1, panneau("heatmap_annees"):
    d = comptes.merge(ent[["siren", "section"]], on="siren")
    table = d.groupby(["section", "annee"], observed=True)["niveau"].apply(
        lambda s: s.isin(["eleve", "critique"]).mean() * 100).unstack()
    table = table[d.groupby("section", observed=True).size().reindex(table.index) >= 200]
    graph.afficher(graph.carte_chaleur(table, ".0f", [t.libelle("section", s) for s in table.index]),
                   t("v.heatmap_annees_t"))
with v2, panneau("pentes"):
    d = comptes.merge(ent[["siren", "region"]], on="siren")
    a1, a2 = int(comptes["annee"].min()), int(comptes["annee"].max())
    table = d[d["annee"].isin([a1, a2])].groupby(["region", "annee"], observed=True)["score"].mean().unstack().dropna()
    table = table[table.index != "Outre-mer"]
    graph.afficher(graph.halteres(table, a1, a2, lambda v: t.nombre(v, 1), t("commun.score")), t("v.pentes_t", a1=a1, a2=a2))
