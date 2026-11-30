"""Page 6 — Fiche client : ratios d'une entreprise dans le temps, score et explication SHAP."""

import html

import pandas as pd
import streamlit as st

from src.chargement import ChargeurDonnees
from src.composants import aide, aucune_donnee, badge, entete, panneau, titre_section
from src.contexte import contexte

ctx = contexte()
t, graph = ctx.t, ctx.graph
libelles = ctx.libelles_variables()
entete(t("p.fiche.surtitre"), t("p.fiche.titre"), t("p.fiche.intro"))

ent, _ = ctx.filtres.donnees()
if ent.empty:
    aucune_donnee(t)
comptes = ChargeurDonnees.comptes()


@st.cache_data(show_spinner=False)
def medianes_secteur(section: str) -> pd.DataFrame:
    """Médiane annuelle des ratios clés des entreprises du même secteur."""
    toutes = ChargeurDonnees.entreprises()
    sirens = toutes.loc[toutes["section"] == section, "siren"]
    d = comptes[comptes["siren"].isin(sirens)]
    return d.groupby("annee")[VARIABLES].median()


VARIABLES = ["chiffre_d_affaires", "marge_ebe", "autonomie_financiere", "taux_d_endettement",
             "ratio_de_liquidite", "credit_clients_jours"]

# ------------------------------------------------------------------ choix de l'entreprise
candidats = ent.sort_values("score", ascending=False)
defaut = st.session_state.get("siren_fiche")
if defaut not in set(candidats["siren"]):
    defaut = candidats.dropna(subset=["nom"]).iloc[0]["siren"] if candidats["nom"].notna().any() else candidats.iloc[0]["siren"]
recherche = st.text_input(t("p.fiche.choisir"), value="")
if recherche:
    motif = recherche.strip().lower()
    candidats = candidats[candidats["siren"].str.contains(motif, regex=False)
                          | candidats["nom"].fillna("").str.lower().str.contains(motif, regex=False)]
options = list(candidats["siren"].head(300))
if defaut not in options:
    options = [defaut] + options
noms = dict(zip(ent["siren"], ent["nom"]))
siren = st.selectbox("SIREN", options, index=options.index(defaut),
                     format_func=lambda s: f"{s} · {noms.get(s) if isinstance(noms.get(s), str) else t('commun.anonyme')}")
st.session_state["siren_fiche"] = siren

fiche = ent[ent["siren"] == siren].iloc[0]
historique = comptes[comptes["siren"] == siren].sort_values("annee")
nom = fiche["nom"] if isinstance(fiche["nom"], str) else t("commun.anonyme")
dernier = historique.iloc[-1]

# ------------------------------------------------------------------ identité et score
c1, c2, c3 = st.columns([1.2, 1, 1.2], gap="medium")
with c1:
    statut = (t("p.fiche.cessee", date=pd.Timestamp(fiche["date_cessation"]).strftime("%d/%m/%Y"))
              if fiche["cessee"] and pd.notna(fiche["date_cessation"]) else t("p.fiche.active"))
    creation = pd.Timestamp(fiche["date_creation"]).strftime("%d/%m/%Y") if pd.notna(fiche["date_creation"]) else "–"
    lignes = [("SIREN", siren), (t("commun.secteur"), f"{fiche['naf']} · {t.libelle('section', fiche['section'])}"),
              (t("p.fiche.taille"), t.libelle("taille", fiche["taille"])),
              (t("commun.departement"), f"{fiche['dep']} · {fiche['region']}"),
              (t("p.fiche.creation"), creation), (t("p.fiche.statut"), statut)]
    infos = "".join(f'<div class="ligne-info"><span>{a}</span><span>{html.escape(str(b))}</span></div>' for a, b in lignes)
    st.markdown(f'<div class="carte-client"><div class="n">{html.escape(nom)}</div>'
                f'<div class="i">{badge(t, dernier["niveau"])}</div>{infos}</div>', unsafe_allow_html=True)
with c2, panneau("jauge"):
    precedent = historique.iloc[-2]["score"] if len(historique) > 1 else None
    graph.afficher(graph.jauge(float(dernier["score"]), precedent), t("p.fiche.score_t", annee=int(dernier["annee"])))
    st.caption(t("p.fiche.proba", p=t.pct(float(dernier["proba"]), 2)))
with c3, panneau("signaux"):
    titre_section(t("p.fiche.signaux_t"), "🚩")
    signaux = []
    if dernier["fonds_propres_negatifs"]:
        signaux.append(t("signal.fp"))
    if dernier["perte"]:
        signaux.append(t("signal.perte", v=t.euros(dernier["resultat_net"])))
    if pd.notna(dernier["evolution_ca"]) and dernier["evolution_ca"] <= -0.15:
        signaux.append(t("signal.ca", v=t.pct(abs(dernier["evolution_ca"]), 0)))
    if pd.notna(dernier["ratio_de_liquidite"]) and dernier["ratio_de_liquidite"] < 1:
        signaux.append(t("signal.liquidite", v=t.nombre(dernier["ratio_de_liquidite"], 2)))
    if pd.notna(dernier["taux_d_endettement"]) and dernier["taux_d_endettement"] > 200:
        signaux.append(t("signal.endettement", v=f"{t.nombre(dernier['taux_d_endettement'])} %"))
    if pd.notna(dernier["credit_clients_jours"]) and dernier["credit_clients_jours"] > 90:
        signaux.append(t("signal.delai", v=t.nombre(dernier["credit_clients_jours"])))
    st.markdown("\n".join(f"- {s}" for s in signaux) if signaux else t("p.fiche.aucun_signal"))
    if st.button(t("p.fiche.simuler"), width="stretch"):
        st.switch_page("vues/10_simulateur.py")

# ------------------------------------------------------------------ ratios vs secteur
with panneau("ratios"):
    secteur = medianes_secteur(str(fiche["section"]))
    graph.afficher(graph.comparaison_secteur(historique, secteur, VARIABLES, libelles, nom[:30],
                                             f"{t('commun.mediane')} {t.libelle('section', fiche['section'])}"),
                   t("p.fiche.ratios_t"))
    aide(t("p.fiche.ratios_aide"))

# ------------------------------------------------------------------ explication SHAP
matrice = ChargeurDonnees.matrice()
ligne = matrice[(matrice["siren"] == siren) & (matrice["annee"] == dernier["annee"])]
contrib = ChargeurDonnees.modele().contributions(ligne) if len(ligne) else None
g, d = st.columns(2, gap="medium")
with g, panneau("radar"):
    # Position de l'entreprise dans son secteur (centile 0-100, 100 = plus favorable)
    AXES = {"marge_ebe": 1, "autonomie_financiere": 1, "ratio_de_liquidite": 1, "taux_d_endettement": -1,
            "credit_clients_jours": -1, "evolution_ca": 1}
    meme_secteur = comptes[(comptes["annee"] == dernier["annee"])
                           & comptes["siren"].isin(ChargeurDonnees.entreprises().loc[
                               ChargeurDonnees.entreprises()["section"] == fiche["section"], "siren"])]
    centiles = {}
    for var, sens in AXES.items():
        serie = meme_secteur[var].dropna()
        valeur = dernier[var]
        rang = (serie < valeur).mean() * 100 if len(serie) and pd.notna(valeur) else 50
        centiles[libelles.get(var, var)] = rang if sens > 0 else 100 - rang
    profils = pd.DataFrame([centiles, {k: 50 for k in centiles}], index=[nom[:28], t("commun.mediane") + " " + t("commun.secteur").lower()])
    graph.afficher(graph.radar(profils, list(centiles)), t("p.fiche.radar_t"))
    aide(t("p.fiche.radar_aide"))
with d, panneau("shap"):
    if contrib is not None:
        # Les contributions SHAP sont en log-cotes : on les répartit au prorata pour lire l'écart en points de score.
        base = 50.0
        ecart = float(dernier["score"]) - base
        poids = contrib / contrib.sum() if abs(contrib.sum()) > 1e-9 else contrib * 0
        graph.afficher(graph.cascade(poids * ecart, base, float(dernier["score"]), libelles), t("p.fiche.shap_t"))
        aide(t("p.fiche.shap_aide"))


# ------------------------------------------------------------------ historique du score
with panneau("historique_score"):
    toutes_ent = ChargeurDonnees.entreprises()
    meme = comptes[comptes["siren"].isin(toutes_ent.loc[toutes_ent["section"] == fiche["section"], "siren"])]
    historique_score = pd.DataFrame({
        nom[:28]: historique.set_index("annee")["score"],
        t("commun.moyenne") + " " + t("commun.secteur").lower(): meme.groupby("annee")["score"].mean(),
        t("commun.france"): comptes.groupby("annee")["score"].mean(),
    })
    graph.afficher(graph.lignes(historique_score, ".1f", t("commun.score")), t("v.fiche_historique_t"))
