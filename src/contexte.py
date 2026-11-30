"""Objets partagés par les pages : langue, thème, filtres, graphiques, indicateurs."""

from __future__ import annotations

from dataclasses import dataclass

from src.filtres import FiltresGlobaux, Selection
from src.graphiques import FabriqueGraphiques
from src.i18n import Traducteur
from src.indicateurs import CalculateurKPI
from src.theme import GestionnaireTheme


@dataclass
class ContextePage:
    t: Traducteur
    theme: GestionnaireTheme
    filtres: FiltresGlobaux
    graph: FabriqueGraphiques
    calc: CalculateurKPI
    sel: Selection

    def libelles_variables(self) -> dict:
        return self.t.libelles("variable")


def contexte() -> ContextePage:
    t = Traducteur()
    theme = GestionnaireTheme()
    filtres = FiltresGlobaux(t)
    return ContextePage(t, theme, filtres, FabriqueGraphiques(theme, t), CalculateurKPI(), filtres.selection())
