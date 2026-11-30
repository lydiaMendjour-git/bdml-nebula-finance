"""Page 12 — Alertes & rapports : dégradations d'entreprises et territoires atypiques."""

import pandas as pd
import streamlit as st

from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, entete, kpis, panneau
from src.contexte import contexte

ctx = contexte()
t, calc, graph, sel = ctx.t, ctx.calc, ctx.graph, ctx.sel
entete(t("p.alertes.surtitre"), t("p.alertes.titre"), t("p.alertes.intro"))
ctx.filtres.barre_page("alertes")

ent, _ = ctx.filtres.donnees()
toutes = ChargeurDonnees.comptes()
annee = sel.annee_fin
comptes = toutes[toutes["siren"].isin(ent["siren"]) & toutes["annee"].between(annee - 1, annee)]
if comptes.empty:
    aucune_donnee(t)
alertes = calc.alertes_entreprises(comptes)
alertes = alertes[alertes["annee"] == annee].merge(ent[["siren", "nom", "section", "dep"]], on="siren")
compte_motifs = pd.Series([m for ms in alertes["motifs"] for m in ms]).value_counts()

kpis([
    {"libelle": t("p.alertes.nb"), "valeur": t.nombre(len(alertes)), "icone": "🚨",
     "detail": f"/ {t.nombre((comptes['annee'] == annee).sum())}"},
    {"libelle": t("p.alertes.saut"), "valeur": t.nombre(compte_motifs.get("saut_score", 0)), "icone": "📈"},
    {"libelle": t("p.alertes.fp"), "valeur": t.nombre(compte_motifs.get("fonds_propres_negatifs", 0)), "icone": "🧯"},
    {"libelle": t("p.alertes.ca"), "valeur": t.nombre(compte_motifs.get("chute_ca", 0)), "icone": "📉"},
])

with panneau("treemap"):
    arbre = alertes.assign(secteur=[t.libelle("section", s) if isinstance(s, str) else "(?)" for s in alertes["section"]],
                           niveau_txt=[t.libelle("niveau", n) for n in alertes["niveau"]], n=1)
    arbre = arbre.groupby(["secteur", "niveau_txt"], as_index=False)["n"].sum()
    if len(arbre):
        tete = arbre.groupby("secteur")["n"].sum().idxmax()
        graph.afficher(graph.treemap(arbre, ["secteur", "niveau_txt"], "n", "niveau_txt"),
                       t("p.alertes.treemap_t", secteur=tete))

with panneau("liste"):
    st.markdown(f'<div class="titre-graphique">{t("p.alertes.liste_t", annee=annee)}</div>', unsafe_allow_html=True)
    tableau = alertes.assign(
        nom=alertes["nom"].fillna(t("commun.anonyme")),
        secteur=[t.libelle("section", s) for s in alertes["section"]],
        motifs_txt=[", ".join(t("motif." + m) for m in ms) for ms in alertes["motifs"]],
        niveau_txt=[t.libelle("niveau", n) for n in alertes["niveau"]],
    )[["siren", "nom", "niveau_txt", "score", "variation", "motifs_txt", "secteur", "dep"]]
    selection = st.dataframe(
        tableau, hide_index=True, width="stretch", height=420, on_select="rerun", selection_mode="single-row",
        column_config={"nom": t("commun.nom"), "niveau_txt": t("commun.niveau"),
                       "score": st.column_config.ProgressColumn(t("commun.score"), min_value=0, max_value=100, format="%.0f"),
                       "variation": st.column_config.NumberColumn("Δ score", format="%+.1f"),
                       "motifs_txt": t("p.alertes.motifs"), "secteur": t("commun.secteur"), "dep": t("commun.departement")})
    if selection and selection.selection.rows:
        st.session_state["siren_fiche"] = tableau.iloc[selection.selection.rows[0]]["siren"]
        st.switch_page("vues/06_fiche_client.py")
    st.download_button(t("p.alertes.rapport"), tableau.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       file_name=f"alertes_{annee}.csv", mime="text/csv")

with panneau("anomalies"):
    st.markdown(f'<div class="titre-graphique">{t("p.alertes.anomalies_t")}</div>', unsafe_allow_html=True)
    ent_nat, comptes_nat = ctx.filtres.donnees(avec_territoire=False)
    deps = calc.par_groupe(calc.dernier_exercice(comptes_nat), ent_nat, "dep")
    atypiques = calc.territoires_atypiques(deps)
    if atypiques.empty:
        st.info(t("p.alertes.aucune_anomalie"))
    else:
        noms = ChargeurDonnees.noms_departements()
        atypiques["dep"] = atypiques["dep"].astype(str)
        graph.afficher(graph.barres_h([f"{noms.get(d, d)} ({d})" for d in atypiques["dep"]], atypiques["z"],
                                      format_texte=lambda v: f"z = {t.nombre(v, 1, signe=True)}",
                                      couleurs=["#EF4444" if z > 0 else "#22C55E" for z in atypiques["z"]]))
        aide(t("def.alerte"))


# ------------------------------------------------------------------ visuels complémentaires
v1, v2 = st.columns(2, gap="medium")
with v1, panneau("pareto"):
    par_secteur = alertes["section"].map(lambda s: t.libelle("section", s)).value_counts()
    graph.afficher(graph.pareto(par_secteur, t("p.alertes.nb")), t("v.pareto_t"))
with v2, panneau("alertes_regions"):
    alertes_r = alertes.merge(ent[["siren", "region"]], on="siren")["region"].value_counts().head(13)
    graph.afficher(graph.sucettes(alertes_r.index, alertes_r.values, format_texte=lambda v: t.nombre(v),
                                  couleur=graph.couleur(3)), t("v.alertes_regions_t"))
with panneau("variations"):
    graph.afficher(graph.histogramme(alertes["variation"].dropna(), "Δ score", nb=40), t("v.variations_t"))


# ------------------------------------------------------------------ rangée supplémentaire
w1, w2 = st.columns(2, gap="medium")
with w1, panneau("motifs_donut"):
    motifs_n = compte_motifs.rename(index=lambda m: t("motif." + m))
    graph.afficher(graph.donut(motifs_n, [graph.couleur(i) for i in (2, 3, 1)], centre=f"<b>{t.nombre(len(alertes))}</b>"),
                   t("v.motifs_t"))
with w2, panneau("alertes_tailles"):
    d = alertes.merge(ent[["siren", "taille"]], on="siren")
    table = d.groupby(["taille", "niveau"], observed=True).size().unstack()
    table.index = [t.libelle("taille", x) for x in table.index]
    graph.afficher(graph.barres_niveaux_100(table), t("v.alertes_tailles_t"))
