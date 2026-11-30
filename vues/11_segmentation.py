"""Page 11 — Segmentation : profils financiers types (k-means sur ratios standardisés)."""

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from src import config
from src.composants import aide, aucune_donnee, entete, panneau
from src.contexte import contexte

ctx = contexte()
t, calc, graph = ctx.t, ctx.calc, ctx.graph
entete(t("p.segmentation.surtitre"), t("p.segmentation.titre"), t("p.segmentation.intro"))
ctx.filtres.barre_page("segmentation")

ent, comptes = ctx.filtres.donnees()
if comptes.empty:
    aucune_donnee(t)
VARIABLES = ["marge_ebe", "autonomie_financiere", "taux_d_endettement", "ratio_de_liquidite",
             "credit_clients_jours", "evolution_ca"]


@st.cache_data(show_spinner=False, max_entries=16)
def segmenter(donnees: pd.DataFrame, k: int) -> tuple[pd.DataFrame, dict]:
    """K-means sur les ratios standardisés ; renvoie les points (2 axes) et les noms de segments."""
    X = donnees[VARIABLES].copy()
    X["ratio_de_liquidite"] = np.log1p(X["ratio_de_liquidite"].clip(lower=0))
    X["taux_d_endettement"] = np.log1p(X["taux_d_endettement"].clip(lower=0))
    X = X.fillna(X.median())
    Z = StandardScaler().fit_transform(X)
    etiquettes = KMeans(n_clusters=k, n_init=5, random_state=config.GRAINE).fit_predict(Z)
    axes = PCA(n_components=2, random_state=config.GRAINE).fit_transform(Z)
    res = donnees[["siren", "score", "cessation_24m"] + VARIABLES].assign(segment=etiquettes, axe1=axes[:, 0], axe2=axes[:, 1])
    profils = pd.DataFrame(Z, columns=VARIABLES).groupby(etiquettes).median()
    noms, vus = {}, {}
    for seg, p in profils.iterrows():
        if p["autonomie_financiere"] < -0.5:
            cle = "seg.fragile"
        elif p["taux_d_endettement"] > 0.6:
            cle = "seg.endettees"
        elif p["ratio_de_liquidite"] > 0.7:
            cle = "seg.liquides"
        elif p["marge_ebe"] > 0.5:
            cle = "seg.rentables"
        elif p["evolution_ca"] > 0.5:
            cle = "seg.croissance"
        elif p["evolution_ca"] < -0.5:
            cle = "seg.repli"
        elif p["credit_clients_jours"] > 0.5:
            cle = "seg.delais"
        else:
            cle = "seg.standard"
        vus[cle] = vus.get(cle, 0) + 1
        noms[int(seg)] = (cle, vus[cle])
    return res, noms


k = st.slider(t("p.segmentation.k"), 3, 7, 5, key="seg_k")
dernier = calc.dernier_exercice(comptes)
echantillon = dernier.sample(min(len(dernier), 25_000), random_state=config.GRAINE)
points, codes = segmenter(echantillon, k)
noms = {s: t(c) + (f" {n}" if n > 1 else "") for s, (c, n) in codes.items()}

g, d = st.columns([1.3, 1], gap="medium")
with g, panneau("nuage"):
    graph.afficher(graph.nuage_segments(points.sample(min(len(points), 8000), random_state=0), noms),
                   t("p.segmentation.nuage_t"))
    aide(t("p.segmentation.nuage_aide"))
with d, panneau("profils"):
    profils = points.groupby("segment").agg(entreprises=("siren", "size"), score=("score", "mean"),
                                            cessation=("cessation_24m", "mean"), **{v: (v, "median") for v in VARIABLES})
    profils.index = [noms[s] for s in profils.index]
    profils = profils.sort_values("score", ascending=False)
    st.markdown(f'<div class="titre-graphique">{t("p.segmentation.profils_t", nom=profils.index[0], v=t.nombre(profils.iloc[0]["score"], 1))}</div>',
                unsafe_allow_html=True)
    affichage = profils.rename(columns={"entreprises": t("commun.entreprises"), "score": t("commun.score"),
                                        "cessation": t("kpi.cessation"),
                                        **{v: t.libelle("variable", v) for v in VARIABLES}})
    st.dataframe(affichage.style.format("{:.2f}").background_gradient(subset=[t("commun.score")], cmap="Purples"),
                 width="stretch")
    aide(t("p.segmentation.profils_aide"))


# ------------------------------------------------------------------ visuels complémentaires
v1, v2 = st.columns(2, gap="medium")
with v1, panneau("seg_radar"):
    centiles = points[VARIABLES].rank(pct=True) * 100
    radar = centiles.groupby(points["segment"]).median()
    radar.index = [noms[s] for s in radar.index]
    radar.columns = [t.libelle("variable", v) for v in VARIABLES]
    graph.afficher(graph.radar(radar, list(radar.columns)), t("v.seg_radar_t"))
with v2, panneau("seg_cessation"):
    taux = points.groupby("segment")["cessation_24m"].mean() * 100
    taux.index = [noms[s] for s in taux.index]
    taux = taux.sort_values(ascending=False)
    graph.afficher(graph.sucettes(taux.index, taux.values, format_texte=lambda v: f"{t.nombre(v, 1)} %",
                                  couleur="#EF4444"), t("v.seg_cessation_t"))
with panneau("seg_paralleles"):
    echant_p = points.sample(min(len(points), 1500), random_state=4)
    graph.afficher(graph.coordonnees_paralleles(echant_p, VARIABLES + ["score"],
                                                {v: t.libelle("variable", v) for v in VARIABLES} | {"score": t("commun.score")},
                                                "score"), t("v.seg_paralleles_t"))


# ------------------------------------------------------------------ rangée supplémentaire
w1, w2 = st.columns(2, gap="medium")
with w1, panneau("seg_donut"):
    tailles = points["segment"].map(noms).value_counts()
    graph.afficher(graph.donut(tailles, [graph.couleur(i) for i in range(len(tailles))],
                               centre=f"<b>{t.nombre(len(points))}</b>"), t("v.seg_donut_t"))
with w2, panneau("seg_boites"):
    pts = points.assign(nom_segment=points["segment"].map(noms))
    ordre = pts.groupby("nom_segment")["score"].median().sort_values(ascending=False).index.tolist()
    graph.afficher(graph.boites_groupes(pts, "nom_segment", "score", t("commun.score"), ordre), t("v.seg_boites_t"))
