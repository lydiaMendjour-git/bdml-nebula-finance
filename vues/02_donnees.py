"""Page 2 — Données & qualité : entonnoir des lignes, couverture, valeurs manquantes, corrélations."""

import pandas as pd
import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.composants import aide, entete, kpis, panneau
from src.contexte import contexte

ctx = contexte()
t, graph = ctx.t, ctx.graph
q = ChargeurDonnees.qualite()
c = q["controles"]
entete(t("p.donnees.surtitre"), t("p.donnees.titre"), t("p.donnees.intro"))

confid = sum(v for k, v in c["confidentialite"].items() if k.startswith("Partiellement"))
total_confid = sum(c["confidentialite"].values()) or 1
bornees = sum(v["valeurs_bornees"] for v in c["winsorisation"].values())
js = c["jointure_sirene"]
kpis([
    {"libelle": t("p.donnees.c_doublons"), "valeur": t.nombre(c["doublons"]["bilans_multiples_ecartes"]), "icone": "♊"},
    {"libelle": t("p.donnees.c_vides"), "valeur": t.nombre(c["valeurs_impossibles"]["comptes_entierement_vides"]), "icone": "🕳️"},
    {"libelle": t("p.donnees.c_extremes"), "valeur": t.nombre(bornees), "icone": "📏"},
    {"libelle": t("p.donnees.c_confid"), "valeur": t.pct(confid / total_confid), "icone": "🔒"},
    {"libelle": t("p.donnees.c_sirene"), "valeur": t.pct(js["trouvees_dans_sirene"] / js["entreprises_echantillon"]), "icone": "🔗"},
])

lus = q["etapes"][0]["lignes_apres"]
dedoublonnes = next(e["lignes_apres"] for e in q["etapes"] if e["etape"].startswith("un bilan"))
echantillon = next(e["lignes_apres"] for e in q["etapes"] if e["etape"].startswith("échantillon"))
final = c["volumes_finaux"]["comptes"]
g1, g2 = st.columns([1.1, 1], gap="medium")
with g1, panneau("entonnoir"):
    graph.afficher(graph.entonnoir([t("p.donnees.f_lus"), t("p.donnees.f_dedoublonnes"), t("p.donnees.f_echantillon"),
                                    t("p.donnees.f_nettoyes")], [lus, dedoublonnes, echantillon, final]),
                   t("p.donnees.entonnoir_t", n=t.nombre(final)))
    aide(t("p.donnees.entonnoir_aide"))
with g2, panneau("couverture"):
    comptes = ChargeurDonnees.comptes()
    couverture = comptes.groupby("annee").size()
    confidentiels = comptes[comptes["confidentialite"].str.startswith("Partiellement", na=False)].groupby("annee").size()
    table = pd.DataFrame({t("p.donnees.publics"): couverture - confidentiels.reindex(couverture.index).fillna(0),
                          t("p.donnees.confidentiels"): confidentiels.reindex(couverture.index).fillna(0)})
    graph.afficher(graph.barres_groupees(table, t("g.exercices")), t("p.donnees.couverture_t"))

g3, g4 = st.columns(2, gap="medium")
with g3, panneau("manquants"):
    manq = pd.Series(q["manquants"]).sort_values(ascending=False).head(14)
    graph.afficher(graph.sucettes([t.libelle("variable", v) for v in manq.index], manq.values,
                                  format_texte=lambda v: f"{t.nombre(v, 0)} %", couleur=graph.couleur(1)),
                   t("p.donnees.manquants_t"))
    aide(t("p.donnees.manquants_aide"))
with g4, panneau("correlations"):
    variables = ["marge_ebe", "taux_d_endettement", "autonomie_financiere", "ratio_de_liquidite",
                 "credit_clients_jours", "evolution_ca", "score"]
    echant = comptes[variables].sample(min(len(comptes), 30_000), random_state=config.GRAINE)
    graph.afficher(graph.correlations(echant, ctx.libelles_variables() | {"score": t("commun.score")}),
                   t("p.donnees.correlations_t"))

with st.expander(t("p.donnees.sources")):
    st.markdown(f"- {t('p.donnees.src_ratios')} [{config.PAGE_JEU_RATIOS}]({config.PAGE_JEU_RATIOS})\n"
                f"- {t('p.donnees.src_sirene')} [{config.PAGE_JEU_SIRENE}]({config.PAGE_JEU_SIRENE})\n"
                f"- {t('p.donnees.src_geo')}\n\n{t('p.donnees.licence')}")
    manifeste = ChargeurDonnees.manifeste()
    st.caption(t("p.donnees.cache_info", date=manifeste["mis_a_jour"].replace("T", " ")) if manifeste
               else t("p.donnees.cache_absent"))
    if st.button(t("p.donnees.rafraichir"), icon=":material/refresh:"):
        with st.spinner(t("p.donnees.rafraichir_encours")):
            ok, erreur = ChargeurDonnees.rafraichir()
        st.success(t("p.donnees.rafraichir_ok")) if ok else st.error(t("p.donnees.rafraichir_ko", erreur=erreur))
with st.expander(t("p.donnees.etapes")):
    tableau = pd.DataFrame(q["etapes"])
    tableau["etape"] = tableau["etape"].map(t.journal)
    tableau["detail"] = tableau["detail"].map(t.journal)
    st.dataframe(tableau, hide_index=True, width="stretch")
    w = pd.DataFrame(c["winsorisation"]).T
    w.index = [t.libelle("variable", v) for v in w.index]
    st.dataframe(w, width="stretch")
with st.expander(t("p.donnees.limites")):
    st.markdown("\n".join(f"- {t('hyp.' + cle)}" for cle in q["hypotheses"]))


# ------------------------------------------------------------------ visuels complémentaires
v1, v2 = st.columns(2, gap="medium")
with v1, panneau("violons"):
    echant_v = comptes.sample(min(len(comptes), 40_000), random_state=config.GRAINE)
    graph.afficher(graph.violons(echant_v.assign(marge_ebe=echant_v["marge_ebe"].clip(-60, 60)), "marge_ebe",
                                 t.libelle("variable", "marge_ebe")), t("v.violons_marge_t"))
with v2, panneau("boites_ratios"):
    longue = echant_v.melt(value_vars=["marge_ebe", "autonomie_financiere", "caf_sur_ca", "marge_nette"],
                           var_name="ratio", value_name="valeur")
    longue["ratio"] = longue["ratio"].map(lambda v: t.libelle("variable", v))
    longue = longue[longue["valeur"].between(-100, 150)]
    graph.afficher(graph.boites_groupes(longue, "ratio", "valeur", "%", list(longue["ratio"].unique())),
                   t("v.boites_ratios_t"))
