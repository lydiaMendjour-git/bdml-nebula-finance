"""Filtres globaux de la barre latérale, conservés d'une page à l'autre.

Les valeurs sont mémorisées dans des clés « f_* » indépendantes des widgets ;
chaque widget a une clé propre à la langue (« w_*_fr » / « w_*_en ») car ses
libellés changent avec la langue : il est alors recréé à partir des valeurs
mémorisées, sans perte de la sélection.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src import config
from src.chargement import ChargeurDonnees
from src.i18n import Traducteur

TOUS = "__tous__"


@dataclass(frozen=True)
class Selection:
    annee_debut: int
    annee_fin: int
    region: str
    departement: str
    sections: tuple[str, ...]
    tailles: tuple[str, ...]
    niveaux: tuple[str, ...]

    @property
    def annees(self) -> list[int]:
        return list(range(self.annee_debut, self.annee_fin + 1))

    @property
    def territorial(self) -> bool:
        return self.region != TOUS or self.departement != TOUS


@st.cache_resource(show_spinner=False, max_entries=12)
def _filtrer(sel: Selection, avec_territoire: bool = True, avec_niveaux: bool = True):
    """Entreprises et comptes correspondant à la sélection (lecture seule)."""
    ent = ChargeurDonnees.entreprises()
    masque = pd.Series(True, index=ent.index)
    if avec_territoire:
        if sel.departement != TOUS:
            masque &= ent["dep"] == sel.departement
        elif sel.region != TOUS:
            masque &= ent["region"] == sel.region
    if sel.sections:
        masque &= ent["section"].isin(sel.sections)
    if sel.tailles:
        masque &= ent["taille"].isin(sel.tailles)
    if avec_niveaux and sel.niveaux:
        masque &= ent["niveau"].isin(sel.niveaux)
    ent_f = ent[masque]
    comptes = ChargeurDonnees.comptes()
    comptes_f = comptes[comptes["annee"].between(sel.annee_debut, sel.annee_fin)
                        & comptes["siren"].isin(ent_f["siren"])]
    return ent_f, comptes_f


class FiltresGlobaux:
    DEFAUTS = {"annees": (config.ANNEE_MIN, config.ANNEE_MAX), "region": TOUS, "dep": TOUS,
               "sections": [], "tailles": [], "niveaux": []}

    def __init__(self, t: Traducteur) -> None:
        self.t = t

    def _cle(self, nom: str) -> str:
        return f"w_{nom}_{self.t.langue}"

    def _synchroniser(self, nom: str) -> None:
        st.session_state[f"f_{nom}"] = st.session_state[self._cle(nom)]
        if nom == "region":
            st.session_state["f_dep"] = TOUS
            st.session_state[self._cle("dep")] = TOUS

    def _reinitialiser(self) -> None:
        for nom, valeur in self.DEFAUTS.items():
            st.session_state[f"f_{nom}"] = valeur
            st.session_state[self._cle(nom)] = valeur

    def afficher(self) -> None:
        t, etat = self.t, st.session_state
        for nom, valeur in self.DEFAUTS.items():
            etat.setdefault(f"f_{nom}", valeur)
        region = etat["f_region"]
        deps = (config.REGIONS_DEPARTEMENTS[region] if region != TOUS
                else sorted(config.DEPARTEMENT_VERS_REGION))
        if etat["f_dep"] not in [TOUS] + deps:
            etat["f_dep"] = TOUS
        for nom in self.DEFAUTS:
            etat[self._cle(nom)] = etat[f"f_{nom}"]

        def opt(nom: str) -> dict:
            return {"key": self._cle(nom), "on_change": self._synchroniser, "args": (nom,)}

        noms_deps = ChargeurDonnees.noms_departements()
        st.markdown(f'<div class="titre-nav">{t("barre.filtres")}</div>', unsafe_allow_html=True)
        st.slider(t("filtre.annees"), config.ANNEE_MIN, config.ANNEE_MAX, **opt("annees"))
        st.selectbox(t("filtre.region"), [TOUS] + sorted(config.REGIONS_DEPARTEMENTS),
                     format_func=lambda r: t("filtre.toutes") if r == TOUS else r, **opt("region"))
        st.selectbox(t("filtre.departement"), [TOUS] + deps,
                     format_func=lambda d: t("filtre.tous") if d == TOUS else f"{d} · {noms_deps.get(d, d)}",
                     **opt("dep"))
        st.multiselect(t("filtre.secteurs"), list(config.SECTIONS_NAF), placeholder=t("filtre.tous"),
                       format_func=lambda s: f"{s} · {t.libelle('section', s)}", **opt("sections"))
        st.multiselect(t("filtre.tailles"), config.CLASSES_EFFECTIF, placeholder=t("filtre.toutes"),
                       format_func=lambda x: t.libelle("taille", x), **opt("tailles"))
        st.multiselect(t("filtre.niveaux"), config.NIVEAUX, placeholder=t("filtre.tous"),
                       format_func=lambda n: t.libelle("niveau", n), **opt("niveaux"))
        st.button(t("barre.reinitialiser"), on_click=self._reinitialiser, width="stretch", type="secondary")

    def _synchroniser_page(self, nom: str, cle: str) -> None:
        valeur = st.session_state[cle]
        if nom == "annees" and not (isinstance(valeur, (tuple, list)) and len(valeur) == 2):
            return  # une période doit avoir un début et une fin
        st.session_state[f"f_{nom}"] = valeur
        if nom == "region":
            st.session_state["f_dep"] = TOUS

    def barre_page(self, page: str) -> None:
        """Barre de segments en haut de page (style tableau de bord), liée aux filtres globaux."""
        t, etat = self.t, st.session_state
        for nom, valeur in self.DEFAUTS.items():
            etat.setdefault(f"f_{nom}", valeur)

        def opt(nom: str) -> dict:
            cle = f"pg_{page}_{nom}_{t.langue}"
            etat[cle] = etat[f"f_{nom}"]
            return {"key": cle, "on_change": self._synchroniser_page, "args": (nom, cle), "label_visibility": "collapsed"}

        with st.container(key=f"slicers_{page}"):
            c1, c2, c3, c4 = st.columns([1.1, 1, 1.4, 1.5], gap="small")
            with c1:
                st.select_slider(t("filtre.annees"), options=config.ANNEES, **opt("annees"))
            with c2:
                st.selectbox(t("filtre.region"), [TOUS] + sorted(config.REGIONS_DEPARTEMENTS),
                             format_func=lambda r: f"📍 {t('filtre.toutes')}" if r == TOUS else f"📍 {r}", **opt("region"))
            with c3:
                st.multiselect(t("filtre.secteurs"), list(config.SECTIONS_NAF), placeholder=f"🏭 {t('filtre.secteurs')}",
                               format_func=lambda s: t.libelle("section", s), **opt("sections"))
            with c4:
                st.pills(t("filtre.niveaux"), config.NIVEAUX, selection_mode="multi",
                         format_func=lambda n: t.libelle("niveau", n), **opt("niveaux"))

    @staticmethod
    def selection() -> Selection:
        e = st.session_state
        periode = e.get("f_annees")
        if not (isinstance(periode, (tuple, list)) and len(periode) == 2):
            periode = (config.ANNEE_MIN, config.ANNEE_MAX)
        debut, fin = periode
        return Selection(int(debut), int(fin), e.get("f_region", TOUS), e.get("f_dep", TOUS),
                         tuple(e.get("f_sections") or []), tuple(e.get("f_tailles") or []),
                         tuple(e.get("f_niveaux") or []))

    @staticmethod
    def donnees(avec_territoire: bool = True, avec_niveaux: bool = True):
        return _filtrer(FiltresGlobaux.selection(), avec_territoire, avec_niveaux)

    def libelle_territoire(self) -> str:
        sel = self.selection()
        if sel.departement != TOUS:
            return f"{ChargeurDonnees.noms_departements().get(sel.departement, sel.departement)} ({sel.departement})"
        if sel.region != TOUS:
            return sel.region
        return self.t("territoire.france")

    def libelle_periode(self) -> str:
        sel = self.selection()
        return str(sel.annee_fin) if sel.annee_debut == sel.annee_fin else f"{sel.annee_debut}–{sel.annee_fin}"
