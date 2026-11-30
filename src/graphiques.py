"""Fabrique des graphiques Plotly aux couleurs NEBULA (thème sombre ou clair).

Règles communes : le titre (affiché au-dessus, en HTML) énonce le message
clé ; un seul axe de valeurs par graphique ; couleurs catégorielles en ordre
fixe ; échelle séquentielle à une teinte pour les quantités ; couleurs de
risque réservées aux niveaux de risque.
"""

from __future__ import annotations

import html

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src import config
from src.i18n import Traducteur
from src.theme import GestionnaireTheme

CONFIG = {"displayModeBar": False}


class FabriqueGraphiques:
    def __init__(self, theme: GestionnaireTheme, t: Traducteur) -> None:
        self.theme, self.t, self.p = theme, t, theme.p

    # ------------------------------------------------------------------ outils
    def afficher(self, fig: go.Figure, titre: str = "", **options) -> None:
        if titre:
            st.markdown(f'<div class="titre-graphique">{html.escape(titre)}</div>', unsafe_allow_html=True)
        options.setdefault("width", "stretch")
        options.setdefault("config", CONFIG)
        options.setdefault("theme", None)  # fond transparent : le graphique se fond dans le panneau
        return st.plotly_chart(fig, **options)

    def _fig(self, fig: go.Figure, hauteur: int = 360, legende: bool = True, haut: int | None = None) -> go.Figure:
        fig.update_layout(template="nebula", height=hauteur, showlegend=legende,
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          separators=", " if self.t.langue == "fr" else ".,",
                          margin=dict(l=10, r=24, t=haut if haut is not None else (36 if legende else 14), b=10))
        fig.update_xaxes(automargin=True)
        fig.update_yaxes(automargin=True)
        return fig

    def couleur(self, i: int) -> str:
        return self.p["series"][i % len(self.p["series"])]

    # ------------------------------------------------------------------ barres
    def barres_h(self, etiquettes, valeurs, *, format_texte=None, couleurs=None, reference=None,
                 libelle_reference: str = "", hauteur: int | None = None, titre_axe: str = "") -> go.Figure:
        valeurs = np.asarray(valeurs, dtype=float)
        fig = go.Figure(go.Bar(
            x=valeurs, y=list(etiquettes), orientation="h", marker_color=couleurs or self.couleur(0),
            marker_cornerradius=5, text=[format_texte(v) for v in valeurs] if format_texte else None,
            textposition="outside", textfont_color=self.p["texte2"], cliponaxis=False,
            hovertemplate="%{y} : %{x:,.2f}<extra></extra>"))
        if reference is not None and not pd.isna(reference):
            fig.add_vline(x=reference, line_dash="dot", line_color=self.p["discret"],
                          annotation_text=libelle_reference, annotation_position="top",
                          annotation_font_color=self.p["texte2"])
        fig.update_yaxes(autorange="reversed", showgrid=False, type="category")
        fig.update_xaxes(title=titre_axe)
        if format_texte and len(valeurs) and np.nanmin(valeurs) >= 0:
            fig.update_xaxes(range=[0, np.nanmax(valeurs) * 1.2 or 1])
        return self._fig(fig, hauteur or max(260, 30 * len(valeurs) + 80), legende=False)

    def barres_niveaux(self, comptes: pd.Series) -> go.Figure:
        """Répartition des entreprises par niveau de risque (couleurs de risque)."""
        comptes = comptes.reindex(config.NIVEAUX).fillna(0)
        total = comptes.sum() or 1
        return self.barres_h([self.t.libelle("niveau", n) for n in comptes.index], comptes.values,
                             format_texte=lambda v: f"{self.t.nombre(v)} ({self.t.pct(v / total, 0)})",
                             couleurs=[config.COULEURS_NIVEAU[n] for n in comptes.index], hauteur=250)

    # ------------------------------------------------------------------ séries
    def petits_multiples(self, df: pd.DataFrame, colonnes: dict[str, tuple[str, str]], colonnes_grille: int = 3,
                         hauteur_ligne: int = 230) -> go.Figure:
        """Une petite courbe par indicateur (chacune son axe et sa couleur), aire en dégradé."""
        n = len(colonnes)
        lignes = int(np.ceil(n / colonnes_grille))
        fig = make_subplots(rows=lignes, cols=colonnes_grille, subplot_titles=[v[0] for v in colonnes.values()],
                            vertical_spacing=0.26 if lignes > 1 else 0.1, horizontal_spacing=0.07)
        for i, (col, (_, fmt)) in enumerate(colonnes.items()):
            r, c = i // colonnes_grille + 1, i % colonnes_grille + 1
            serie = df[col].astype(float)
            couleur = self.couleur(i)
            fig.add_trace(go.Scatter(
                x=df.index, y=serie, mode="lines+markers", fill="tozeroy", line=dict(width=2.5, color=couleur, shape="spline"),
                fillcolor=self._transparent(couleur, 0.18), marker=dict(size=7, color=couleur),
                text=[self._fmt(v, fmt) for v in serie], hovertemplate="%{x} : %{text}<extra></extra>", showlegend=False),
                row=r, col=c)
            # Annotation de la dernière valeur
            fig.add_annotation(x=df.index[-1], y=serie.iloc[-1], text=f"<b>{self._fmt(serie.iloc[-1], fmt)}</b>",
                               showarrow=False, yshift=14, font=dict(size=12, color=couleur), row=r, col=c)
            bas, haut = float(np.nanmin(serie)), float(np.nanmax(serie))
            ecart = (haut - bas) or abs(haut) or 1
            fig.update_yaxes(range=[min(0, bas - ecart * 0.15) if bas >= 0 else bas - ecart * 0.25, haut + ecart * 0.35],
                             row=r, col=c, showticklabels=False)
            fig.update_xaxes(dtick=1, row=r, col=c)
        for a in fig.layout.annotations[:n]:
            a.font = dict(size=13, color=self.p["texte"])
            a.yshift = 6
        return self._fig(fig, hauteur_ligne * lignes + 50, legende=False, haut=40)

    @staticmethod
    def _transparent(couleur: str, alpha: float) -> str:
        couleur = couleur.lstrip("#")
        r, g, b = (int(couleur[k:k + 2], 16) for k in (0, 2, 4))
        return f"rgba({r},{g},{b},{alpha})"

    def _fmt(self, v: float, fmt: str) -> str:
        if pd.isna(v):
            return "–"
        if fmt == "pct":
            return self.t.pct(v, 1)
        if fmt == "euros":
            return self.t.euros(v)
        return self.t.nombre(v, 1)

    def lignes(self, df: pd.DataFrame, format_valeur: str = ".1f", titre_axe: str = "",
               couleurs: list[str] | None = None) -> go.Figure:
        fig = go.Figure()
        for i, col in enumerate(df.columns):
            fig.add_trace(go.Scatter(
                x=df.index, y=df[col], name=str(col), mode="lines+markers",
                line=dict(width=2.5, color=(couleurs or self.p["series"])[i % 8]), marker=dict(size=8),
                hovertemplate="%{x} · %{y:" + format_valeur + "}<extra>" + str(col) + "</extra>"))
        fig.update_xaxes(dtick=1)
        fig.update_yaxes(title=titre_axe)
        fig.update_layout(hovermode="x unified")
        return self._fig(fig, 340)

    def parts_niveaux(self, comptes: pd.DataFrame) -> go.Figure:
        """Part de chaque niveau de risque par année (barres empilées à 100 %)."""
        parts = comptes.groupby("annee")["niveau"].value_counts(normalize=True).unstack().reindex(columns=config.NIVEAUX).fillna(0)
        fig = go.Figure()
        for n in config.NIVEAUX:
            fig.add_trace(go.Bar(x=[str(a) for a in parts.index], y=parts[n] * 100, name=self.t.libelle("niveau", n),
                                 marker_color=config.COULEURS_NIVEAU[n], marker_line_color=self.p["fond"], marker_line_width=2,
                                 text=[f"{v * 100:.0f} %" if v >= 0.04 else "" for v in parts[n]], textposition="inside",
                                 insidetextfont=dict(color="#FFFFFF"),
                                 hovertemplate="%{x} · %{y:.1f} %<extra>" + self.t.libelle("niveau", n) + "</extra>"))
        fig.update_layout(barmode="stack")
        fig.update_yaxes(range=[0, 100], ticksuffix=" %")
        return self._fig(fig, 360)

    def distribution_scores(self, scores: pd.Series, annees: pd.Series) -> go.Figure:
        fig = go.Figure()
        for i, a in enumerate(sorted(annees.unique())):
            fig.add_trace(go.Violin(x=[str(a)] * int((annees == a).sum()), y=scores[annees == a], name=str(a),
                                    box_visible=True, meanline_visible=True, points=False,
                                    line_color=self.couleur(0), fillcolor=self.p["grille"], showlegend=False))
        for seuil in config.SEUILS_SCORE:
            fig.add_hline(y=seuil, line_dash="dot", line_color=self.p["discret"])
        fig.update_yaxes(range=[0, 100], title=self.t("g.score"))
        return self._fig(fig, 340, legende=False)

    # ------------------------------------------------------------------ cartes et matrices
    def choroplethe(self, df: pd.DataFrame, geojson: dict, colonne: str, libelle: str, fmt: str = ".1f",
                    divergente: bool = False) -> go.Figure:
        d = df[df["dep"].astype(str).str.len() == 2]
        echelle = self.p["divergente"][::-1] if divergente else self.p["sequentielle"]
        fig = go.Figure(go.Choropleth(
            geojson=geojson, featureidkey="properties.code", locations=d["dep"].astype(str), z=d[colonne],
            colorscale=echelle, marker_line_color=self.p["fond"], marker_line_width=0.5,
            customdata=np.stack([d["nom"], d["entreprises"]], axis=-1),
            hovertemplate="%{customdata[0]}<br>" + libelle + " : %{z:" + fmt + "}<br>"
                          + self.t("g.entreprises") + " : %{customdata[1]}<extra></extra>",
            colorbar=dict(thickness=10, outlinewidth=0, len=0.7, tickfont=dict(color=self.p["texte2"]))))
        fig.update_geos(visible=False, projection_type="conic conformal", projection_parallels=[44, 49],
                        projection_rotation=dict(lon=2.5), lonaxis_range=[-5.5, 10], lataxis_range=[41.2, 51.3])
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        return self._fig(fig, 560, legende=False)

    def carte_chaleur(self, table: pd.DataFrame, fmt: str = ".0f", etiquettes_y=None) -> go.Figure:
        fig = go.Figure(go.Heatmap(
            z=table.values, x=[str(c) for c in table.columns], y=etiquettes_y or [str(i) for i in table.index],
            colorscale=self.p["sequentielle"], xgap=2, ygap=2,
            text=[[("" if pd.isna(v) else format(v, fmt)) for v in ligne] for ligne in table.values],
            texttemplate="%{text}", textfont=dict(size=10),
            hovertemplate="%{y} · %{x} : %{z:" + fmt + "}<extra></extra>",
            colorbar=dict(thickness=10, outlinewidth=0)))
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(showgrid=False, side="top")
        return self._fig(fig, max(360, 26 * len(table) + 120), legende=False)

    def jauge(self, score: float, precedent: float | None = None) -> go.Figure:
        niveau = config.NIVEAUX[int(np.digitize(score, config.SEUILS_SCORE))]
        couleur = config.COULEURS_NIVEAU[niveau]
        bornes = [0] + config.SEUILS_SCORE + [100]
        fig = go.Figure(go.Indicator(
            mode="gauge+number" + ("+delta" if precedent is not None else ""), value=score,
            number=dict(font=dict(size=50, color=self.p["texte"]), valueformat=".0f"),
            delta=dict(reference=precedent, valueformat=".1f", increasing=dict(color="#EF4444"),
                       decreasing=dict(color="#22C55E")) if precedent is not None else None,
            gauge=dict(axis=dict(range=[0, 100], tickcolor=self.p["discret"], tickfont=dict(color=self.p["discret"])),
                       bar=dict(color=couleur, thickness=0.28), bgcolor="rgba(0,0,0,0)", borderwidth=0,
                       steps=[dict(range=[bornes[i], bornes[i + 1]], color=config.COULEURS_NIVEAU[n] + "33")
                              for i, n in enumerate(config.NIVEAUX)])))
        return self._fig(fig, 260, legende=False)

    # ------------------------------------------------------------------ modèle
    def courbes_roc(self, roc: dict, metriques: dict) -> go.Figure:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dot", color=self.p["discret"]),
                                 name=self.t("g.hasard"), hoverinfo="skip"))
        for i, (nom, c) in enumerate(roc.items()):
            fig.add_trace(go.Scatter(x=c["fpr"], y=c["tpr"], mode="lines", line=dict(width=2.5, color=self.couleur(i)),
                                     name=f"{nom} · AUC {self.t.nombre(metriques[nom]['AUC-ROC'], 3)}"))
        fig.update_xaxes(title=self.t("g.faux_positifs"), range=[0, 1])
        fig.update_yaxes(title=self.t("g.vrais_positifs"), range=[0, 1.02])
        return self._fig(fig, 400)

    def matrice_confusion(self, cm: list[list[int]]) -> go.Figure:
        cm = np.asarray(cm)
        etiquettes = [self.t("g.active"), self.t("g.cessation")]
        total = cm.sum() or 1
        texte = [[f"{self.t.nombre(v)}<br>({self.t.pct(v / total, 1)})" for v in ligne] for ligne in cm]
        echelle = ([[0, "#2A1B4D"], [1, "#7C3AED"]] if self.theme.sombre else [[0, "#F3EEFF"], [1, "#B79CF5"]])
        fig = go.Figure(go.Heatmap(z=np.log1p(cm), x=etiquettes, y=etiquettes, colorscale=echelle, customdata=cm,
                                   text=texte, texttemplate="%{text}", showscale=False,
                                   textfont=dict(size=14, color="#FFFFFF" if self.theme.sombre else "#1E1533"),
                                   xgap=3, ygap=3, hovertemplate="%{y} → %{x} : %{customdata}<extra></extra>"))
        fig.update_xaxes(title=self.t("g.predit"), side="bottom")
        fig.update_yaxes(title=self.t("g.reel"), autorange="reversed")
        return self._fig(fig, 340, legende=False)

    def nuage_shap(self, shap: dict, libelles: dict, n: int = 10) -> go.Figure:
        """Nuage SHAP : chaque point est une entreprise, la couleur la valeur de la variable."""
        ordre = sorted(shap["moyenne_abs"], key=shap["moyenne_abs"].get, reverse=True)[:n]
        fig = go.Figure()
        rng = np.random.default_rng(0)
        for rang, var in enumerate(ordre):
            j = shap["variables"].index(var)
            x = shap["valeurs"][:, j]
            valeurs = pd.Series(shap["donnees"][:, j])
            couleur = valeurs.rank(pct=True).fillna(0.5)
            fig.add_trace(go.Scatter(
                x=x, y=rang + rng.uniform(-0.28, 0.28, len(x)), mode="markers",
                marker=dict(size=5, color=couleur, colorscale=[[0, "#0EA5C6"], [0.5, self.p["discret"]], [1, "#EC4899"]],
                            opacity=0.75, showscale=rang == 0,
                            colorbar=dict(title=self.t("g.valeur_variable"), tickvals=[0, 1],
                                          ticktext=[self.t("g.basse"), self.t("g.haute")], thickness=10)),
                hovertemplate=libelles.get(var, var) + " · SHAP %{x:.3f}<extra></extra>", showlegend=False))
        fig.add_vline(x=0, line_color=self.p["discret"])
        fig.update_yaxes(tickvals=list(range(len(ordre))), ticktext=[libelles.get(v, v) for v in ordre],
                         autorange="reversed", showgrid=False)
        fig.update_xaxes(title=self.t("g.impact_shap"))
        return self._fig(fig, 60 + 38 * len(ordre), legende=False)

    def contributions(self, contrib: pd.Series, libelles: dict, n: int = 8) -> go.Figure:
        top = contrib.reindex(contrib.abs().sort_values(ascending=False).index)[:n][::-1]
        couleurs = ["#EF4444" if v > 0 else "#22C55E" for v in top]
        fig = go.Figure(go.Bar(x=top.values, y=[libelles.get(i, i) for i in top.index], orientation="h",
                               marker_color=couleurs, marker_cornerradius=5,
                               hovertemplate="%{y} : %{x:+.3f}<extra></extra>"))
        fig.add_vline(x=0, line_color=self.p["discret"])
        fig.update_xaxes(title=self.t("g.effet_risque"))
        return self._fig(fig, 60 + 34 * len(top), legende=False)

    # ------------------------------------------------------------------ segmentation / benchmark
    def nuage_segments(self, df: pd.DataFrame, noms: dict) -> go.Figure:
        fig = go.Figure()
        for i, (seg, d) in enumerate(df.groupby("segment")):
            fig.add_trace(go.Scatter(x=d["axe1"], y=d["axe2"], mode="markers", name=noms[seg],
                                       marker=dict(size=5, color=self.couleur(i), opacity=0.6),
                                       hovertemplate=noms[seg] + "<extra></extra>"))
        fig.update_xaxes(title=self.t("g.axe1"), zeroline=False)
        fig.update_yaxes(title=self.t("g.axe2"), zeroline=False)
        return self._fig(fig, 430)

    def barres_groupees(self, df: pd.DataFrame, titre_axe: str = "", reference: float | None = None) -> go.Figure:
        fig = go.Figure()
        for i, col in enumerate(df.columns):
            fig.add_trace(go.Bar(x=df.index, y=df[col], name=str(col), marker_color=self.couleur(i),
                                 marker_cornerradius=4, text=["" if pd.isna(v) else f"{v:.0f}" for v in df[col]], textposition="outside",
                                 textfont_color=self.p["texte2"], hovertemplate="%{x} · %{y:.1f}<extra>" + str(col) + "</extra>"))
        if reference is not None:
            fig.add_hline(y=reference, line_dash="dot", line_color=self.p["discret"])
        fig.update_layout(barmode="group", bargroupgap=0.06)
        fig.update_yaxes(title=titre_axe, rangemode="tozero")
        return self._fig(fig, 400)

    def histogramme(self, valeurs: pd.Series, titre_axe: str, nb: int = 40, reference: float | None = None) -> go.Figure:
        fig = go.Figure(go.Histogram(x=valeurs, nbinsx=nb, marker_color=self.couleur(0), marker_line_width=0,
                                     hovertemplate="%{x} : %{y}<extra></extra>"))
        if reference is not None:
            fig.add_vline(x=reference, line_dash="dot", line_color=self.p["discret"])
        fig.update_xaxes(title=titre_axe)
        fig.update_yaxes(title=self.t("g.entreprises"))
        return self._fig(fig, 300, legende=False)

    def comparaison_secteur(self, entreprise: pd.DataFrame, secteur: pd.DataFrame, variables: list[str],
                            libelles: dict, nom_entreprise: str, nom_secteur: str) -> go.Figure:
        """Petits multiples : ratio de l'entreprise (trait plein) et médiane du secteur (pointillés)."""
        n = len(variables)
        fig = make_subplots(rows=int(np.ceil(n / 3)), cols=3, subplot_titles=[libelles.get(v, v) for v in variables],
                            vertical_spacing=0.18, horizontal_spacing=0.07)
        for i, var in enumerate(variables):
            r, c = i // 3 + 1, i % 3 + 1
            fig.add_trace(go.Scatter(x=secteur.index, y=secteur[var], mode="lines", name=nom_secteur,
                                     line=dict(dash="dot", width=2, color=self.p["discret"]), showlegend=i == 0,
                                     hovertemplate="%{x} · %{y:,.1f}<extra>" + nom_secteur + "</extra>"), row=r, col=c)
            fig.add_trace(go.Scatter(x=entreprise["annee"], y=entreprise[var], mode="lines+markers", name=nom_entreprise,
                                     line=dict(width=3, color=self.couleur(0)), marker=dict(size=8), showlegend=i == 0,
                                     hovertemplate="%{x} · %{y:,.1f}<extra>" + nom_entreprise + "</extra>"), row=r, col=c)
            fig.update_xaxes(dtick=1, row=r, col=c)
        for a in fig.layout.annotations:
            a.font = dict(size=12, color=self.p["texte"])
        return self._fig(fig, 250 * int(np.ceil(n / 3)) + 50)

    # ------------------------------------------------------------------ types de graphiques supplémentaires
    def donut(self, valeurs: pd.Series, couleurs: list[str], centre: str = "", hauteur: int = 300) -> go.Figure:
        fig = go.Figure(go.Pie(labels=list(valeurs.index), values=valeurs.values, hole=0.62, sort=False,
                               marker=dict(colors=couleurs, line=dict(color=self.p["fond"], width=3)),
                               textinfo="percent", textfont=dict(color="#FFFFFF", size=13),
                               hovertemplate="%{label} : %{value:,.0f} (%{percent})<extra></extra>"))
        fig.add_annotation(text=centre, showarrow=False, font=dict(size=18, color=self.p["texte"]))
        fig.update_layout(legend=dict(orientation="v", x=1, y=0.5))
        return self._fig(fig, hauteur, haut=10)

    def aire_niveaux(self, comptes: pd.DataFrame) -> go.Figure:
        """Aires empilées : part de chaque niveau de risque par année."""
        parts = comptes.groupby("annee")["niveau"].value_counts(normalize=True).unstack().reindex(
            columns=config.NIVEAUX).fillna(0) * 100
        fig = go.Figure()
        cumul = 0
        for n in config.NIVEAUX:
            coul = config.COULEURS_NIVEAU[n]
            fig.add_trace(go.Scatter(x=parts.index, y=parts[n], name=self.t.libelle("niveau", n), stackgroup="un",
                                     mode="lines", line=dict(width=1.5, color=coul, shape="spline"),
                                     fillcolor=self._transparent(coul, 0.55),
                                     hovertemplate="%{x} · %{y:.1f} %<extra>" + self.t.libelle("niveau", n) + "</extra>"))
            dernier = parts[n].iloc[-1]
            fig.add_annotation(x=parts.index[-1], y=cumul + dernier / 2, text=f"<b>{dernier:.0f} %</b>", showarrow=False,
                               xanchor="left", xshift=8, font=dict(color=coul, size=12))
            cumul += dernier
        fig.update_yaxes(range=[0, 100], ticksuffix=" %")
        fig.update_xaxes(dtick=1)
        fig.update_layout(hovermode="x unified")
        fig = self._fig(fig, 360)
        fig.update_layout(margin=dict(r=60))
        return fig

    def sankey(self, etiquettes: list[str], sources: list[int], cibles: list[int], valeurs: list[float],
               couleurs_noeuds: list[str] | None = None, hauteur: int = 380) -> go.Figure:
        couleurs_noeuds = couleurs_noeuds or [self.couleur(i) for i in range(len(etiquettes))]
        liens = [self._transparent(couleurs_noeuds[s], 0.35) for s in sources]
        fig = go.Figure(go.Sankey(
            arrangement="snap",
            node=dict(label=etiquettes, color=couleurs_noeuds, pad=18, thickness=16, line=dict(width=0)),
            link=dict(source=sources, target=cibles, value=valeurs, color=liens,
                      hovertemplate="%{source.label} → %{target.label} : %{value:,.0f}<extra></extra>"),
            textfont=dict(color=self.p["texte"], size=12)))
        return self._fig(fig, hauteur, legende=False, haut=10)

    def entonnoir(self, etapes: list[str], valeurs: list[float]) -> go.Figure:
        fig = go.Figure(go.Funnel(y=etapes, x=valeurs, texttemplate="%{value:,.0f}<br>%{percentInitial:.1%}",
                                  marker=dict(color=[self.couleur(i) for i in range(len(etapes))]),
                                  textfont=dict(color="#FFFFFF"), connector=dict(fillcolor=self.p["grille"])))
        return self._fig(fig, 360, legende=False, haut=10)

    def treemap(self, df: pd.DataFrame, chemin: list[str], valeur: str, couleur_col: str) -> go.Figure:
        import plotly.express as px

        carte = {self.t.libelle("niveau", n): config.COULEURS_NIVEAU[n] for n in config.NIVEAUX}
        carte["(?)"] = self.p["accent"]
        fig = px.treemap(df, path=chemin, values=valeur, color=couleur_col, color_discrete_map=carte)
        fig.update_traces(marker=dict(line=dict(color=self.p["fond"], width=2)), textfont=dict(color="#FFFFFF"),
                          hovertemplate="%{label} : %{value:,.0f}<extra></extra>", root_color="rgba(0,0,0,0)")
        return self._fig(fig, 460, legende=False, haut=10)

    def boites_par_niveau(self, df: pd.DataFrame, variable: str, titre_axe: str) -> go.Figure:
        fig = go.Figure()
        for n in config.NIVEAUX:
            d = df.loc[df["niveau"] == n, variable].dropna()
            fig.add_trace(go.Box(y=d, name=self.t.libelle("niveau", n), marker_color=config.COULEURS_NIVEAU[n],
                                 boxmean=True, boxpoints=False, line=dict(width=2),
                                 fillcolor=self._transparent(config.COULEURS_NIVEAU[n], 0.35)))
        fig.update_yaxes(title=titre_axe)
        return self._fig(fig, 360, legende=False)

    def bulles(self, df: pd.DataFrame, x: str, y: str, taille: str, titre_x: str, titre_y: str) -> go.Figure:
        fig = go.Figure()
        for n in config.NIVEAUX:
            d = df[df["niveau"] == n]
            fig.add_trace(go.Scatter(x=d[x], y=d[y], mode="markers", name=self.t.libelle("niveau", n),
                                     marker=dict(size=np.clip(np.sqrt(d[taille].clip(lower=0)) / 60, 4, 26),
                                                 color=config.COULEURS_NIVEAU[n], opacity=0.55,
                                                 line=dict(width=0.5, color=self.p["fond"])),
                                     hovertemplate=titre_x + " %{x:.1f} · " + titre_y + " %{y:.1f}<extra></extra>"))
        fig.update_xaxes(title=titre_x)
        fig.update_yaxes(title=titre_y)
        return self._fig(fig, 420)

    def sucettes(self, etiquettes, valeurs, *, format_texte, reference=None, libelle_reference: str = "",
                 couleur: str | None = None, hauteur: int | None = None) -> go.Figure:
        """Classement en « sucettes » (lollipop) : tige fine et point ; la valeur maximale est mise en avant."""
        valeurs = np.asarray(valeurs, dtype=float)
        etiquettes = list(etiquettes)
        coul = couleur or self.couleur(0)
        maxi = float(np.nanmax(valeurs)) if len(valeurs) else 0.0
        positif = len(valeurs) and float(np.nanmin(valeurs)) >= 0
        depart = 0 if positif else (reference or 0)
        fig = go.Figure()
        for e, v in zip(etiquettes, valeurs):
            fig.add_trace(go.Scatter(x=[depart, v], y=[e, e], mode="lines", hoverinfo="skip", showlegend=False,
                                     line=dict(color=self._transparent(coul, 0.45), width=3)))
        fig.add_trace(go.Scatter(x=valeurs, y=etiquettes, mode="markers+text", showlegend=False,
                                 marker=dict(size=[16 if v == maxi else 11 for v in valeurs],
                                             color=[self.couleur(2) if v == maxi else coul for v in valeurs],
                                             line=dict(width=2, color=self.p["fond"])),
                                 text=[format_texte(v) for v in valeurs], textposition="middle right",
                                 textfont=dict(color=self.p["texte2"], size=11), cliponaxis=False,
                                 hovertemplate="%{y} : %{text}<extra></extra>"))
        if reference is not None and not pd.isna(reference):
            fig.add_vline(x=reference, line_dash="dot", line_color=self.p["discret"], annotation_text=libelle_reference,
                          annotation_position="top", annotation_font_color=self.p["texte2"])
        fig.update_yaxes(autorange="reversed", showgrid=False, type="category")
        if positif:
            fig.update_xaxes(range=[0, maxi * 1.25 or 1])
        return self._fig(fig, hauteur or max(260, 28 * len(valeurs) + 80), legende=False, haut=26)

    def cascade(self, contrib: pd.Series, base: float, final: float, libelles: dict, n: int = 7) -> go.Figure:
        """Cascade (waterfall) : du score moyen au score de l'entreprise, variable par variable."""
        top = contrib.reindex(contrib.abs().sort_values(ascending=False).index)[:n]
        reste = final - base - float(top.sum())
        etiquettes = ([self.t("g.score_moyen")] + [libelles.get(i, i) for i in top.index]
                      + [self.t("g.autres"), self.t("g.score_final")])
        mesures = ["absolute"] + ["relative"] * (len(top) + 1) + ["total"]
        valeurs = [base] + [float(v) for v in top.values] + [reste, final]
        textes = [f"{v:.0f}" if m != "relative" else f"{v:+.1f}" for v, m in zip(valeurs, mesures)]
        fig = go.Figure(go.Waterfall(
            x=etiquettes, y=valeurs, measure=mesures, textposition="outside", cliponaxis=False, text=textes,
            increasing=dict(marker=dict(color="#EF4444")), decreasing=dict(marker=dict(color="#22C55E")),
            totals=dict(marker=dict(color=self.p["accent"])), connector=dict(line=dict(color=self.p["grille"]))))
        cumul = np.cumsum(valeurs[:-1])
        fig.update_yaxes(title=self.t("g.score"), range=[0, max(100, float(cumul.max()) + 12)])
        fig.update_xaxes(tickangle=-25)
        return self._fig(fig, 420, legende=False, haut=24)

    def radar(self, profils: pd.DataFrame, axes: list[str]) -> go.Figure:
        fig = go.Figure()
        for i, (nom, ligne) in enumerate(profils.iterrows()):
            coul = self.couleur(i)
            valeurs = list(ligne.values)
            fig.add_trace(go.Scatterpolar(r=valeurs + [valeurs[0]], theta=axes + [axes[0]], name=str(nom),
                                          fill="toself", fillcolor=self._transparent(coul, 0.18),
                                          line=dict(color=coul, width=2.5)))
        fig.update_layout(polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(range=[0, 100], gridcolor=self.p["grille"], tickfont=dict(color=self.p["discret"], size=10)),
            angularaxis=dict(gridcolor=self.p["grille"], tickfont=dict(color=self.p["texte2"], size=11))))
        return self._fig(fig, 420)

    def courbe_pr(self, pr: dict, taux: float) -> go.Figure:
        coul = self.couleur(2)
        fig = go.Figure(go.Scatter(x=pr["rappel"], y=pr["precision"], mode="lines", fill="tozeroy",
                                   line=dict(width=2.5, color=coul), fillcolor=self._transparent(coul, 0.15),
                                   hovertemplate="%{x:.2f} · %{y:.2f}<extra></extra>"))
        fig.add_hline(y=taux, line_dash="dot", line_color=self.p["discret"], annotation_text=self.t("g.hasard"),
                      annotation_font_color=self.p["texte2"])
        fig.update_xaxes(title=self.t("g.rappel"), range=[0, 1])
        fig.update_yaxes(title=self.t("g.precision"), range=[0, min(1.0, max(pr["precision"][5:] or [1]) * 1.15)])
        return self._fig(fig, 340, legende=False)

    def calibration(self, cal: dict) -> go.Figure:
        x, y = np.asarray(cal["predit"]) * 100, np.asarray(cal["observe"]) * 100
        borne = float(max(x.max(), y.max())) * 1.1
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, borne], y=[0, borne], mode="lines", line=dict(dash="dot", color=self.p["discret"]),
                                 name=self.t("g.parfait"), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers", name=self.t("g.modele"),
                                 line=dict(width=2.5, color=self.couleur(1)), marker=dict(size=9),
                                 hovertemplate="%{x:.1f} % → %{y:.1f} %<extra></extra>"))
        fig.update_xaxes(title=self.t("g.proba_predite"), ticksuffix=" %")
        fig.update_yaxes(title=self.t("g.taux_observe"), ticksuffix=" %")
        return self._fig(fig, 340)

    def histogrammes_issue(self, histo: dict) -> go.Figure:
        bords = np.linspace(0, 100, 21)
        centres = (bords[:-1] + bords[1:]) / 2
        fig = go.Figure()
        for cle, nom, coul in (("0", self.t("g.active"), self.couleur(1)), ("1", self.t("g.cessation"), "#EF4444")):
            v = np.asarray(histo[cle], dtype=float)
            fig.add_trace(go.Bar(x=centres, y=v / max(v.sum(), 1) * 100, name=nom, marker_color=coul, opacity=0.75,
                                 width=4.6, hovertemplate="%{x:.0f} · %{y:.1f} %<extra>" + nom + "</extra>"))
        fig.update_layout(barmode="overlay")
        fig.update_xaxes(title=self.t("g.score"))
        fig.update_yaxes(title=self.t("g.part_entreprises"), ticksuffix=" %")
        return self._fig(fig, 340)

    def correlations(self, df: pd.DataFrame, libelles: dict) -> go.Figure:
        corr = df.corr(method="spearman")
        noms = [libelles.get(c, c) for c in corr.columns]
        fig = go.Figure(go.Heatmap(z=corr.values, x=noms, y=noms, zmin=-1, zmax=1,
                                   colorscale=[[0, "#22D3EE"], [0.5, self.p["fond"]], [1, "#EC4899"]],
                                   text=np.round(corr.values, 1), texttemplate="%{text}", textfont=dict(size=9),
                                   hovertemplate="%{y} × %{x} : %{z:.2f}<extra></extra>", xgap=2, ygap=2,
                                   colorbar=dict(thickness=10, outlinewidth=0)))
        fig.update_xaxes(tickangle=-40, tickfont=dict(size=10))
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=10))
        return self._fig(fig, 520, legende=False, haut=10)

    def barres_groupees_annees(self, table: pd.DataFrame, titre_axe: str) -> go.Figure:
        """Barres groupées : une couleur par année, une barre par groupe (secteur)."""
        fig = go.Figure()
        for i, annee in enumerate(table.columns):
            fig.add_trace(go.Bar(x=list(table.index), y=table[annee], name=str(annee), marker_cornerradius=3,
                                 marker_color=self.p["sequentielle"][min(2 + i, len(self.p["sequentielle"]) - 1)],
                                 hovertemplate="%{x} · %{y:.1f}<extra>" + str(annee) + "</extra>"))
        fig.update_layout(barmode="group", bargroupgap=0.05)
        fig.update_yaxes(title=titre_axe)
        fig.update_xaxes(tickangle=-25)
        return self._fig(fig, 380)

    # ------------------------------------------------------------------ visuels complémentaires
    def barres_niveaux_100(self, table: pd.DataFrame, hauteur: int | None = None) -> go.Figure:
        """Barres horizontales empilées à 100 % : répartition des niveaux de risque par groupe."""
        parts = table.div(table.sum(axis=1), axis=0).fillna(0) * 100
        parts = parts.sort_values([c for c in ["critique", "eleve"] if c in parts.columns], ascending=False)
        fig = go.Figure()
        for n in config.NIVEAUX:
            if n not in parts.columns:
                continue
            fig.add_trace(go.Bar(y=list(parts.index), x=parts[n], name=self.t.libelle("niveau", n), orientation="h",
                                 marker_color=config.COULEURS_NIVEAU[n], marker_line_color=self.p["fond"], marker_line_width=1,
                                 text=[f"{v:.0f}" if v >= 8 else "" for v in parts[n]], textposition="inside",
                                 insidetextfont=dict(color="#FFFFFF", size=11),
                                 hovertemplate="%{y} · %{x:.1f} %<extra>" + self.t.libelle("niveau", n) + "</extra>"))
        fig.update_layout(barmode="stack")
        fig.update_xaxes(range=[0, 100], ticksuffix=" %")
        fig.update_yaxes(autorange="reversed", type="category")
        return self._fig(fig, hauteur or max(300, 26 * len(parts) + 90))

    def sunburst(self, df: pd.DataFrame, chemin: list[str], valeur: str) -> go.Figure:
        import plotly.express as px

        carte = {self.t.libelle("niveau", n): config.COULEURS_NIVEAU[n] for n in config.NIVEAUX}
        fig = px.sunburst(df, path=chemin, values=valeur, color=chemin[-1], color_discrete_map=carte)
        fig.update_traces(marker=dict(line=dict(color=self.p["fond"], width=1.5)), insidetextorientation="radial",
                          hovertemplate="%{label} : %{value:,.0f}<extra></extra>")
        return self._fig(fig, 440, legende=False, haut=10)

    def halteres(self, table: pd.DataFrame, a1, a2, format_texte, titre_axe: str = "") -> go.Figure:
        """Haltères (dumbbell) : valeur de deux années pour chaque groupe."""
        table = table.sort_values(a2, ascending=False)
        fig = go.Figure()
        for nom, ligne in table.iterrows():
            hausse = ligne[a2] > ligne[a1]
            fig.add_trace(go.Scatter(x=[ligne[a1], ligne[a2]], y=[nom, nom], mode="lines", showlegend=False,
                                     line=dict(color="#EF4444" if hausse else "#22C55E", width=4), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=table[a1], y=list(table.index), mode="markers", name=str(a1),
                                 marker=dict(size=11, color=self.p["discret"]), hovertemplate="%{y} · %{x:.1f}<extra>" + str(a1) + "</extra>"))
        fig.add_trace(go.Scatter(x=table[a2], y=list(table.index), mode="markers+text", name=str(a2),
                                 marker=dict(size=13, color=self.couleur(0)), text=[format_texte(v) for v in table[a2]],
                                 textposition="middle right", textfont=dict(color=self.p["texte2"], size=11), cliponaxis=False,
                                 hovertemplate="%{y} · %{x:.1f}<extra>" + str(a2) + "</extra>"))
        fig.update_yaxes(autorange="reversed", type="category", showgrid=False)
        fig.update_xaxes(title=titre_axe)
        return self._fig(fig, max(300, 28 * len(table) + 90))

    def pentes(self, table: pd.DataFrame, a1, a2, format_texte) -> go.Figure:
        """Graphique de pente : évolution de chaque groupe entre deux années."""
        fig = go.Figure()
        for i, (nom, ligne) in enumerate(table.iterrows()):
            coul = "#EF4444" if ligne[a2] > ligne[a1] else "#22C55E"
            fig.add_trace(go.Scatter(x=[str(a1), str(a2)], y=[ligne[a1], ligne[a2]], mode="lines+markers", name=str(nom),
                                     line=dict(color=self._transparent(coul, 0.75), width=2), marker=dict(size=7),
                                     hovertemplate=str(nom) + " · %{x} : %{y:.1f}<extra></extra>", showlegend=False))
            fig.add_annotation(x=str(a2), y=ligne[a2], text=f"{nom} {format_texte(ligne[a2])}", showarrow=False,
                               xanchor="left", xshift=8, font=dict(size=10, color=self.p["texte2"]))
        fig.update_xaxes(type="category")
        fig = self._fig(fig, 440, legende=False)
        fig.update_layout(margin=dict(r=190))
        return fig

    def violons(self, df: pd.DataFrame, variable: str, titre_axe: str) -> go.Figure:
        fig = go.Figure()
        for n in config.NIVEAUX:
            d = df.loc[df["niveau"] == n, variable].dropna()
            coul = config.COULEURS_NIVEAU[n]
            fig.add_trace(go.Violin(y=d, name=self.t.libelle("niveau", n), line_color=coul,
                                    fillcolor=self._transparent(coul, 0.35), box_visible=True, meanline_visible=True,
                                    points=False, spanmode="hard"))
        fig.update_yaxes(title=titre_axe)
        return self._fig(fig, 360, legende=False)

    def boites_groupes(self, df: pd.DataFrame, groupe: str, variable: str, titre_axe: str, ordre: list) -> go.Figure:
        fig = go.Figure()
        for i, g in enumerate(ordre):
            d = df.loc[df[groupe] == g, variable].dropna()
            coul = self.couleur(i)
            fig.add_trace(go.Box(x=d, name=str(g), orientation="h", marker_color=coul, boxpoints=False,
                                 fillcolor=self._transparent(coul, 0.3), line=dict(width=1.6)))
        fig.update_xaxes(title=titre_axe)
        fig.update_yaxes(autorange="reversed")
        return self._fig(fig, max(320, 30 * len(ordre) + 80), legende=False)

    def densite(self, df: pd.DataFrame, x: str, y: str, titre_x: str, titre_y: str) -> go.Figure:
        fig = go.Figure(go.Histogram2dContour(
            x=df[x], y=df[y], colorscale=self.p["sequentielle"], ncontours=14, contours=dict(coloring="fill", showlines=False),
            hovertemplate=titre_x + " %{x:.0f} · " + titre_y + " %{y:.0f}<extra></extra>", showscale=False))
        fig.update_xaxes(title=titre_x)
        fig.update_yaxes(title=titre_y)
        return self._fig(fig, 380, legende=False)

    def pareto(self, valeurs: pd.Series, titre_axe: str) -> go.Figure:
        """Pareto : barres décroissantes et part cumulée (étiquettes), sans second axe."""
        valeurs = valeurs.sort_values(ascending=False)
        cumul = valeurs.cumsum() / valeurs.sum() * 100
        couleurs = [self.couleur(2) if c <= 80 else self.couleur(0) for c in cumul]
        fig = go.Figure(go.Bar(x=list(valeurs.index), y=valeurs.values, marker_color=couleurs, marker_cornerradius=4,
                               text=[f"{c:.0f} %" for c in cumul], textposition="outside", cliponaxis=False,
                               textfont=dict(color=self.p["texte2"], size=10),
                               hovertemplate="%{x} : %{y:,.0f}<extra></extra>"))
        fig.update_xaxes(tickangle=-35)
        fig.update_yaxes(title=titre_axe)
        return self._fig(fig, 380, legende=False, haut=26)

    def coordonnees_paralleles(self, df: pd.DataFrame, variables: list[str], libelles: dict, couleur: str) -> go.Figure:
        dims = [dict(label=libelles.get(v, v), values=df[v]) for v in variables]
        fig = go.Figure(go.Parcoords(line=dict(color=df[couleur], colorscale=[[0, "#22C55E"], [0.5, "#F59E0B"], [1, "#C026D3"]],
                                               showscale=True, colorbar=dict(thickness=10, outlinewidth=0)),
                                     dimensions=dims, labelfont=dict(color=self.p["texte"], size=11),
                                     tickfont=dict(color=self.p["discret"], size=9),
                                     rangefont=dict(color=self.p["discret"], size=9)))
        return self._fig(fig, 420, legende=False, haut=50)

    def gain(self, y: np.ndarray, p: np.ndarray) -> go.Figure:
        """Courbe de gain cumulé : part des cessations captées en contrôlant x % des entreprises."""
        ordre = np.argsort(-p)
        capte = np.cumsum(y[ordre]) / max(y.sum(), 1) * 100
        part = np.arange(1, len(y) + 1) / len(y) * 100
        pas = max(1, len(y) // 300)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(dash="dot", color=self.p["discret"]),
                                 name=self.t("g.hasard"), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=part[::pas], y=capte[::pas], mode="lines", fill="tozeroy", name=self.t("g.modele"),
                                 line=dict(width=2.5, color=self.couleur(3)), fillcolor=self._transparent(self.couleur(3), 0.15),
                                 hovertemplate="%{x:.0f} % → %{y:.0f} %<extra></extra>"))
        i20 = int(len(y) * 0.2)
        fig.add_annotation(x=20, y=capte[i20], text=f"<b>20 % → {capte[i20]:.0f} %</b>", showarrow=True, ax=40, ay=30,
                           font=dict(color=self.p["texte"]))
        fig.update_xaxes(title=self.t("g.part_controlee"), ticksuffix=" %")
        fig.update_yaxes(title=self.t("g.cessations_captees"), ticksuffix=" %")
        return self._fig(fig, 360)

    def jauge_simple(self, valeur: float, maximum: float, titre: str, suffixe: str = "", couleur: str | None = None) -> go.Figure:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=valeur, title=dict(text=titre, font=dict(size=13, color=self.p["texte2"])),
            number=dict(suffix=suffixe, font=dict(size=30, color=self.p["texte"]), valueformat=".1f"),
            gauge=dict(axis=dict(range=[0, maximum], tickfont=dict(color=self.p["discret"], size=9)),
                       bar=dict(color=couleur or self.couleur(0), thickness=0.3), bgcolor="rgba(0,0,0,0)", borderwidth=0,
                       steps=[dict(range=[0, maximum], color=self.p["grille"])])))
        return self._fig(fig, 210, legende=False, haut=40)
