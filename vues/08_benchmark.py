"""Page 8 — Benchmark : comparer jusqu'à quatre secteurs, régions ou tailles (France = 100)."""

import pandas as pd
import streamlit as st

from src import config
from src.composants import aide, aucune_donnee, entete, panneau, voir_donnees
from src.contexte import contexte

ctx = contexte()
t, calc, graph = ctx.t, ctx.calc, ctx.graph
entete(t("p.benchmark.surtitre"), t("p.benchmark.titre"), t("p.benchmark.intro"))
ctx.filtres.barre_page("benchmark")

ent, comptes = ctx.filtres.donnees(avec_territoire=False)
if comptes.empty:
    aucune_donnee(t)
dernier = calc.dernier_exercice(comptes)

DIMENSIONS = {
    "section": (t("p.benchmark.dim_section"), list(config.SECTIONS_NAF), lambda v: t.libelle("section", v), ["C", "F", "G", "I"]),
    "region": (t("p.benchmark.dim_region"), sorted(config.REGIONS_DEPARTEMENTS), str,
               ["Île-de-France", "Hauts-de-France", "Occitanie", "Bretagne"]),
    "taille": (t("p.benchmark.dim_taille"), config.CLASSES_EFFECTIF, lambda v: t.libelle("taille", v), ["0", "1-9", "10-49", "50-249"]),
}
c1, c2 = st.columns([1, 3])
with c1:
    dim = st.radio(t("p.benchmark.dimension"), list(DIMENSIONS), format_func=lambda d: DIMENSIONS[d][0], key="bench_dim")
nom_dim, options, fmt, defaut = DIMENSIONS[dim]
with c2:
    groupes = st.multiselect(t("p.benchmark.groupes"), options, default=defaut, max_selections=4, format_func=fmt,
                             key=f"bench_groupes_{dim}")
if not groupes:
    aucune_donnee(t)

INDICATEURS = ["score", "part_risque", "part_fp_negatifs", "part_perte", "endettement", "delai_clients", "marge_ebe"]
libelles = {"score": t("kpi.score"), "part_risque": t("kpi.part_risque"), "part_fp_negatifs": t("kpi.part_fp_negatifs"),
            "part_perte": t("kpi.part_perte"), "endettement": t("kpi.endettement"),
            "delai_clients": t("kpi.delai_clients"), "marge_ebe": t("kpi.marge_ebe")}
france = calc.mesures(dernier)
par_groupe = calc.par_groupe(dernier, ent, dim, effectif_min=1).set_index(dim)
indices = pd.DataFrame({fmt(g): [par_groupe.loc[g, k] / france[k] * 100 if g in par_groupe.index and france[k] else None
                                 for k in INDICATEURS] for g in groupes},
                       index=[libelles[k] for k in INDICATEURS])

with panneau("indices"):
    graph.afficher(graph.barres_groupees(indices, t("g.indice"), reference=100), t("p.benchmark.indices_t"))
    aide(t("p.benchmark.indices_aide"))

with panneau("evolution"):
    d = comptes.merge(ent[["siren", dim]], on="siren")
    d = d[d[dim].isin(groupes)]
    evolution = d.groupby(["annee", dim], observed=True)["score"].mean().unstack(dim)
    evolution.columns = [fmt(c) for c in evolution.columns]
    evolution[t("commun.france")] = comptes.groupby("annee")["score"].mean()
    graph.afficher(graph.lignes(evolution, ".1f", t("g.score")), t("p.benchmark.evolution_t"))

valeurs = par_groupe.loc[[g for g in groupes if g in par_groupe.index], ["entreprises"] + INDICATEURS].copy()
valeurs.loc[t("commun.france")] = [len(dernier)] + [france[k] for k in INDICATEURS]
valeurs.index = [fmt(i) if i != t("commun.france") else i for i in valeurs.index]
voir_donnees(t, valeurs.rename(columns=libelles).round(3).reset_index(names=nom_dim), "benchmark")
