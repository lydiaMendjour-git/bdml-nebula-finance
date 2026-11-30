"""NEBULA · Risk Intelligence — suivi du risque financier des entreprises (données publiques).

Lancement : ``streamlit run app.py``

Ce fichier configure la page, applique la langue et le thème, construit le
menu de navigation de la barre latérale et les filtres globaux, puis affiche
la page choisie (dossier ``vues/``).
"""

from __future__ import annotations

import streamlit as st
from streamlit_option_menu import option_menu

from src import config

st.set_page_config(page_title=f"{config.NOM_APP} · {config.SOUS_NOM}", page_icon="🪐", layout="wide",
                   initial_sidebar_state="auto")

from src.chargement import ChargeurDonnees  # noqa: E402
from src.composants import banniere, intro, logo_sidebar  # noqa: E402
from src.filtres import FiltresGlobaux  # noqa: E402
from src.i18n import LANGUES, Traducteur  # noqa: E402
from src.theme import GestionnaireTheme  # noqa: E402

# Le contrôle de langue peut être désélectionné : on revient alors au français.
if not st.session_state.get(Traducteur.CLE):
    st.session_state[Traducteur.CLE] = "fr"

t = Traducteur()
theme = GestionnaireTheme()
theme.synchroniser_streamlit()
theme.appliquer()

if not ChargeurDonnees.donnees_disponibles():
    st.error("Fichiers traités absents : lancez `python scripts/telecharger_donnees.py` puis "
             "`python scripts/preparer_donnees.py`.")
    st.stop()

# (fichier, clé du titre, icône Bootstrap du menu, emoji de la bannière)
PAGES = [
    ("vues/01_accueil.py", "nav.accueil", "stars", "🪐"),
    ("vues/02_donnees.py", "nav.donnees", "database-fill-check", "🗄️"),
    ("vues/03_tableau_de_bord.py", "nav.tableau", "grid-1x2-fill", "📊"),
    ("vues/04_tendances.py", "nav.tendances", "graph-up-arrow", "📈"),
    ("vues/05_portefeuille.py", "nav.portefeuille", "people-fill", "👥"),
    ("vues/06_fiche_client.py", "nav.fiche", "person-vcard-fill", "🪪"),
    ("vues/07_secteurs_territoires.py", "nav.territoires", "map-fill", "🗺️"),
    ("vues/08_benchmark.py", "nav.benchmark", "bar-chart-steps", "⚖️"),
    ("vues/09_modele_ml.py", "nav.modele", "cpu-fill", "🧠"),
    ("vues/10_simulateur.py", "nav.simulateur", "sliders", "🎚️"),
    ("vues/11_segmentation.py", "nav.segmentation", "bullseye", "🌌"),
    ("vues/12_alertes.py", "nav.alertes", "bell-fill", "🚨"),
    ("vues/13_recommandations.py", "nav.recommandations", "lightbulb-fill", "💡"),
    ("vues/14_methodologie.py", "nav.methodologie", "journal-text", "📘"),
]
pages = [st.Page(f, title=t(cle), url_path=f.split("/")[1][3:-3], default=(i == 0))
         for i, (f, cle, _, _) in enumerate(PAGES)]
titres = [t(cle) for _, cle, _, _ in PAGES]
page = st.navigation(pages, position="hidden")
actuelle = titres.index(page.title)

intro()
p = theme.p
with st.sidebar:
    logo_sidebar()
    st.markdown(f'<div class="titre-nav">{t("barre.navigation")}</div>', unsafe_allow_html=True)
    choix = option_menu(
        None, titres, icons=[x[2] for x in PAGES], default_index=actuelle,
        key=f"menu_{actuelle}_{t.langue}_{theme.nom}",
        styles={
            "container": {"padding": "6px", "border-radius": "16px",
                          "background-color": "rgba(21,18,31,0.55)" if theme.sombre else "rgba(255,255,255,0.85)",
                          "border": "1px solid rgba(168,85,247,0.22)"},
            "icon": {"color": "#D8B4FE" if theme.sombre else "#7C3AED", "font-size": "17px", "margin-right": "6px"},
            "nav-link": {"font-family": "Sora, Inter, sans-serif", "font-size": "14.5px", "font-weight": "500",
                         "white-space": "nowrap", "color": "#EDE9FE" if theme.sombre else "#2E1065",
                         "border-radius": "12px", "margin": "3px 0", "padding": "9px 12px",
                         "--hover-color": "rgba(168,85,247,0.22)"},
            "nav-link-selected": {"background": "linear-gradient(120deg, #7C3AED, #A855F7 60%, #EC4899)",
                                  "color": "#ffffff", "font-weight": "700",
                                  "box-shadow": "0 0 18px rgba(168,85,247,0.5)"},
        },
    )
    if choix != page.title:
        st.switch_page(pages[titres.index(choix)])

    # Les widgets ont leur propre clé ; la valeur retenue est recopiée dans une clé
    # permanente, qui n'est pas effacée quand on change de page.
    st.session_state["w_langue"] = t.langue
    st.session_state["w_theme"] = theme.sombre
    st.segmented_control(t("barre.langue"), list(LANGUES), key="w_langue", format_func=LANGUES.get,
                         on_change=lambda: st.session_state.update({Traducteur.CLE: st.session_state["w_langue"] or "fr"}))
    st.toggle(t("barre.theme_sombre"), key="w_theme",
              on_change=lambda: st.session_state.update({GestionnaireTheme.CLE: st.session_state["w_theme"]}))
    st.divider()
    FiltresGlobaux(t).afficher()

    paquet = ChargeurDonnees.modele().paquet
    m = paquet["metriques"][paquet["meilleur"]]
    st.markdown(
        f"""<div class="pied-sidebar"><span class="point-vivant"></span><b>{t("barre.modele_actif")}</b> :
        {paquet["meilleur"]}<br>{t("barre.pied", auc=t.nombre(m["AUC-ROC"], 3), date=paquet["date"],
        debut=config.ANNEE_MIN, fin=config.ANNEE_MAX, n=t.nombre(len(ChargeurDonnees.entreprises())))}</div>""",
        unsafe_allow_html=True)

entreprises_f, _ = FiltresGlobaux.donnees()
banniere(t, page.title, PAGES[actuelle][3], len(entreprises_f))
page.run()
st.markdown(f'<div class="pied-page">{config.NOM_APP} · {config.SOUS_NOM} — {t("banniere.source")} · '
            f'{t("pied.projet")} · 🌐 <a href="{config.URL_APPLICATION}" target="_blank">{config.URL_APPLICATION}</a></div>',
            unsafe_allow_html=True)
