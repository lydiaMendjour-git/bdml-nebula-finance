"""Page 5 — Portefeuille : tableau filtrable des entreprises, recherche, export, accès à la fiche."""

import streamlit as st

from src.composants import aucune_donnee, entete, kpis
from src.contexte import contexte

ctx = contexte()
t, calc = ctx.t, ctx.calc
entete(t("p.portefeuille.surtitre"), t("p.portefeuille.titre"), t("p.portefeuille.intro"))
ctx.filtres.barre_page("portefeuille")

ent, comptes = ctx.filtres.donnees()
if comptes.empty:
    aucune_donnee(t)
dernier = calc.dernier_exercice(comptes).merge(
    ent[["siren", "nom", "section", "taille", "dep", "region"]], on="siren")

recherche = st.text_input(t("p.portefeuille.recherche"), placeholder=t("p.portefeuille.recherche_aide"))
vue = dernier
if recherche:
    motif = recherche.strip().lower()
    vue = vue[vue["siren"].str.contains(motif, regex=False) | vue["nom"].fillna("").str.lower().str.contains(motif, regex=False)]
vue = vue.sort_values("score", ascending=False)

kpis([
    {"libelle": t("p.portefeuille.affichees"), "valeur": t.nombre(len(vue)), "icone": "🏢",
     "detail": f"/ {t.nombre(len(dernier))}"},
    {"libelle": t("kpi.ca_total"), "valeur": t.euros(vue["chiffre_d_affaires"].sum()), "icone": "💶"},
    {"libelle": t("kpi.score"), "valeur": t.nombre(vue["score"].mean() if len(vue) else 0, 1),
     "unite": t("unite.sur100"), "icone": "🎯"},
    {"libelle": t("kpi.part_risque"), "valeur": t.nombre(vue["niveau"].isin(["eleve", "critique"]).sum()), "icone": "🔥"},
])

PASTILLES = {"faible": "🟢", "modere": "🟠", "eleve": "🔴", "critique": "🟣"}
affiche = vue.head(5000).assign(
    nom=lambda d: d["nom"].fillna(t("commun.anonyme")),
    risque=lambda d: [f"{PASTILLES[n]} {t.libelle('niveau', n)}" for n in d["niveau"]],
    secteur=lambda d: [t.libelle("section", s) for s in d["section"]],
    proba_pct=lambda d: d["proba"] * 100,
)[["siren", "nom", "risque", "score", "proba_pct", "annee", "chiffre_d_affaires", "marge_ebe",
   "taux_d_endettement", "autonomie_financiere", "ratio_de_liquidite", "secteur", "dep"]]
selection = st.dataframe(
    affiche, hide_index=True, width="stretch", height=540, on_select="rerun", selection_mode="single-row",
    column_config={
        "siren": st.column_config.TextColumn("SIREN", width="small"),
        "nom": st.column_config.TextColumn(t("commun.nom"), width="medium"),
        "risque": st.column_config.TextColumn(t("commun.niveau")),
        "score": st.column_config.ProgressColumn(t("commun.score"), min_value=0, max_value=100, format="%.0f"),
        "proba_pct": st.column_config.NumberColumn("P(24 m)", format="%.1f %%"),
        "annee": st.column_config.NumberColumn(t("commun.annee"), format="%d"),
        "chiffre_d_affaires": st.column_config.NumberColumn(t.libelle("variable", "chiffre_d_affaires"), format="localized"),
        "marge_ebe": st.column_config.NumberColumn(t.libelle("variable", "marge_ebe"), format="%.1f"),
        "taux_d_endettement": st.column_config.NumberColumn(t.libelle("variable", "taux_d_endettement"), format="%.0f"),
        "autonomie_financiere": st.column_config.NumberColumn(t.libelle("variable", "autonomie_financiere"), format="%.0f"),
        "ratio_de_liquidite": st.column_config.NumberColumn(t.libelle("variable", "ratio_de_liquidite"), format="%.2f"),
        "secteur": t("commun.secteur"), "dep": t("commun.departement"),
    })
if len(vue) > 5000:
    st.caption(t("p.portefeuille.limite"))

c1, c2 = st.columns(2)
lignes = selection.selection.rows if selection else []
with c1:
    if lignes:
        choisie = affiche.iloc[lignes[0]]
        if st.button(t("p.portefeuille.ouvrir", nom=choisie["nom"]), width="stretch"):
            st.session_state["siren_fiche"] = choisie["siren"]
            st.switch_page("vues/06_fiche_client.py")
    else:
        st.caption(t("p.portefeuille.cliquer"))
with c2:
    st.download_button(t("p.portefeuille.exporter"), affiche.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       file_name="portefeuille_filtre.csv", mime="text/csv", width="stretch")


# ------------------------------------------------------------------ visuels complémentaires
from src import config as _config  # noqa: E402
from src.composants import panneau as _panneau  # noqa: E402

graph = ctx.graph
v1, v2, v3 = st.columns([1, 1.3, 1], gap="medium")
with v1, _panneau("pf_donut"):
    niveaux = vue["niveau"].value_counts().reindex(_config.NIVEAUX).fillna(0)
    niveaux.index = [t.libelle("niveau", n) for n in niveaux.index]
    graph.afficher(graph.donut(niveaux, [_config.COULEURS_NIVEAU[n] for n in _config.NIVEAUX],
                               centre=f"<b>{t.nombre(len(vue))}</b>"), t("v.pf_donut_t"))
with v2, _panneau("pf_treemap"):
    arbre = vue.assign(secteur=[t.libelle("section", s) for s in vue["section"]],
                       niveau_txt=[t.libelle("niveau", n) for n in vue["niveau"]],
                       ca=vue["chiffre_d_affaires"].clip(lower=0).fillna(0))
    arbre = arbre[arbre["niveau"].isin(["eleve", "critique"])].groupby(["secteur", "niveau_txt"], as_index=False)["ca"].sum()
    if len(arbre) and arbre["ca"].sum() > 0:
        graph.afficher(graph.treemap(arbre, ["secteur", "niveau_txt"], "ca", "niveau_txt"), t("v.pf_treemap_t"))
with v3, _panneau("pf_histo"):
    graph.afficher(graph.histogramme(vue["score"], t("commun.score"), nb=25, reference=50), t("v.pf_histo_t"))


# ------------------------------------------------------------------ rangée supplémentaire
w1, w2 = st.columns(2, gap="medium")
with w1, _panneau("pf_tailles"):
    ordre = [x for x in _config.CLASSES_EFFECTIF if x in set(vue["taille"].astype(str))]
    graph.afficher(graph.boites_groupes(vue.assign(taille_txt=vue["taille"].astype(str).map(lambda x: t.libelle("taille", x))),
                                        "taille_txt", "score", t("commun.score"), [t.libelle("taille", x) for x in ordre]),
                   t("v.pf_tailles_t"))
with w2, _panneau("pf_critiques"):
    critiques = vue[vue["niveau"] == "critique"]["section"].map(lambda s: t.libelle("section", s)).value_counts().head(10)
    graph.afficher(graph.sucettes(critiques.index, critiques.values, format_texte=lambda v: t.nombre(v),
                                  couleur=_config.COULEURS_NIVEAU["critique"]), t("v.pf_critiques_t"))
