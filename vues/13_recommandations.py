"""Page 13 — Constats chiffrés, implications et recommandations priorisées."""

import html

import pandas as pd
import streamlit as st

from src.chargement import ChargeurDonnees
from src.composants import aucune_donnee, entete, panneau, titre_section
from src.contexte import contexte
from src.filtres import TOUS
from src.insights import GenerateurInsights

ctx = contexte()
t, sel = ctx.t, ctx.sel
entete(t("p.reco.surtitre"), t("p.reco.titre"), t("p.reco.intro"))
ctx.filtres.barre_page("recommandations")

ent, comptes = ctx.filtres.donnees()
if comptes.empty:
    aucune_donnee(t)
generateur = GenerateurInsights(t)
constats = generateur.constats(ent, comptes, ChargeurDonnees.comptes(), ChargeurDonnees.modele().paquet,
                               ChargeurDonnees.noms_departements(), sel.annee_fin, sel.departement != TOUS)
priorites = {"haute": t("p.reco.haute"), "moyenne": t("p.reco.moyenne"), "normale": t("p.reco.suivre")}

titre_section(f"{t('p.reco.constats')} · {ctx.filtres.libelle_territoire()} · {ctx.filtres.libelle_periode()}", "🔎")
colonnes = st.columns(2, gap="medium")
for i, c in enumerate(constats):
    with colonnes[i % 2]:
        st.markdown(f'<div class="constat {c.priorite}"><div class="t">{html.escape(c.titre)}</div>'
                    f'<div class="d">{html.escape(c.preuve)}</div></div>', unsafe_allow_html=True)

# Taux de cessation à 24 mois selon chaque signal d'alerte (exercices observables)
observables = comptes[comptes["annee"] <= 2022]
signaux = {
    t("p.reco.s_fp"): observables["fonds_propres_negatifs"],
    t("p.reco.s_perte"): observables["perte"],
    t("p.reco.s_liquidite"): observables["ratio_de_liquidite"] < 1,
    t("p.reco.s_endettement"): observables["taux_d_endettement"] > 200,
    t("p.reco.s_ca"): observables["evolution_ca"] <= -0.3,
    t("p.reco.s_delai"): observables["credit_clients_jours"] > 90,
}
if len(observables) > 100:
    base = observables["cessation_24m"].mean() * 100
    lignes = pd.DataFrame([{"signal": s, "taux": observables.loc[m.fillna(False).astype(bool), "cessation_24m"].mean() * 100,
                            "volume": int(m.fillna(False).astype(bool).sum())} for s, m in signaux.items()]).dropna()
    lignes = lignes.sort_values("taux", ascending=False)
    g, d = st.columns(2, gap="medium")
    with g, panneau("signaux"):
        ctx.graph.afficher(ctx.graph.sucettes(lignes["signal"], lignes["taux"], format_texte=lambda v: f"{t.nombre(v, 1)} %",
                                              reference=base, libelle_reference=t("commun.moyenne"), couleur="#EF4444"),
                           t("p.reco.signaux_t", signal=lignes.iloc[0]["signal"], v=t.nombre(lignes.iloc[0]["taux"], 1)))
    with d, panneau("impact"):
        lignes["niveau"] = ["critique" if v >= 2 * base else "eleve" if v >= 1.4 * base else "modere" for v in lignes["taux"]]
        fig = ctx.graph.bulles(lignes.assign(taille=lignes["volume"] * 400), "volume", "taux", "taille",
                               t("p.reco.volume"), t("kpi.cessation") + " (%)")
        fig.update_traces(mode="markers+text", textposition="top center", selector=dict(type="scatter"))
        for trace in fig.data:
            trace.text = list(lignes.loc[lignes["niveau"].map(lambda n: t.libelle("niveau", n)) == trace.name, "signal"])
        ctx.graph.afficher(fig, t("p.reco.impact_t"))

titre_section(t("p.reco.implications"), "🧭")
st.markdown("\n".join(f"- {x}" for x in generateur.implications()))

titre_section(t("p.reco.actions"), "💡")
ICONES = {"haute": "🔴", "moyenne": "🟠", "normale": "🟢"}
for rang, r in enumerate(generateur.recommandations(), start=1):
    st.markdown(f"""<div class="reco"><div class="ic">{ICONES[r.priorite]}</div><div>
        <div class="t">{rang}. {html.escape(r.titre)} <span class="badge" style="margin-left:6px;border:1px solid #A855F766">
        {t("commun.priorite")} · {priorites[r.priorite]}</span></div>
        <div class="d"><b>{t("p.reco.levier")} :</b> {html.escape(r.levier)}<br><b>{t("p.reco.suivi")} :</b> {html.escape(r.indicateur)}</div>
        </div></div>""", unsafe_allow_html=True)

export = pd.DataFrame([{"priorite": priorites[c.priorite], "constat": c.titre, "preuve": c.preuve} for c in constats])
st.download_button(t("p.reco.export"), export.to_csv(index=False, sep=";").encode("utf-8-sig"),
                   file_name="constats.csv", mime="text/csv")


# ------------------------------------------------------------------ preuves complémentaires
v1, v2 = st.columns(2, gap="medium")
dernier_r = comptes.sort_values("annee").drop_duplicates("siren", keep="last")
with v1, panneau("reco_liquidite"):
    echant_r = dernier_r.sample(min(len(dernier_r), 30_000), random_state=5)
    graph_r = ctx.graph
    graph_r.afficher(graph_r.violons(echant_r.assign(liq=echant_r["ratio_de_liquidite"].clip(upper=800)), "liq",
                                     t.libelle("variable", "ratio_de_liquidite")), t("v.reco_liquidite_t"))
with v2, panneau("reco_autonomie"):
    graph_r.afficher(graph_r.boites_par_niveau(echant_r.assign(autonomie_financiere=echant_r["autonomie_financiere"].clip(-100, 100)),
                                               "autonomie_financiere",
                                               t.libelle("variable", "autonomie_financiere")), t("v.reco_autonomie_t"))


# ------------------------------------------------------------------ volume des signaux
if len(observables) > 100:
    with panneau("reco_volumes"):
        graph_r.afficher(graph_r.sucettes(lignes.sort_values("volume", ascending=False)["signal"],
                                          lignes.sort_values("volume", ascending=False)["volume"],
                                          format_texte=lambda v: t.nombre(v), couleur=graph_r.couleur(1)),
                         t("v.reco_volumes_t"))
