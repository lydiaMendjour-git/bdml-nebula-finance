"""Page 7 — Secteurs & territoires : carte, classements, carte de chaleur, exploration détaillée."""

import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, entete, panneau, titre_section
from src.contexte import contexte

ctx = contexte()
t, calc, graph, sel = ctx.t, ctx.calc, ctx.graph, ctx.sel
entete(t("p.territoires.surtitre"), t("p.territoires.titre"), t("p.territoires.intro"))
ctx.filtres.barre_page("secteurs_territoires")

# Les territoires sont comparés entre eux : on ignore le filtre territorial ici.
ent, comptes = ctx.filtres.donnees(avec_territoire=False)
if comptes.empty:
    aucune_donnee(t)
dernier = calc.dernier_exercice(comptes)
noms_deps = ChargeurDonnees.noms_departements()

MESURES = {"score": (t("kpi.score"), ".1f", 1), "part_risque": (t("kpi.part_risque"), ".1%", 0),
           "part_fp_negatifs": (t("kpi.part_fp_negatifs"), ".1%", 0), "marge_ebe": (t("kpi.marge_ebe"), ".1f", 1),
           "delai_clients": (t("kpi.delai_clients"), ".0f", 0)}
mesure = st.segmented_control(t("p.territoires.mesure"), list(MESURES), default="score", key="terr_mesure",
                              format_func=lambda m: MESURES[m][0]) or "score"
libelle, fmt, dec = MESURES[mesure]


def formater(v: float) -> str:
    return t.pct(v, 1) if fmt.endswith("%") else t.nombre(v, dec)


deps = calc.par_groupe(dernier, ent, "dep")
deps["dep"] = deps["dep"].astype(str)
deps["nom"] = deps["dep"].map(noms_deps).fillna(deps["dep"])
inverse = mesure == "marge_ebe"  # pour la marge, la valeur la plus haute est favorable
metropole = deps[deps["dep"].str.len() == 2]
tete = metropole.sort_values(mesure, ascending=inverse).iloc[0]

gauche, droite = st.columns([1.4, 1], gap="medium")
with gauche, panneau("carte"):
    graph.afficher(graph.choroplethe(deps, ChargeurDonnees.geojson(), mesure, libelle, fmt),
                   t("p.territoires.carte_t", dep=f"{tete['nom']} ({tete['dep']})", val=formater(tete[mesure])))
    aide(t("p.territoires.carte_aide"))
with droite, panneau("classement"):
    top = deps.sort_values(mesure, ascending=inverse).head(15)
    graph.afficher(graph.sucettes([f"{n} ({d})" for n, d in zip(top["nom"], top["dep"])], top[mesure],
                                  format_texte=formater, reference=deps[mesure].mean(),
                                  libelle_reference=t("commun.moyenne"), hauteur=560), t("p.territoires.classement_t"))

g1, g2 = st.columns([1, 1.4], gap="medium")
with g1, panneau("secteurs"):
    secteurs = calc.par_groupe(dernier, ent, "section").sort_values(mesure, ascending=inverse)
    graph.afficher(graph.sucettes([t.libelle("section", s) for s in secteurs["section"]], secteurs[mesure],
                                  format_texte=formater, couleur=graph.couleur(1)), t("p.territoires.secteurs_t"))
with g2, panneau("heatmap"):
    table = calc.croisement(dernier, ent, "section", "region", "score")
    table = table.loc[table.notna().sum(axis=1) >= 3]
    graph.afficher(graph.carte_chaleur(table, ".0f", [t.libelle("section", s) for s in table.index]),
                   t("p.territoires.heatmap_t"))
    aide(t("p.territoires.heatmap_aide"))

# ------------------------------------------------------------------ exploration détaillée
titre_section(t("p.territoires.drill"), "🔭")
regions = sorted(config.REGIONS_DEPARTEMENTS)
d1, d2 = st.columns([1, 1.3], gap="medium")
with d1, panneau("drill_dep"):
    region = st.selectbox(t("commun.region"), regions,
                          index=regions.index(sel.region) if sel.region in regions else regions.index("Île-de-France"))
    dans = deps[deps["dep"].isin(config.REGIONS_DEPARTEMENTS[region])].sort_values("score", ascending=False)
    graph.afficher(graph.barres_h([f"{n} ({d})" for n, d in zip(dans["nom"], dans["dep"])], dans["score"],
                                  format_texte=lambda v: t.nombre(v, 1), reference=deps["score"].mean(),
                                  libelle_reference=t("commun.moyenne")), t("p.territoires.drill_dep_t", region=region))
with d2, panneau("drill_ent"):
    choix = list(dans["dep"]) or config.REGIONS_DEPARTEMENTS[region]
    dep = st.selectbox(t("commun.departement"), choix, format_func=lambda d: f"{d} · {noms_deps.get(d, d)}")
    sirens = ent.loc[ent["dep"] == dep, ["siren", "nom", "section"]]
    top_ent = dernier.merge(sirens, on="siren").sort_values("score", ascending=False).head(15)
    st.markdown(f'<div class="titre-graphique">{t("p.territoires.drill_ent_t", dep=noms_deps.get(dep, dep))}</div>',
                unsafe_allow_html=True)
    selection = st.dataframe(
        top_ent.assign(nom=top_ent["nom"].fillna(t("commun.anonyme")),
                       secteur=[t.libelle("section", s) for s in top_ent["section"]])[
            ["siren", "nom", "secteur", "score", "chiffre_d_affaires"]],
        hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row",
        column_config={"score": st.column_config.ProgressColumn(t("commun.score"), min_value=0, max_value=100, format="%.0f"),
                       "nom": t("commun.nom"), "secteur": t("commun.secteur"),
                       "chiffre_d_affaires": st.column_config.NumberColumn(t.libelle("variable", "chiffre_d_affaires"),
                                                                           format="localized")})
    if selection and selection.selection.rows:
        st.session_state["siren_fiche"] = top_ent.iloc[selection.selection.rows[0]]["siren"]
        st.switch_page("vues/06_fiche_client.py")
