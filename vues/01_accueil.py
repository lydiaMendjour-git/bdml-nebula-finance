"""Page 1 — Enjeux : chiffres clés et premiers visuels (niveaux, cessations, carte)."""

import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, entete, kpis, panneau
from src.contexte import contexte

ctx = contexte()
t, calc, graph = ctx.t, ctx.calc, ctx.graph
entete(t("p.accueil.surtitre"), t("p.accueil.titre"), t("p.accueil.intro"))
ctx.filtres.barre_page("accueil")

ent, comptes = ctx.filtres.donnees()
if comptes.empty:
    aucune_donnee(t)
dernier = calc.dernier_exercice(comptes)
m = calc.mesures(dernier)
par_annee = calc.par_annee(comptes)

kpis([
    {"libelle": t("kpi.entreprises"), "valeur": t.nombre(m["entreprises"]), "icone": "🏢"},
    {"libelle": t("kpi.ca_total"), "valeur": t.euros(m["ca_total"]), "icone": "💶"},
    {"libelle": t("kpi.score"), "valeur": t.nombre(m["score"], 1), "unite": t("unite.sur100"), "icone": "🎯"},
    {"libelle": t("kpi.part_risque"), "valeur": t.pct(m["part_risque"]), "icone": "🔥",
     "detail": t("p.accueil.dernier_bilan")},
    {"libelle": t("kpi.cessation"), "valeur": t.pct(calc.mesures(comptes)["cessation"]), "icone": "🚪",
     "aide": t("def.cessation")},
])

c1, c2, c3 = st.columns([1, 1, 1.1], gap="medium")
with c1, panneau("donut"):
    niveaux = dernier["niveau"].value_counts().reindex(config.NIVEAUX).fillna(0)
    niveaux.index = [t.libelle("niveau", n) for n in niveaux.index]
    graph.afficher(graph.donut(niveaux, [config.COULEURS_NIVEAU[n] for n in config.NIVEAUX],
                               centre=f"<b>{t.pct(m['part_risque'], 0)}</b><br>{t('p.accueil.a_risque')}"),
                   t("p.accueil.graph_t", pct=t.pct(m["part_risque"], 0)))
with c2, panneau("cessations"):
    cess = par_annee.loc[par_annee.index <= config.ANNEE_MAX - 2, "cessation"] * 100
    graph.afficher(graph.sucettes([str(a) for a in cess.index], cess.values, format_texte=lambda v: f"{t.nombre(v, 2)} %",
                                  couleur=graph.couleur(2), hauteur=300), t("p.accueil.cessation_t"))
with c3, panneau("carte"):
    deps = calc.par_groupe(dernier, ent, "dep")
    deps["dep"] = deps["dep"].astype(str)
    deps["nom"] = deps["dep"].map(ChargeurDonnees.noms_departements())
    fig = graph.choroplethe(deps, ChargeurDonnees.geojson(), "part_risque", t("kpi.part_risque"), ".0%")
    fig.update_layout(height=300)
    graph.afficher(fig, t("p.accueil.carte_t"))
aide(t("p.accueil.graph_aide"))

with st.expander(t("p.accueil.en_savoir_plus")):
    st.markdown(f"**{t('p.accueil.public_t')}** — {t('p.accueil.public')}")
    st.markdown(f"**{t('p.accueil.questions_t')}**")
    st.markdown("\n".join(f"{i}. {t(f'p.accueil.q{i}')}" for i in range(1, 5)))
    st.markdown(f"**{t('p.accueil.parcours_t')}** — {t('p.accueil.parcours')}")
