"""Page 10 — Simulateur what-if : modifier les ratios d'une entreprise et recalculer son risque."""

import numpy as np
import pandas as pd
import streamlit as st

from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, badge, entete, panneau, titre_section
from src.contexte import contexte
from src.modele import niveau_depuis_score, score_depuis_proba

ctx = contexte()
t, graph = ctx.t, ctx.graph
entete(t("p.simulateur.surtitre"), t("p.simulateur.titre"), t("p.simulateur.intro"))

ent, _ = ctx.filtres.donnees()
if ent.empty:
    aucune_donnee(t)
modele = ChargeurDonnees.modele()
matrice = ChargeurDonnees.matrice()

candidats = ent.sort_values("score", ascending=False).head(400)
options = list(candidats["siren"])
defaut = st.session_state.get("siren_fiche")
if defaut not in options:
    options = ([defaut] if defaut in set(ent["siren"]) else []) + options
noms = dict(zip(ent["siren"], ent["nom"]))
siren = st.selectbox(t("p.simulateur.depart"), options,
                     format_func=lambda s: f"{s} · {noms.get(s) if isinstance(noms.get(s), str) else t('commun.anonyme')}")
lignes = matrice[matrice["siren"] == siren].sort_values("annee")
base = lignes.iloc[[-1]].copy()

# (variable, minimum, maximum, pas) des curseurs
CURSEURS = [("marge_ebe", -60.0, 60.0, 0.5), ("autonomie_financiere", -100.0, 100.0, 1.0),
            ("taux_d_endettement", 0.0, 800.0, 5.0), ("ratio_de_liquidite", 0.0, 10.0, 0.05),
            ("credit_clients_jours", 0.0, 250.0, 1.0), ("evolution_ca", -1.0, 2.0, 0.01)]
cle_reinit = f"sim_{siren}"

g, d = st.columns([1, 1.3], gap="medium")
with g, panneau("reglages"):
    titre_section(t("p.simulateur.reglages"), "🎚️")
    if st.button(t("p.simulateur.reinit"), type="secondary"):
        for var, *_ in CURSEURS:
            st.session_state.pop(f"{cle_reinit}_{var}", None)
    simule = base.copy()
    for var, mini, maxi, pas in CURSEURS:
        actuelle = base[var].iloc[0]
        valeur_defaut = float(np.clip(actuelle if pd.notna(actuelle) else (mini + maxi) / 2, mini, maxi))
        choisie = st.slider(t.libelle("variable", var), mini, maxi, valeur_defaut, pas, key=f"{cle_reinit}_{var}")
        # Un curseur laissé sur sa position de départ conserve la valeur réelle (même hors bornes).
        simule[var] = actuelle if abs(choisie - valeur_defaut) < pas / 2 else choisie

taux = modele.paquet["taux_moyen"]
p_avant, p_apres = modele.probabilite(base)[0], modele.probabilite(simule)[0]
s_avant, s_apres = score_depuis_proba(p_avant, taux), score_depuis_proba(p_apres, taux)

with d, panneau("resultat"):
    c1, c2 = st.columns(2)
    with c1:
        graph.afficher(graph.jauge(float(s_avant)), t("p.simulateur.avant"))
        st.markdown(f"{badge(t, niveau_depuis_score(s_avant))} · P = {t.pct(p_avant, 2)}", unsafe_allow_html=True)
    with c2:
        graph.afficher(graph.jauge(float(s_apres), float(s_avant)), t("p.simulateur.apres"))
        st.markdown(f"{badge(t, niveau_depuis_score(s_apres))} · P = {t.pct(p_apres, 2)}", unsafe_allow_html=True)
    delta = s_apres - s_avant
    if abs(delta) >= 0.05:
        cle = "p.simulateur.verdict_baisse" if delta < 0 else "p.simulateur.verdict_hausse"
        st.info(t(cle, d=t.nombre(abs(delta), 1), niveau=t.libelle("niveau", niveau_depuis_score(s_apres))))

with panneau("effets"):
    effets = {}
    for var, *_ in CURSEURS:
        un = base.copy()
        un[var] = simule[var].iloc[0]
        effets[t.libelle("variable", var)] = score_depuis_proba(modele.probabilite(un)[0], taux) - s_avant
    effets = pd.Series(effets).sort_values()
    couleurs = ["#22C55E" if v < 0 else "#EF4444" for v in effets]
    graph.afficher(graph.barres_h(effets.index, effets.values, couleurs=couleurs,
                                  format_texte=lambda v: t.nombre(v, 1, signe=True)), t("p.simulateur.effet"))
    aide(t("p.simulateur.effet_aide"))


# ------------------------------------------------------------------ position dans la distribution
from src.chargement import ChargeurDonnees as _CD  # noqa: E402

with panneau("sim_histo"):
    scores = _CD.comptes()
    scores = scores[scores["annee"] == int(base["annee"].iloc[0])]["score"]
    fig = graph.histogramme(scores, t("commun.score"), nb=30)
    fig.add_vline(x=float(s_avant), line_color="#EF4444", line_width=3, annotation_text=t("p.simulateur.avant"),
                  annotation_font_color="#EF4444")
    fig.add_vline(x=float(s_apres), line_color="#22C55E", line_width=3, line_dash="dot",
                  annotation_text=t("p.simulateur.apres"), annotation_position="bottom right",
                  annotation_font_color="#22C55E")
    graph.afficher(fig, t("v.sim_histo_t"))


# ------------------------------------------------------------------ probabilités avant / après
w1, w2 = st.columns(2, gap="medium")
with w1, panneau("sim_p_avant"):
    graph.afficher(graph.jauge_simple(float(p_avant) * 100, 100, t("v.sim_p_t") + " · " + t("p.simulateur.avant"), " %",
                                      couleur="#EF4444"))
with w2, panneau("sim_p_apres"):
    graph.afficher(graph.jauge_simple(float(p_apres) * 100, 100, t("v.sim_p_t") + " · " + t("p.simulateur.apres"), " %",
                                      couleur="#22C55E"))
