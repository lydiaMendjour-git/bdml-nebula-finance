"""Thème NEBULA sombre (violet néon) et sa variante claire (violet pâle).

:class:`GestionnaireTheme` injecte la feuille de style, aligne le thème natif
de Streamlit (widgets, tableaux) et fournit le gabarit Plotly correspondant.
"""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from src import config

PALETTES = {
    "sombre": {
        "fond": "#0B0B12", "surface": "#15121F", "texte": "#E9E6F5", "texte2": "#B9B2D3", "discret": "#9A93B5",
        "grille": "rgba(168,85,247,0.12)", "accent": "#A855F7", "survol": "#1C1630",
        # Séries catégorielles (ordre fixe, lisibles par les daltoniens sur fond sombre)
        "series": ["#A855F7", "#22D3EE", "#EC4899", "#F59E0B", "#818CF8", "#2DD4BF", "#F0ABFC", "#94A3B8"],
        "sequentielle": ["#1B1036", "#3B1D6E", "#6D28D9", "#A855F7", "#EC4899", "#F9A8D4", "#FDF2F8"],
        "divergente": ["#22C55E", "#1E3A2E", "#2A2540", "#5B1E3A", "#EF4444"],
        "style_carte": "carto-darkmatter",
    },
    "clair": {
        "fond": "#F7F4FE", "surface": "#FFFFFF", "texte": "#1E1533", "texte2": "#4B4366", "discret": "#6E6788",
        "grille": "rgba(124,58,237,0.12)", "accent": "#7C3AED", "survol": "#FFFFFF",
        "series": ["#7C3AED", "#0891B2", "#DB2777", "#D97706", "#4F46E5", "#0D9488", "#C026D3", "#64748B"],
        "sequentielle": ["#FAF5FF", "#E9D5FF", "#C4B5FD", "#A78BFA", "#7C3AED", "#BE185D", "#500724"],
        "divergente": ["#15803D", "#BBF7D0", "#F1EEF9", "#FECACA", "#B91C1C"],
        "style_carte": "carto-positron",
    },
}
POLICE = "Inter, 'Segoe UI', sans-serif"


class GestionnaireTheme:
    """Thème courant : bascule dans la barre latérale, mémorisée en session."""

    CLE = "theme_sombre"

    def __init__(self) -> None:
        st.session_state.setdefault(self.CLE, True)  # NEBULA s'ouvre en mode sombre

    @property
    def sombre(self) -> bool:
        return bool(st.session_state.get(self.CLE, True))

    @property
    def nom(self) -> str:
        return "sombre" if self.sombre else "clair"

    @property
    def p(self) -> dict:
        return PALETTES[self.nom]

    def synchroniser_streamlit(self) -> None:
        """Aligne le thème natif de Streamlit ; une nouvelle exécution l'applique aussitôt."""
        p = self.p
        options = {
            "theme.base": "dark" if self.sombre else "light",
            "theme.primaryColor": "#A855F7" if self.sombre else "#7C3AED",
            "theme.backgroundColor": p["fond"],
            "theme.secondaryBackgroundColor": "#15121F" if self.sombre else "#EFE9FD",
            "theme.textColor": p["texte"],
            "theme.borderColor": "#2E2545" if self.sombre else "#DDD3F7",
            "theme.dataframeHeaderBackgroundColor": "#1C1630" if self.sombre else "#EEE7FD",
        }
        modifie = False
        try:
            from streamlit import config as st_config

            for cle, valeur in options.items():
                try:
                    if st_config.get_option(cle) != valeur:
                        st_config.set_option(cle, valeur)
                        modifie = True
                except Exception:  # option absente selon la version
                    continue
        except Exception:  # pragma: no cover
            return
        if modifie:
            st.rerun()

    def appliquer(self) -> None:
        css = config.FICHIER_CSS.read_text(encoding="utf-8")
        if not self.sombre:
            css += (config.FICHIER_CSS.parent / "style_clair.css").read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
        pio.templates["nebula"] = self.gabarit()
        pio.templates.default = "nebula"

    def gabarit(self) -> go.layout.Template:
        p = self.p
        axe = dict(gridcolor=p["grille"], zerolinecolor=p["grille"], linecolor=p["grille"],
                   tickfont=dict(color=p["discret"], size=12), title=dict(font=dict(color=p["texte2"], size=12)))
        return go.layout.Template(layout=dict(
            font=dict(family=POLICE, color=p["texte"], size=13), paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)", colorway=p["series"], separators=", ",
            xaxis=axe, yaxis=axe, margin=dict(l=10, r=20, t=40, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, bgcolor="rgba(0,0,0,0)",
                        font=dict(color=p["texte2"])),
            hoverlabel=dict(bgcolor=p["survol"], bordercolor=p["accent"], font=dict(family=POLICE, color=p["texte"])),
            geo=dict(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=False, showland=False),
        ))
