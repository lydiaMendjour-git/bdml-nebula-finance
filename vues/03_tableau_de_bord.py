"""Page 3 — Tableau de bord : KPI de la dernière année avec écarts à N-1 et à la France."""

import html

import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, ecart, entete, kpis, panneau, titre_section
from src.contexte import contexte

ctx = contexte()
t, calc, graph, sel = ctx.t, ctx.calc, ctx.graph, ctx.sel
annee = sel.annee_fin
territoire = ctx.filtres.libelle_territoire()
entete(t("p.tableau.surtitre"), t("p.tableau.titre"), t("p.tableau.intro", annee=annee, territoire=territoire))
ctx.filtres.barre_page("tableau_de_bord")

# Données sur toutes les années pour disposer de N-1, avec et sans filtre territorial
toutes = ChargeurDonnees.comptes()
ent, _ = ctx.filtres.donnees()
ent_nat, _ = ctx.filtres.donnees(avec_territoire=False)
local = toutes[toutes["siren"].isin(ent["siren"])]
national = toutes[toutes["siren"].isin(ent_nat["siren"])]
m = calc.mesures(local[local["annee"] == annee])
if m["entreprises"] == 0:
    aucune_donnee(t)
m_prec = calc.mesures(local[local["annee"] == annee - 1])
m_nat = calc.mesures(national[national["annee"] == annee])
a_prec = annee > config.ANNEE_MIN


def deltas(cle: str, points: bool = False, hausse_defavorable: bool = True, comparer_france: bool = True) -> list:
    res = []
    if a_prec:
        res.append(ecart(t, m[cle], m_prec[cle], t("commun.vs_n1", annee=annee - 1), points=points,
                         hausse_defavorable=hausse_defavorable))
    if comparer_france and sel.territorial:
        res.append(ecart(t, m[cle], m_nat[cle], t("commun.vs_france"), points=points,
                         hausse_defavorable=hausse_defavorable))
    return res


kpis([
    {"libelle": t("kpi.entreprises"), "valeur": t.nombre(m["entreprises"]), "icone": "🏢",
     "deltas": deltas("entreprises", hausse_defavorable=False, comparer_france=False)},
    {"libelle": t("kpi.score"), "valeur": t.nombre(m["score"], 1), "unite": t("unite.sur100"), "icone": "🎯",
     "deltas": deltas("score"), "aide": t("def.score")},
    {"libelle": t("kpi.part_risque"), "valeur": t.pct(m["part_risque"]), "icone": "🔥", "deltas": deltas("part_risque", True)},
    {"libelle": t("kpi.part_fp_negatifs"), "valeur": t.pct(m["part_fp_negatifs"]), "icone": "🧯",
     "deltas": deltas("part_fp_negatifs", True), "aide": t("def.fp")},
])
kpis([
    {"libelle": t("kpi.ca_median"), "valeur": t.euros(m["ca_median"]), "icone": "💶",
     "deltas": deltas("ca_median", hausse_defavorable=False)},
    {"libelle": t("kpi.marge_ebe"), "valeur": t.nombre(m["marge_ebe"], 1), "unite": " %", "icone": "📈",
     "deltas": deltas("marge_ebe", hausse_defavorable=False), "aide": t("def.marge_ebe")},
    {"libelle": t("kpi.part_perte"), "valeur": t.pct(m["part_perte"]), "icone": "📉", "deltas": deltas("part_perte", True)},
    {"libelle": t("kpi.delai_clients"), "valeur": t.nombre(m["delai_clients"], 0), "unite": t("unite.jours"),
     "icone": "⏳", "deltas": deltas("delai_clients"), "aide": t("def.delai")},
])
aide(t("p.tableau.lecture"))

dernier = calc.dernier_exercice(local[local["annee"].between(sel.annee_debut, sel.annee_fin)])
gauche, droite = st.columns([1, 1.25], gap="medium")
with gauche, panneau("niveaux"):
    annee_courante = local[local["annee"] == annee]
    niveaux = annee_courante["niveau"].value_counts().reindex(config.NIVEAUX).fillna(0)
    niveaux.index = [t.libelle("niveau", n) for n in niveaux.index]
    graph.afficher(graph.donut(niveaux, [config.COULEURS_NIVEAU[n] for n in config.NIVEAUX],
                               centre=f"<b>{t.nombre(m['score'], 0)}</b><br>{t('g.score_moyen')}", hauteur=330),
                   t("p.tableau.niveaux_t", pct=t.pct(m["part_risque"], 0), annee=annee))
    aide(t("p.tableau.niveaux_aide"))
with droite, panneau("secteurs"):
    secteurs = calc.par_groupe(dernier, ent, "section").sort_values("score", ascending=False).head(12)
    if len(secteurs):
        graph.afficher(graph.sucettes([t.libelle("section", s) for s in secteurs["section"]], secteurs["score"],
                                      format_texte=lambda v: t.nombre(v, 1), reference=dernier["score"].mean(),
                                      libelle_reference=t("commun.moyenne")),
                       t("p.tableau.secteurs_t", secteur=t.libelle("section", secteurs.iloc[0]["section"])))
        aide(t("p.tableau.secteurs_aide"))

with panneau("bulles"):
    echant = annee_courante.dropna(subset=["taux_d_endettement", "marge_ebe"])
    echant = echant[echant["taux_d_endettement"].between(0, 600) & echant["marge_ebe"].between(-60, 60)]
    echant = echant.sample(min(len(echant), 2500), random_state=1)
    graph.afficher(graph.bulles(echant, "taux_d_endettement", "marge_ebe", "chiffre_d_affaires",
                                t.libelle("variable", "taux_d_endettement"), t.libelle("variable", "marge_ebe")),
                   t("p.tableau.bulles_t"))
    aide(t("p.tableau.bulles_aide"))

with panneau("alertes"):
    titre_section(t("p.tableau.alertes_t"), "🚨")
    alertes = calc.alertes_entreprises(local[local["annee"] >= annee - 1])
    alertes = alertes[alertes["annee"] == annee].head(6).merge(ent[["siren", "nom", "section"]], on="siren")
    lignes = []
    for i, r in enumerate(alertes.itertuples()):
        coul = config.COULEURS_NIVEAU.get(r.niveau, "#9A93B5")
        nom = html.escape(r.nom) if isinstance(r.nom, str) else t("commun.anonyme")
        motifs = ", ".join(t("motif." + mo) for mo in r.motifs)
        variation = "" if r.variation != r.variation else f"▲ {t.nombre(r.variation, 1)}"
        lignes.append(f"""<div class="alerte" style="animation-delay:{0.05 * i:.2f}s">
            <div class="barre" style="background:{coul};box-shadow:0 0 10px {coul}"></div>
            <div><div class="nom">{nom}</div><div class="meta">SIREN {r.siren} · {t.libelle('section', r.section)} · {motifs}</div></div>
            <div class="fleche" style="color:#FCA5A5">{variation}<small>score {r.score:.0f}</small></div></div>""")
    st.markdown("".join(lignes), unsafe_allow_html=True)
    if st.button(t("p.tableau.alertes_bouton")):
        st.switch_page("vues/12_alertes.py")


# ------------------------------------------------------------------ visuels complémentaires (sélection croisée)
v1, v2 = st.columns([1.2, 1], gap="medium")
with v1, panneau("secteurs_100"):
    d = annee_courante.merge(ent[["siren", "section"]], on="siren")
    table = d.groupby(["section", "niveau"], observed=True).size().unstack()
    table = table[table.sum(axis=1) >= 30]
    codes = {t.libelle("section", s): s for s in table.index}
    table.index = [t.libelle("section", s) for s in table.index]
    evenement = graph.afficher(graph.barres_niveaux_100(table), t("v.secteurs_100_t"), on_select="rerun",
                               selection_mode="points", key="tb_secteurs")
    if evenement and evenement.selection and evenement.selection.points:
        secteur = evenement.selection.points[0].get("y")
        if secteur in codes and st.session_state.get("f_sections") != [codes[secteur]]:
            st.session_state["f_sections"] = [codes[secteur]]
            st.rerun()
    aide(t("v.selection_aide"))
with v2, panneau("halteres"):
    d = local[local["annee"].isin([annee - 1, annee])].merge(ent[["siren", "section"]], on="siren")
    table = d.groupby(["section", "annee"], observed=True)["niveau"].apply(
        lambda s: s.isin(["eleve", "critique"]).mean() * 100).unstack()
    if annee - 1 in table.columns and annee in table.columns:
        table = table.dropna().sort_values(annee, ascending=False).head(12)
        table.index = [t.libelle("section", s) for s in table.index]
        graph.afficher(graph.halteres(table, annee - 1, annee, lambda v: f"{t.nombre(v, 0)} %", "%"),
                       t("v.halteres_t", a1=annee - 1, a2=annee))
with panneau("densite"):
    dd = annee_courante.dropna(subset=["taux_d_endettement", "marge_ebe"])
    dd = dd[dd["taux_d_endettement"].between(0, 250) & dd["marge_ebe"].between(-25, 35)]
    graph.afficher(graph.densite(dd.sample(min(len(dd), 20_000), random_state=2), "taux_d_endettement", "marge_ebe",
                                 t.libelle("variable", "taux_d_endettement"), t.libelle("variable", "marge_ebe")),
                   t("v.densite_t"))
if st.session_state.get("f_sections"):
    if st.button(t("v.reinitialiser_selection"), type="secondary"):
        st.session_state["f_sections"] = []
        st.rerun()
