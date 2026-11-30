"""Page 14 — Méthodologie : définitions, méthodes, organisation du code, reproduction."""

import pandas as pd
import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.composants import entete, panneau, titre_section
from src.contexte import contexte

ctx = contexte()
t = ctx.t
entete(t("p.methodo.surtitre"), t("p.methodo.titre"), t("p.methodo.intro"))


q = ChargeurDonnees.qualite()
with panneau("pipeline"):
    etapes = [t("p.methodo.n_api"), t("p.methodo.n_ratios"), t("p.methodo.n_sirene"), t("p.methodo.n_nettoyage"),
              t("p.methodo.n_comptes"), t("p.methodo.n_modele"), t("p.methodo.n_score"), t("p.methodo.n_app")]
    v = q["controles"]["volumes_finaux"]["comptes"]
    ctx.graph.afficher(ctx.graph.sankey(etapes, [0, 0, 1, 2, 3, 4, 4, 5, 6], [1, 2, 3, 3, 4, 5, 7, 6, 7],
                                        [3_434_123, 120_000, 3_434_123, 120_000, v, v, v, v, v], hauteur=360),
                       t("p.methodo.pipeline_t"))

titre_section(t("p.methodo.definitions"), "📐")
definitions = pd.DataFrame([
    (t("commun.score"), t("def.score")), (t("commun.niveau"), t("def.niveaux")),
    (t("kpi.cessation"), t("def.cessation")), (t("kpi.marge_ebe"), t("def.marge_ebe")),
    (t("kpi.endettement"), t("def.endettement")), (t("kpi.liquidite"), t("def.liquidite")),
    (t("kpi.part_fp_negatifs"), t("def.fp")), (t("kpi.delai_clients"), t("def.delai")),
    (t("nav.alertes"), t("def.alerte")),
], columns=[t("commun.indicateur"), t("p.methodo.formule")])
st.dataframe(definitions, hide_index=True, width="stretch")

with st.expander(t("p.methodo.methodes")):
    st.markdown("\n".join(f"- {t(f'p.methodo.m{i}')}" for i in range(1, 5)))

STRUCTURE = """app.py                       # navigation, langue, thème, filtres
vues/01_accueil.py … 14_methodologie.py
src/config.py                # chemins, sources, référentiels
src/i18n.py                  # Traducteur (FR/EN)
src/theme.py                 # GestionnaireTheme (sombre/clair)
src/chargement.py            # ChargeurDonnees (cache)
src/nettoyage.py             # PreparateurDonnees, QualiteDonnees
src/modele.py                # ModeleRisque (3 modèles, SHAP)
src/indicateurs.py           # CalculateurKPI, alertes, anomalies
src/graphiques.py            # FabriqueGraphiques (Plotly)
src/filtres.py               # FiltresGlobaux
src/insights.py              # GenerateurInsights
src/composants.py            # bannière, cartes KPI
scripts/telecharger_donnees.py, preparer_donnees.py
tests/test_app.py"""
COMMANDES = r"""python -m venv .venv --system-site-packages
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/telecharger_donnees.py   # --rafraichir pour forcer
python scripts/preparer_donnees.py
streamlit run app.py"""

with st.expander(t("p.methodo.structure") + " · " + t("p.methodo.reproduire")):
    g, d = st.columns(2, gap="large")
    g.code(STRUCTURE, language="text")
    d.code(COMMANDES, language="powershell")
with st.expander(t("p.donnees.limites")):
    st.markdown("\n".join(f"- {t('hyp.' + cle)}" for cle in q["hypotheses"]))
st.markdown(f"🌐 **{t('p.methodo.en_ligne')}** : [{config.URL_APPLICATION}]({config.URL_APPLICATION})")
