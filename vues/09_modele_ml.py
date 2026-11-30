"""Page 9 — Modèle ML : comparaison des modèles, ROC, matrice de confusion, SHAP, importances."""

import pandas as pd
import streamlit as st

from src.chargement import ChargeurDonnees
from src.composants import aide, entete, kpis, panneau
from src.contexte import contexte

ctx = contexte()
t, graph = ctx.t, ctx.graph
libelles = ctx.libelles_variables()
entete(t("p.modele.surtitre"), t("p.modele.titre"), t("p.modele.intro"))

paquet = ChargeurDonnees.modele().paquet
meilleur = paquet["meilleur"]
m = paquet["metriques"][meilleur]
kpis([
    {"libelle": t("p.modele.retenu"), "valeur": meilleur, "texte": True, "icone": "🧠"},
    {"libelle": t("p.modele.donnees"), "valeur": t.nombre(paquet["n_app"]), "icone": "🎓",
     "detail": f"{t.nombre(paquet['positifs_app'])} {t('g.cessation').lower()}s · 2020-2021"},
    {"libelle": t("p.modele.test"), "valeur": t.nombre(paquet["n_test"]), "icone": "🧪",
     "detail": f"{t.nombre(paquet['positifs_test'])} {t('g.cessation').lower()}s · 2022"},
    {"libelle": t("p.modele.taux"), "valeur": t.pct(paquet["taux_test"], 2), "icone": "🚪"},
    {"libelle": "AUC-ROC", "valeur": t.nombre(m["AUC-ROC"], 3), "icone": "🎯"},
])

metriques = pd.DataFrame(paquet["metriques"]).T.drop(columns="seuil")
if t.langue == "en":
    metriques = metriques.rename(columns={"Précision": "Precision", "Rappel": "Recall"},
                                 index={"Régression logistique": "Logistic regression", "Forêt aléatoire": "Random forest"})
colonnes_max = [c for c in ["AUC-ROC", "AUC-PR", "Précision", "Precision", "F1"] if c in metriques.columns]
with panneau("comparaison"):
    st.markdown(f'<div class="titre-graphique">{t("p.modele.comparaison_t", modele=meilleur, v=t.nombre(m["AUC-PR"], 3))}</div>',
                unsafe_allow_html=True)
    st.dataframe(metriques.style.format("{:.3f}").highlight_max(axis=0, subset=colonnes_max,
                                                                 color="rgba(168,85,247,.35)"),
                 width="stretch")

g, d = st.columns([1.2, 1], gap="medium")
with g, panneau("roc"):
    graph.afficher(graph.courbes_roc(paquet["roc"], paquet["metriques"]), t("p.modele.roc_t"))
    aide(t("p.modele.roc_aide"))
with d, panneau("confusion"):
    graph.afficher(graph.matrice_confusion(paquet["confusion"][meilleur]),
                   t("p.modele.confusion_t", rappel=t.pct(m["Rappel"], 0)))
    aide(t("p.modele.confusion_aide"))

g2, d2, e2 = st.columns(3, gap="medium")
with g2, panneau("pr"):
    graph.afficher(graph.courbe_pr(paquet["pr"], paquet["taux_test"]), t("p.modele.pr_t"))
with d2, panneau("calibration"):
    graph.afficher(graph.calibration(paquet["calibration"]), t("p.modele.calibration_t"))
with e2, panneau("histo"):
    graph.afficher(graph.histogrammes_issue(paquet["histo_scores"]), t("p.modele.histo_t"))
aide(t("p.modele.trois_aide"))

if paquet.get("shap"):
    with panneau("shap"):
        premier = max(paquet["shap"]["moyenne_abs"], key=paquet["shap"]["moyenne_abs"].get)
        graph.afficher(graph.nuage_shap(paquet["shap"], libelles), t("p.modele.shap_t", var=libelles.get(premier, premier)))
        aide(t("p.modele.shap_aide"))

with panneau("importances"):
    imp = pd.Series(paquet["importances"]).head(12)
    graph.afficher(graph.sucettes([t.libelle("variable", v) for v in imp.index], imp.values,
                                  format_texte=lambda v: t.nombre(v, 3), couleur=graph.couleur(4)), t("p.modele.importances_t"))

with st.expander(t("p.modele.limites")):
    st.markdown("\n".join(f"- {t(f'p.modele.l{i}')}" for i in range(1, 4)))
    st.caption(t("p.modele.comparaison_aide"))


# ------------------------------------------------------------------ seuil interactif et courbe de gain
import numpy as _np  # noqa: E402
from sklearn.metrics import confusion_matrix as _cm  # noqa: E402

if "test_y" in paquet:
    y, p = _np.asarray(paquet["test_y"]), _np.asarray(paquet["test_p"])
    v1, v2 = st.columns([1, 1], gap="medium")
    with v1, panneau("gain"):
        graph.afficher(graph.gain(y, p), t("v.gain_t"))
    with v2, panneau("seuil"):
        part = st.slider(t("v.seuil_libelle"), 1, 50, 10, key="seuil_part", format="%d %%")
        seuil = float(_np.quantile(p, 1 - part / 100))
        pred = p >= seuil
        cm = _cm(y, pred)
        rappel = cm[1, 1] / max(cm[1].sum(), 1)
        precision = cm[1, 1] / max(cm[:, 1].sum(), 1)
        graph.afficher(graph.matrice_confusion(cm.tolist()),
                       t("v.seuil_t", part=part, rappel=t.pct(rappel, 0), precision=t.pct(precision, 0)))
