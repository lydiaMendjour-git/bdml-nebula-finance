"""Composants visuels NEBULA : logo, bannière, en-têtes, cartes KPI, encadrés."""

from __future__ import annotations

import html

import numpy as np
import pandas as pd
import streamlit as st

from src import config
from src.i18n import Traducteur

LOGO_SVG = """
<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#C4B5FD"/><stop offset=".45" stop-color="#A855F7"/>
      <stop offset=".75" stop-color="#6366F1"/><stop offset="1" stop-color="#EC4899"/>
    </linearGradient>
    <radialGradient id="{c}"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#E9D5FF"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient>
  </defs>
  <circle cx="32" cy="32" r="27" fill="none" stroke="url(#{g})" stroke-width="2.2" stroke-dasharray="120 50" stroke-linecap="round"/>
  <ellipse cx="32" cy="32" rx="27" ry="10" fill="none" stroke="url(#{g})" stroke-width="1.6" opacity=".75" transform="rotate(-28 32 32)"/>
  <ellipse cx="32" cy="32" rx="27" ry="10" fill="none" stroke="url(#{g})" stroke-width="1.2" opacity=".45" transform="rotate(42 32 32)"/>
  <circle cx="32" cy="32" r="10" fill="url(#{c})"/>
  <circle cx="54" cy="20" r="3" fill="#EC4899"/>
</svg>"""


def logo(identifiant: str = "a") -> str:
    return LOGO_SVG.replace("{g}", f"g{identifiant}").replace("{c}", f"c{identifiant}")


def intro() -> None:
    """Écran d'ouverture, affiché une seule fois par visite."""
    if not st.session_state.get("_intro_vue"):
        st.session_state["_intro_vue"] = True
        st.markdown(f"""<div class="intro"><div class="bloc"><div class="nom">{config.NOM_APP}</div>
            <div class="s">{config.SOUS_NOM}</div></div></div>""", unsafe_allow_html=True)


def logo_sidebar() -> None:
    st.markdown(f"""<div class="logo">{logo("s")}<div><div class="nom">{config.NOM_APP}</div>
        <div class="slogan">{config.SOUS_NOM}</div></div></div>""", unsafe_allow_html=True)


def banniere(t: Traducteur, page: str, icone: str, nb_entreprises: int) -> None:
    """Bannière NEBULA en haut de chaque page."""
    st.markdown(f"""<div class="banniere">{logo("b")}
        <div class="marque"><div class="n">{config.NOM_APP}</div><div class="s">{config.SOUS_NOM}</div></div>
        <div class="sep"></div>
        <div class="ici"><span class="l">{t("banniere.ici")}</span><span class="p">{icone}&nbsp; {html.escape(page)}</span></div>
        <div class="droite"><span class="pilule">📅 {t("banniere.exercices", debut=config.ANNEE_MIN, fin=config.ANNEE_MAX)}</span>
        <span class="pilule">🏢 {t.nombre(nb_entreprises)} {t("banniere.entreprises")}</span>
        <span class="pilule source">🏛️ {t("banniere.source")}</span></div>
        </div>""", unsafe_allow_html=True)


def entete(surtitre: str, titre: str, sous_titre: str = "") -> None:
    st.markdown(f"""<div class="entete"><div class="surtitre">{html.escape(surtitre)}</div><h1>{html.escape(titre)}</h1>
        <div class="sous">{sous_titre}</div></div>""", unsafe_allow_html=True)


def titre_section(texte: str, icone: str = "✦", note: str = "") -> None:
    note_html = f'<span class="note">{html.escape(note)}</span>' if note else ""
    st.markdown(f'<div class="titre-section"><span class="ic">{icone}</span>{html.escape(texte)}{note_html}</div>',
                unsafe_allow_html=True)


def aide(texte: str) -> None:
    """Encadré « À lire ici » sous un graphique."""
    st.markdown(f'<div class="aide">💡 {texte}</div>', unsafe_allow_html=True)


def panneau(cle: str):
    """Conteneur en verre dépoli autour d'un graphique : ``with panneau("x"): ...``"""
    return st.container(key=f"panneau_{cle}")


def kpis(cartes: list[dict]) -> None:
    """Rangée de cartes KPI : {libelle, valeur, unite, icone, deltas=[(texte, sens)], detail}."""
    blocs = []
    for i, c in enumerate(cartes):
        deltas = "".join(f'<span class="delta {sens}">{html.escape(txt)}</span> '
                         for txt, sens in c.get("deltas", []) if txt)
        detail = f'<span class="detail">{html.escape(c["detail"])}</span>' if c.get("detail") else ""
        unite = f'<small>{html.escape(c["unite"])}</small>' if c.get("unite") else ""
        blocs.append(f"""<div class="kpi" style="animation-delay:{i * 0.07:.2f}s" title="{html.escape(c.get('aide', ''))}">
            <div class="haut"><span class="libelle">{html.escape(c["libelle"])}</span><span class="icone">{c.get("icone", "◆")}</span></div>
            <div class="valeur{' texte' if c.get('texte') else ''}">{html.escape(str(c["valeur"]))}{unite}</div>
            <div>{deltas}{detail}</div></div>""")
    st.markdown(f'<div class="grille-kpi">{"".join(blocs)}</div>', unsafe_allow_html=True)


def ecart(t: Traducteur, actuel: float, reference: float, libelle: str, *, points: bool = False,
          hausse_defavorable: bool = True, decimales: int = 1) -> tuple[str, str]:
    """Pastille d'écart : texte et sens (bon / mauvais / neutre)."""
    if actuel is None or reference is None or pd.isna(actuel) or pd.isna(reference):
        return "", "neutre"
    if points:
        valeur = (actuel - reference) * 100
        texte = f"{t.nombre(valeur, decimales, signe=True)} pt"
    else:
        if reference == 0:
            return "", "neutre"
        valeur = (actuel - reference) / abs(reference)
        texte = t.pct(valeur, decimales, signe=True)
    if abs(valeur) < 1e-9:
        return f"■ {texte} {libelle}", "neutre"
    sens = "mauvais" if (valeur > 0) == hausse_defavorable else "bon"
    return f"{'▲' if valeur > 0 else '▼'} {texte} {libelle}", sens


def badge(t: Traducteur, niveau: str) -> str:
    coul = config.COULEURS_NIVEAU.get(niveau, "#9A93B5")
    return (f'<span class="badge" style="color:{coul};background:{coul}22;border:1px solid {coul}66">'
            f'{html.escape(t.libelle("niveau", niveau))}</span>')


def voir_donnees(t: Traducteur, df: pd.DataFrame, nom_fichier: str) -> None:
    with st.expander(t("commun.voir_tableau")):
        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button(t("commun.telecharger"), df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                           file_name=f"{nom_fichier}.csv", mime="text/csv", key=f"dl_{nom_fichier}")


def aucune_donnee(t: Traducteur) -> None:
    st.info(t("commun.aucune_donnee"))
    st.stop()


def mediane(serie: pd.Series) -> float:
    serie = serie.dropna()
    return float(np.median(serie)) if len(serie) else float("nan")
