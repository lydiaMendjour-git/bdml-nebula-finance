"""Traductions français / anglais de toute l'interface.

Chaque entrée de ``TEXTES`` est un couple (français, anglais) : aucune chaîne
ne peut exister dans une seule langue. ``CODIFICATIONS`` regroupe les
libellés des nomenclatures (sections NAF, tailles, niveaux de risque, ratios).
"""

from __future__ import annotations

import streamlit as st

LANGUES = {"fr": "Français", "en": "English"}

TEXTES: dict[str, tuple[str, str]] = {
    # ------------------------------------------------------------ général
    "barre.navigation": ("Navigation", "Navigation"),
    "barre.langue": ("Langue", "Language"),
    "barre.theme_sombre": ("Mode sombre", "Dark mode"),
    "barre.filtres": ("Filtres", "Filters"),
    "barre.reinitialiser": ("Réinitialiser les filtres", "Reset filters"),
    "barre.modele_actif": ("Modèle actif", "Active model"),
    "barre.pied": ("AUC {auc} · entraîné le {date}<br>Exercices {debut}-{fin} · {n} entreprises<br>"
                   "<span style='color:#C084FC'>Données publiques INPI · Insee (data.gouv.fr)</span>",
                   "AUC {auc} · trained on {date}<br>Financial years {debut}-{fin} · {n} companies<br>"
                   "<span style='color:#C084FC'>Public data INPI · Insee (data.gouv.fr)</span>"),
    "banniere.ici": ("Vous êtes ici", "You are here"),
    "banniere.exercices": ("Exercices {debut}-{fin}", "Financial years {debut}-{fin}"),
    "banniere.entreprises": ("entreprises", "companies"),
    "pied.projet": ("Projet individuel BDML", "BDML individual project"),
    "banniere.source": ("Données INPI / Insee · data.gouv.fr", "INPI / Insee data · data.gouv.fr"),
    "filtre.annees": ("Exercices (année de clôture)", "Financial years (closing year)"),
    "filtre.region": ("Région du siège", "Head-office region"),
    "filtre.departement": ("Département", "Department"),
    "filtre.secteurs": ("Secteurs (NAF)", "Sectors (NACE)"),
    "filtre.tailles": ("Effectif salarié", "Headcount"),
    "filtre.niveaux": ("Niveau de risque", "Risk level"),
    "filtre.toutes": ("Toutes", "All"),
    "filtre.tous": ("Tous", "All"),
    "territoire.france": ("France entière", "All of France"),
    "commun.aucune_donnee": ("Aucune entreprise pour cette sélection : élargissez les filtres.",
                             "No company for this selection: widen the filters."),
    "commun.voir_tableau": ("Voir les données du graphique", "Show chart data"),
    "commun.telecharger": ("Télécharger (CSV)", "Download (CSV)"),
    "commun.vs_n1": ("vs {annee}", "vs {annee}"),
    "commun.vs_france": ("vs France", "vs France"),
    "commun.vs_secteur": ("vs secteur", "vs sector"),
    "commun.entreprises": ("Entreprises", "Companies"),
    "commun.annee": ("Année", "Year"),
    "commun.secteur": ("Secteur", "Sector"),
    "commun.region": ("Région", "Region"),
    "commun.departement": ("Département", "Department"),
    "commun.nom": ("Nom", "Name"),
    "commun.score": ("Score de risque", "Risk score"),
    "commun.niveau": ("Niveau", "Level"),
    "commun.anonyme": ("Entreprise non diffusible", "Undisclosed company"),
    "commun.france": ("France", "France"),
    "commun.rang": ("Rang", "Rank"),
    "commun.mediane": ("Médiane", "Median"),
    "commun.moyenne": ("Moyenne", "Average"),
    "commun.valeur": ("Valeur", "Value"),
    "commun.indicateur": ("Indicateur", "Indicator"),
    "commun.priorite": ("Priorité", "Priority"),

    # ------------------------------------------------------------ navigation (titres de pages)
    "nav.accueil": ("Accueil & enjeux", "Home & problem"),
    "nav.donnees": ("Données & qualité", "Data & quality"),
    "nav.tableau": ("Tableau de bord", "Dashboard"),
    "nav.tendances": ("Tendances", "Trends"),
    "nav.portefeuille": ("Portefeuille clients", "Client portfolio"),
    "nav.fiche": ("Fiche client", "Client sheet"),
    "nav.territoires": ("Secteurs & territoires", "Sectors & territories"),
    "nav.benchmark": ("Benchmark", "Benchmark"),
    "nav.modele": ("Modèle ML", "ML model"),
    "nav.simulateur": ("Simulateur what-if", "What-if simulator"),
    "nav.segmentation": ("Segmentation", "Segmentation"),
    "nav.alertes": ("Alertes & rapports", "Alerts & reports"),
    "nav.recommandations": ("Recommandations", "Recommendations"),
    "nav.methodologie": ("Méthodologie", "Methodology"),

    # ------------------------------------------------------------ KPI
    "kpi.entreprises": ("Entreprises suivies", "Companies monitored"),
    "kpi.score": ("Score de risque moyen", "Average risk score"),
    "kpi.part_risque": ("En risque élevé ou critique", "High or critical risk"),
    "kpi.cessation": ("Taux de cessation à 24 mois", "24-month closure rate"),
    "kpi.ca_median": ("Chiffre d'affaires médian", "Median turnover"),
    "kpi.marge_ebe": ("Marge EBE médiane", "Median EBITDA margin"),
    "kpi.part_perte": ("Entreprises en perte", "Loss-making companies"),
    "kpi.part_fp_negatifs": ("Fonds propres négatifs", "Negative equity"),
    "kpi.endettement": ("Taux d'endettement médian", "Median debt ratio"),
    "kpi.liquidite": ("Liquidité médiane", "Median liquidity ratio"),
    "kpi.delai_clients": ("Délai clients médian", "Median customer payment days"),
    "kpi.ca_total": ("Chiffre d'affaires cumulé", "Total turnover"),
    "unite.jours": (" j", " d"),
    "unite.sur100": ("/100", "/100"),

    # ------------------------------------------------------------ page accueil
    "p.accueil.surtitre": ("1 · Enjeux", "1 · Problem"),
    "p.accueil.titre": ("Détecter tôt les entreprises fragiles", "Spot fragile companies early"),
    "p.accueil.intro": (
        "Chaque année, des dizaines de milliers d'entreprises cessent leur activité en France. Pour un "
        "financeur, un fournisseur ou un acteur public, repérer les signaux de fragilité dans les comptes "
        "<b>avant</b> la cessation permet d'ajuster le crédit, les délais de paiement ou l'accompagnement.",
        "Every year, tens of thousands of French companies close down. For a lender, a supplier or a public "
        "body, spotting weak signals in the accounts <b>before</b> closure makes it possible to adjust credit, "
        "payment terms or support."),
    "p.accueil.public_t": ("Pour qui ?", "For whom?"),
    "p.accueil.public": (
        "Analystes crédit et risk managers (banques, assureurs-crédit), directions financières qui suivent "
        "leurs clients et fournisseurs, réseaux d'accompagnement (CCI, Bpifrance, collectivités).",
        "Credit analysts and risk managers (banks, credit insurers), finance departments monitoring customers "
        "and suppliers, business support networks (chambers of commerce, Bpifrance, local authorities)."),
    "p.accueil.questions_t": ("Questions de décision", "Decision questions"),
    "p.accueil.q1": ("Quelle part des entreprises présente un risque élevé, et la situation se dégrade-t-elle ?",
                     "What share of companies is high-risk, and is the situation getting worse?"),
    "p.accueil.q2": ("Quels secteurs et quels territoires concentrent les fragilités ?",
                     "Which sectors and territories concentrate fragility?"),
    "p.accueil.q3": ("Quels ratios financiers annoncent le mieux une cessation d'activité ?",
                     "Which financial ratios best predict a business closure?"),
    "p.accueil.q4": ("Quelles entreprises surveiller en priorité, et quelles actions engager ?",
                     "Which companies should be monitored first, and what action should be taken?"),
    "p.accueil.parcours_t": ("Parcours de lecture", "Reading path"),
    "p.accueil.parcours": (
        "Enjeux → Données & qualité → Indicateurs → Analyse (tendances, secteurs, territoires, benchmark) → "
        "Modèle de risque → Alertes → Recommandations.",
        "Problem → Data & quality → KPIs → Analysis (trends, sectors, territories, benchmark) → Risk model → "
        "Alerts → Recommendations."),
    "p.accueil.chiffres_t": ("L'échantillon en un coup d'œil", "The sample at a glance"),
    "p.accueil.graph_t": ("{pct} des entreprises sont en risque élevé ou critique d'après leur dernier bilan déposé",
                          "{pct} of companies are at high or critical risk based on their latest filed accounts"),
    "p.accueil.dernier_bilan": ("d'après le dernier bilan de chaque entreprise", "based on each company's latest accounts"),
    "p.accueil.graph_aide": ("Répartition des entreprises selon le niveau de risque de leur dernier exercice. "
                             "Le score vaut 50 quand le risque est égal au taux moyen de cessation.",
                             "Companies by risk level of their latest financial year. The score is 50 when the "
                             "risk equals the average closure rate."),

    # ------------------------------------------------------------ page données
    "p.donnees.surtitre": ("2 · Données & qualité", "2 · Data & quality"),
    "p.donnees.titre": ("Des données publiques, nettoyées et contrôlées", "Public data, cleaned and checked"),
    "p.donnees.intro": ("Deux sources officielles sont combinées. Chaque étape de préparation est tracée ici, "
                        "avec ses effets et ses limites.",
                        "Two official sources are combined. Every preparation step is traced here, with its "
                        "effects and limitations."),
    "p.donnees.sources": ("Sources", "Sources"),
    "p.donnees.src_ratios": ("Ratios financiers BCE / INPI : ratios calculés à partir des comptes annuels déposés "
                             "au registre du commerce (exercices 2020 à 2024).",
                             "BCE / INPI financial ratios: computed from annual accounts filed with the trade "
                             "register (financial years 2020 to 2024)."),
    "p.donnees.src_sirene": ("Base Sirene (Insee) : secteur NAF, effectif, catégorie, date de création, "
                             "localisation du siège et date de cessation.",
                             "Sirene database (Insee): NACE sector, headcount, category, creation date, "
                             "head-office location and closure date."),
    "p.donnees.src_geo": ("Contours des départements (france-geojson, d'après IGN).",
                          "Department boundaries (france-geojson, based on IGN)."),
    "p.donnees.licence": ("Licence Ouverte 2.0", "Open Licence 2.0"),
    "p.donnees.cache": ("Cache local et mise à jour", "Local cache and refresh"),
    "p.donnees.cache_info": ("Fichiers récupérés via l'API data.gouv.fr ; dernière mise à jour : {date}.",
                             "Files fetched through the data.gouv.fr API; last update: {date}."),
    "p.donnees.cache_absent": ("Données brutes absentes : l'application utilise les fichiers traités fournis.",
                               "Raw data not present: the app uses the bundled processed files."),
    "p.donnees.rafraichir": ("Rafraîchir les données (API data.gouv.fr)", "Refresh data (data.gouv.fr API)"),
    "p.donnees.rafraichir_encours": ("Téléchargement et préparation en cours (plusieurs minutes)…",
                                     "Downloading and preparing (several minutes)…"),
    "p.donnees.rafraichir_ok": ("Données mises à jour.", "Data refreshed."),
    "p.donnees.rafraichir_ko": ("Échec : {erreur}", "Failed: {erreur}"),
    "p.donnees.volumes": ("Volumes", "Volumes"),
    "p.donnees.vol_lus": ("Bilans lus (2020-2024)", "Balance sheets read (2020-2024)"),
    "p.donnees.vol_dispo": ("Entreprises disponibles", "Companies available"),
    "p.donnees.vol_comptes": ("Exercices retenus", "Financial years kept"),
    "p.donnees.vol_ent": ("Entreprises de l'échantillon", "Sampled companies"),
    "p.donnees.etapes": ("Chaîne de traitement", "Processing pipeline"),
    "p.donnees.etapes_aide": ("Effet de chaque étape sur le nombre de lignes.", "Effect of each step on row counts."),
    "p.donnees.col_table": ("Table", "Table"), "p.donnees.col_etape": ("Étape", "Step"),
    "p.donnees.col_avant": ("Lignes avant", "Rows before"), "p.donnees.col_apres": ("Lignes après", "Rows after"),
    "p.donnees.col_ecart": ("Écart", "Difference"), "p.donnees.col_detail": ("Détail", "Detail"),
    "p.donnees.manquants_t": ("Les délais (stocks, clients) et la vétusté sont les ratios les moins renseignés",
                              "Payment/stock days and asset age are the least complete ratios"),
    "p.donnees.manquants_aide": ("Part des exercices sans valeur, après nettoyage. Les ratios rapportés au chiffre "
                                 "d'affaires sont vides quand le CA est nul (sociétés holding, comptes simplifiés).",
                                 "Share of financial years with no value, after cleaning. Ratios relative to "
                                 "turnover are empty when turnover is zero (holdings, simplified accounts)."),
    "p.donnees.controles": ("Contrôles", "Checks"),
    "p.donnees.c_doublons": ("Doublons écartés", "Duplicates removed"),
    "p.donnees.c_doublons_aide": ("{exacts} lignes identiques · {multiples} bilans multiples la même année",
                                  "{exacts} identical rows · {multiples} multiple balance sheets in the same year"),
    "p.donnees.c_vides": ("Comptes vides", "Empty accounts"),
    "p.donnees.c_vides_aide": ("tous les ratios nuls ou absents (comptes confidentiels)",
                               "all ratios zero or missing (confidential accounts)"),
    "p.donnees.c_extremes": ("Valeurs extrêmes bornées", "Extreme values capped"),
    "p.donnees.c_extremes_aide": ("winsorisation aux 1er et 99e centiles de chaque ratio",
                                  "winsorising at the 1st and 99th percentiles of each ratio"),
    "p.donnees.c_confid": ("Comptes partiellement confidentiels", "Partially confidential accounts"),
    "p.donnees.c_confid_aide": ("le compte de résultat n'est pas publié : certains ratios manquent",
                                "the income statement is not published: some ratios are missing"),
    "p.donnees.c_sirene": ("Rattachés à Sirene", "Matched to Sirene"),
    "p.donnees.c_sirene_aide": ("{sans} entreprises sans siège localisé", "{sans} companies without located head office"),
    "p.donnees.winso_t": ("Bornes de winsorisation des principaux ratios", "Winsorising bounds of the main ratios"),
    "p.donnees.limites": ("Hypothèses et limites", "Assumptions and limitations"),
    "p.donnees.apercu": ("Aperçu de la table des comptes", "Accounts table preview"),
    "hyp.echantillon": ("Échantillon : 120 000 entreprises tirées au hasard (graine fixe) parmi les 1,16 million "
                        "ayant déposé au moins un bilan 2020-2024, pour que l'application reste rapide. Les "
                        "proportions sont donc des estimations (marge d'erreur inférieure à 0,3 point au niveau national).",
                        "Sample: 120,000 companies drawn at random (fixed seed) among the 1.16 million that filed at "
                        "least one 2020-2024 balance sheet, to keep the app fast. Shares are therefore estimates "
                        "(error margin below 0.3 point nationally)."),
    "hyp.bilans": ("Un seul bilan par entreprise et par année : complet de préférence, sinon simplifié, sinon "
                   "consolidé ; le plus récent si l'exercice a changé de date.",
                   "One balance sheet per company and year: complete if available, else simplified, else "
                   "consolidated; the latest one if the closing date changed."),
    "hyp.winsorisation": ("Les ratios (%, jours) sont bornés aux 1er et 99e centiles ; les montants ne sont pas bornés. "
                          "Les ratios rapportés au CA sont vides quand le CA est nul.",
                          "Ratios (%, days) are capped at the 1st and 99th percentiles; amounts are not capped. "
                          "Turnover-based ratios are empty when turnover is zero."),
    "hyp.confidentialite": ("Les petites entreprises peuvent demander la confidentialité de leur compte de résultat : "
                            "les ratios correspondants sont alors absents.",
                            "Small companies can request confidentiality of their income statement: the related "
                            "ratios are then missing."),
    "hyp.cible": ("Cible du modèle : cessation enregistrée dans Sirene dans les 24 mois suivant la clôture. Une "
                  "cessation n'est pas toujours une défaillance (départ en retraite, fusion, cession).",
                  "Model target: closure recorded in Sirene within 24 months after the closing date. A closure is "
                  "not always a failure (retirement, merger, sale)."),
    "hyp.sirene_actuel": ("Secteur, effectif et localisation sont ceux du fichier Sirene actuel (novembre 2026), "
                          "pas ceux de l'année de l'exercice.",
                          "Sector, headcount and location come from the current Sirene file (November 2026), not "
                          "from the year of the accounts."),
    "hyp.noms": ("Les noms ne sont affichés que pour les sociétés en diffusion publique ; les entrepreneurs "
                 "individuels et les unités non diffusibles restent anonymes.",
                 "Names are only shown for companies with public dissemination; sole proprietors and "
                 "non-disclosable units stay anonymous."),
    "hyp.sans_defaillance": ("Les statistiques officielles de défaillances (Banque de France) n'ont pas été jointes : "
                             "aucun fichier exploitable par secteur et département n'est publié sur data.gouv.fr.",
                             "Official business-failure statistics (Banque de France) were not joined: no usable "
                             "file by sector and department is published on data.gouv.fr."),

    # ------------------------------------------------------------ tableau de bord
    "p.tableau.surtitre": ("3 · Vue d'ensemble", "3 · Overview"),
    "p.tableau.titre": ("Tableau de bord du risque", "Risk dashboard"),
    "p.tableau.intro": ("Exercices clos en {annee} pour {territoire}, comparés à l'année précédente et à la France "
                        "entière (mêmes filtres de secteur et de taille).",
                        "Financial years closed in {annee} for {territoire}, compared with the previous year and "
                        "with the whole of France (same sector and size filters)."),
    "p.tableau.niveaux_t": ("{pct} des entreprises sont en risque élevé ou critique en {annee}",
                            "{pct} of companies are at high or critical risk in {annee}"),
    "p.tableau.niveaux_aide": ("Niveaux de risque : faible < 25, modéré < 45, élevé < 65, critique ≥ 65.",
                               "Risk levels: low < 25, moderate < 45, high < 65, critical ≥ 65."),
    "p.tableau.secteurs_t": ("{secteur} : le score moyen le plus élevé", "{secteur}: the highest average score"),
    "p.tableau.secteurs_aide": ("Score moyen par secteur (dernier exercice de la période) ; la ligne pointillée est la moyenne.",
                                "Average score by sector (latest year of the period); the dotted line is the average."),
    "p.tableau.lecture": ("Les pastilles rouges signalent une dégradation (hausse d'un indicateur de risque), les "
                          "vertes une amélioration.",
                          "Red pills flag a deterioration (rise in a risk indicator), green ones an improvement."),
    "p.tableau.alertes_t": ("Plus fortes dégradations", "Largest deteriorations"),
    "p.tableau.alertes_bouton": ("Voir toutes les alertes →", "See all alerts →"),

    # ------------------------------------------------------------ tendances
    "p.tendances.surtitre": ("4 · Tendances", "4 · Trends"),
    "p.tendances.titre": ("Comment la santé financière évolue-t-elle ?", "How is financial health changing?"),
    "p.tendances.intro": ("Évolution des indicateurs d'une année de clôture à l'autre, pour la sélection.",
                          "Change in indicators from one closing year to the next, for the selection."),
    "p.tendances.multiples_t": ("Marge, pertes, endettement et délais : l'évolution de chaque indicateur",
                                "Margin, losses, debt and payment days: how each indicator moves"),
    "p.tendances.multiples_aide": ("Chaque petit graphique a sa propre échelle : comparez les pentes, pas les hauteurs.",
                                   "Each small chart has its own scale: compare slopes, not heights."),
    "p.tendances.scores_t": ("Niveaux de risque par année : {phrase}", "Risk levels by year: {phrase}"),
    "p.tendances.scores_hausse": ("la part en risque élevé ou critique gagne {d} points entre {debut} et {fin}",
                                  "the high/critical share gains {d} points between {debut} and {fin}"),
    "p.tendances.scores_baisse": ("la part en risque élevé ou critique perd {d} points entre {debut} et {fin}",
                                  "the high/critical share loses {d} points between {debut} and {fin}"),
    "p.tendances.scores_aide": ("Répartition des exercices de chaque année par niveau de risque. Le modèle utilise les "
                                "comptes de l'année : une baisse peut aussi venir d'entreprises fragiles qui ne déposent plus leurs comptes.",
                                "Breakdown of each year's accounts by risk level. The model uses that year's accounts: a "
                                "fall can also come from fragile companies that stop filing accounts."),
    "p.tendances.cessation_t": ("Taux de cessation à 24 mois selon l'année de clôture",
                                "24-month closure rate by closing year"),
    "p.tendances.cessation_aide": ("Observé seulement pour les exercices clos jusqu'en 2022 (24 mois de recul).",
                                   "Only observed for years closed up to 2022 (24 months of hindsight)."),
    "p.tendances.tableau": ("Synthèse annuelle", "Annual summary"),

    # ------------------------------------------------------------ portefeuille
    "p.portefeuille.surtitre": ("5 · Portefeuille", "5 · Portfolio"),
    "p.portefeuille.titre": ("Portefeuille clients", "Client portfolio"),
    "p.portefeuille.intro": ("Toutes les entreprises de la sélection, de la plus risquée à la moins risquée (dernier "
                             "exercice). Recherchez un nom ou un SIREN, puis sélectionnez une ligne pour ouvrir la fiche.",
                             "All companies in the selection, from riskiest to least risky (latest year). Search a "
                             "name or a SIREN, then select a row to open its sheet."),
    "p.portefeuille.recherche": ("🔎 Rechercher une entreprise", "🔎 Search a company"),
    "p.portefeuille.recherche_aide": ("Nom ou SIREN", "Name or SIREN"),
    "p.portefeuille.affichees": ("Entreprises affichées", "Companies shown"),
    "p.portefeuille.ouvrir": ("Ouvrir la fiche de {nom} →", "Open the sheet of {nom} →"),
    "p.portefeuille.cliquer": ("👆 Sélectionnez une ligne (case à gauche) pour ouvrir la fiche.",
                               "👆 Select a row (box on the left) to open its sheet."),
    "p.portefeuille.exporter": ("⬇️ Exporter la sélection (CSV)", "⬇️ Export selection (CSV)"),
    "p.portefeuille.limite": ("Affichage limité aux 5 000 entreprises les plus risquées.",
                              "Display limited to the 5,000 riskiest companies."),

    # ------------------------------------------------------------ fiche
    "p.fiche.surtitre": ("6 · Fiche client", "6 · Client sheet"),
    "p.fiche.titre": ("Fiche entreprise", "Company sheet"),
    "p.fiche.intro": ("Ratios de l'entreprise année par année, comparés à la médiane de son secteur, et "
                      "explication de son score.",
                      "Company ratios year by year, compared with its sector median, and explanation of its score."),
    "p.fiche.choisir": ("Entreprise (nom ou SIREN)", "Company (name or SIREN)"),
    "p.fiche.infos": ("Identité", "Identity"),
    "p.fiche.creation": ("Création", "Created"), "p.fiche.taille": ("Effectif", "Headcount"),
    "p.fiche.statut": ("Statut Sirene", "Sirene status"),
    "p.fiche.active": ("Active", "Active"), "p.fiche.cessee": ("Cessée le {date}", "Closed on {date}"),
    "p.fiche.score_t": ("Score de risque {annee}", "Risk score {annee}"),
    "p.fiche.proba": ("Probabilité de cessation à 24 mois : {p}", "24-month closure probability: {p}"),
    "p.fiche.ratios_t": ("Ratios clés face à la médiane du secteur", "Key ratios versus sector median"),
    "p.fiche.ratios_aide": ("Trait plein : l'entreprise ; pointillés : médiane des entreprises du même secteur.",
                            "Solid line: the company; dotted: median of companies in the same sector."),
    "p.fiche.shap_t": ("Ce qui pousse le score vers le haut (rouge) ou vers le bas (vert)",
                       "What pushes the score up (red) or down (green)"),
    "p.fiche.shap_aide": ("Contributions SHAP du modèle pour le dernier exercice : plus la barre est longue, plus le "
                          "ratio pèse dans le score.",
                          "Model SHAP contributions for the latest year: the longer the bar, the more the ratio "
                          "weighs on the score."),
    "p.fiche.signaux_t": ("Signaux d'alerte", "Warning signs"),
    "p.fiche.aucun_signal": ("Aucun signal d'alerte sur le dernier exercice.", "No warning sign on the latest year."),
    "p.fiche.simuler": ("Simuler une amélioration →", "Simulate an improvement →"),
    "signal.fp": ("Fonds propres négatifs : les pertes cumulées dépassent le capital.",
                  "Negative equity: accumulated losses exceed capital."),
    "signal.perte": ("Exercice en perte ({v}).", "Loss-making year ({v})."),
    "signal.ca": ("Chiffre d'affaires en baisse de {v} sur un an.", "Turnover down {v} year on year."),
    "signal.liquidite": ("Liquidité faible ({v}) : l'actif à court terme couvre mal les dettes à court terme.",
                         "Low liquidity ({v}): short-term assets barely cover short-term debt."),
    "signal.endettement": ("Endettement élevé ({v} des fonds propres).", "High debt ({v} of equity)."),
    "signal.delai": ("Délai clients long ({v} jours) : risque de tension de trésorerie.",
                     "Long customer payment days ({v} days): cash-flow strain risk."),

    # ------------------------------------------------------------ territoires
    "p.territoires.surtitre": ("7 · Secteurs & territoires", "7 · Sectors & territories"),
    "p.territoires.titre": ("Où se concentre le risque ?", "Where is risk concentrated?"),
    "p.territoires.intro": ("Comparaison des départements, régions et secteurs sur le dernier exercice de chaque entreprise.",
                            "Comparison of departments, regions and sectors on each company's latest year."),
    "p.territoires.mesure": ("Indicateur", "Indicator"),
    "p.territoires.carte_t": ("{dep} arrive en tête des départements de métropole ({val})",
                              "{dep} ranks first among mainland departments ({val})"),
    "p.territoires.carte_aide": ("Départements de métropole ayant au moins 30 entreprises dans l'échantillon ; "
                                 "survolez un département pour le détail.",
                                 "Mainland departments with at least 30 companies in the sample; hover for details."),
    "p.territoires.classement_t": ("Les 15 départements les plus exposés", "The 15 most exposed departments"),
    "p.territoires.secteurs_t": ("Classement des secteurs", "Sector ranking"),
    "p.territoires.heatmap_t": ("Score moyen par secteur et par région", "Average score by sector and region"),
    "p.territoires.heatmap_aide": ("Cases vides : moins de 30 entreprises. Les cases les plus foncées signalent un "
                                   "risque élevé.",
                                   "Empty cells: fewer than 30 companies. The darkest cells signal high risk."),
    "p.territoires.drill": ("Exploration : région → départements → entreprises", "Drill-down: region → departments → companies"),
    "p.territoires.drill_dep_t": ("Départements de {region} classés par score moyen",
                                  "Departments of {region} ranked by average score"),
    "p.territoires.drill_ent_t": ("Entreprises les plus risquées de {dep}", "Riskiest companies in {dep}"),

    # ------------------------------------------------------------ benchmark
    "p.benchmark.surtitre": ("8 · Benchmark", "8 · Benchmark"),
    "p.benchmark.titre": ("Comparer des secteurs, des régions ou des tailles", "Compare sectors, regions or sizes"),
    "p.benchmark.intro": ("Choisissez jusqu'à quatre groupes : chaque indicateur est exprimé en indice, France = 100.",
                          "Choose up to four groups: each indicator is shown as an index, France = 100."),
    "p.benchmark.dimension": ("Comparer par", "Compare by"),
    "p.benchmark.groupes": ("Groupes", "Groups"),
    "p.benchmark.dim_section": ("Secteur", "Sector"), "p.benchmark.dim_region": ("Région", "Region"),
    "p.benchmark.dim_taille": ("Effectif", "Headcount"),
    "p.benchmark.indices_t": ("Profil de risque comparé (France = 100)", "Compared risk profile (France = 100)"),
    "p.benchmark.indices_aide": ("Au-dessus de 100, le groupe est plus exposé que la moyenne nationale (sauf marge "
                                 "EBE : au-dessus de 100, plus rentable).",
                                 "Above 100, the group is more exposed than the national average (except EBITDA "
                                 "margin: above 100 means more profitable)."),
    "p.benchmark.evolution_t": ("Score moyen par année", "Average score by year"),
    "p.benchmark.tableau": ("Valeurs détaillées", "Detailed values"),

    # ------------------------------------------------------------ modèle
    "p.modele.surtitre": ("9 · Apprentissage automatique", "9 · Machine learning"),
    "p.modele.titre": ("Modèle de risque de cessation", "Closure risk model"),
    "p.modele.intro": ("Trois modèles prédisent si une entreprise cessera son activité dans les 24 mois suivant la "
                       "clôture de ses comptes. Apprentissage sur les exercices 2020-2021, test sur 2022 (jamais vus).",
                       "Three models predict whether a company will close within 24 months of its closing date. "
                       "Trained on 2020-2021 financial years, tested on 2022 (never seen)."),
    "p.modele.donnees": ("Jeu d'apprentissage", "Training set"), "p.modele.test": ("Jeu de test", "Test set"),
    "p.modele.taux": ("Taux de cessation observé", "Observed closure rate"),
    "p.modele.retenu": ("Modèle retenu", "Selected model"),
    "p.modele.comparaison_t": ("{modele} obtient la meilleure précision moyenne (AUC-PR {v})",
                               "{modele} achieves the best average precision (AUC-PR {v})"),
    "p.modele.comparaison_aide": ("AUC-ROC : capacité à classer une entreprise qui cessera au-dessus d'une entreprise "
                                  "qui continue (0,5 = hasard). AUC-PR : plus exigeante quand les cessations sont rares. "
                                  "Précision et rappel au seuil qui maximise le F1 sur l'apprentissage.",
                                  "ROC AUC: ability to rank a closing company above a continuing one (0.5 = chance). "
                                  "PR AUC: stricter when closures are rare. Precision and recall at the threshold "
                                  "maximising F1 on the training set."),
    "p.modele.roc_t": ("Courbes ROC sur le jeu de test", "ROC curves on the test set"),
    "p.modele.roc_aide": ("Plus la courbe s'écarte de la diagonale (hasard), meilleur est le modèle.",
                          "The further the curve is from the diagonal (chance), the better the model."),
    "p.modele.confusion_t": ("Matrice de confusion du modèle retenu ({rappel} des cessations détectées)",
                             "Confusion matrix of the selected model ({rappel} of closures detected)"),
    "p.modele.confusion_aide": ("Lignes : situation réelle ; colonnes : prédiction au seuil retenu.",
                                "Rows: actual outcome; columns: prediction at the chosen threshold."),
    "p.modele.shap_t": ("{var} est la variable qui pèse le plus dans les prédictions",
                        "{var} is the variable that weighs most in the predictions"),
    "p.modele.shap_aide": ("Chaque point est une entreprise du jeu de test. À droite de zéro, la variable augmente "
                           "le risque ; la couleur indique si sa valeur est basse (bleu) ou haute (rose).",
                           "Each dot is a test-set company. Right of zero, the variable increases risk; the colour "
                           "shows whether its value is low (blue) or high (pink)."),
    "p.modele.importances_t": ("Importance des variables (modèle retenu)", "Feature importance (selected model)"),
    "p.modele.limites": ("Limites du modèle", "Model limitations"),
    "p.modele.l1": ("La cessation inclut des fermetures volontaires : le modèle mesure un risque d'arrêt d'activité, "
                    "pas uniquement une défaillance.",
                    "Closures include voluntary ones: the model measures a risk of ceasing trading, not only failure."),
    "p.modele.l2": ("Les entreprises qui ne déposent plus leurs comptes sortent de l'échantillon : le risque réel "
                    "est probablement sous-estimé.",
                    "Companies that stop filing accounts leave the sample: actual risk is probably underestimated."),
    "p.modele.l3": ("Le score est un outil d'aide à la décision, à compléter par une analyse humaine.",
                    "The score is a decision-support tool, to be complemented by human analysis."),

    # ------------------------------------------------------------ simulateur
    "p.simulateur.surtitre": ("10 · Simulateur", "10 · Simulator"),
    "p.simulateur.titre": ("Simulateur what-if", "What-if simulator"),
    "p.simulateur.intro": ("Partez d'une entreprise réelle, modifiez ses ratios et observez l'effet sur la probabilité "
                           "de cessation calculée par le modèle retenu.",
                           "Start from a real company, change its ratios and see the effect on the closure "
                           "probability computed by the selected model."),
    "p.simulateur.depart": ("Entreprise de départ", "Starting company"),
    "p.simulateur.reglages": ("Hypothèses", "Assumptions"),
    "p.simulateur.reinit": ("Revenir aux valeurs réelles", "Back to actual values"),
    "p.simulateur.avant": ("Situation réelle", "Actual situation"),
    "p.simulateur.apres": ("Situation simulée", "Simulated situation"),
    "p.simulateur.effet": ("Effet de chaque hypothèse sur le score", "Effect of each assumption on the score"),
    "p.simulateur.effet_aide": ("Variation du score quand on applique une seule hypothèse à la fois.",
                                "Score change when applying one assumption at a time."),
    "p.simulateur.verdict_baisse": ("Ces hypothèses font baisser le score de {d} points : niveau {niveau}.",
                                    "These assumptions lower the score by {d} points: {niveau} level."),
    "p.simulateur.verdict_hausse": ("Ces hypothèses font monter le score de {d} points : niveau {niveau}.",
                                    "These assumptions raise the score by {d} points: {niveau} level."),

    # ------------------------------------------------------------ segmentation
    "p.segmentation.surtitre": ("11 · Segmentation", "11 · Segmentation"),
    "p.segmentation.titre": ("Profils financiers types", "Typical financial profiles"),
    "p.segmentation.intro": ("Les entreprises sont regroupées en profils homogènes (k-means sur les ratios "
                             "standardisés du dernier exercice).",
                             "Companies are grouped into homogeneous profiles (k-means on standardised ratios of "
                             "the latest year)."),
    "p.segmentation.k": ("Nombre de profils", "Number of profiles"),
    "p.segmentation.nuage_t": ("Carte des profils (projection en deux dimensions)", "Profile map (two-dimensional projection)"),
    "p.segmentation.nuage_aide": ("Chaque point est une entreprise ; deux points proches ont des ratios semblables.",
                                  "Each dot is a company; two close dots have similar ratios."),
    "p.segmentation.profils_t": ("Le profil « {nom} » présente le score moyen le plus élevé ({v})",
                                 "The “{nom}” profile has the highest average score ({v})"),
    "p.segmentation.profils_aide": ("Médiane des ratios de chaque profil ; score et taux de cessation observés.",
                                    "Median ratios of each profile; observed score and closure rate."),
    "seg.fragile": ("Fragiles", "Fragile"), "seg.endettees": ("Endettées", "Highly indebted"),
    "seg.rentables": ("Rentables", "Profitable"), "seg.liquides": ("Très liquides", "Highly liquid"),
    "seg.croissance": ("En croissance", "Growing"), "seg.repli": ("En repli", "Shrinking"),
    "seg.delais": ("Délais longs", "Long payment days"), "seg.standard": ("Standard", "Standard"),

    # ------------------------------------------------------------ alertes
    "p.alertes.surtitre": ("12 · Alertes & rapports", "12 · Alerts & reports"),
    "p.alertes.titre": ("Alertes et anomalies", "Alerts and anomalies"),
    "p.alertes.intro": ("Entreprises dont la situation se dégrade nettement d'un exercice à l'autre, et territoires "
                        "ou secteurs dont le risque s'écarte de la norme.",
                        "Companies whose situation deteriorates sharply from one year to the next, and territories "
                        "or sectors whose risk departs from the norm."),
    "p.alertes.nb": ("Alertes", "Alerts"),
    "p.alertes.saut": ("Score +15 pts ou plus", "Score +15 pts or more"),
    "p.alertes.fp": ("Passage en fonds propres négatifs", "Turned to negative equity"),
    "p.alertes.ca": ("CA en baisse de 30 % ou plus", "Turnover down 30% or more"),
    "p.alertes.liste_t": ("Entreprises à surveiller ({annee})", "Companies to watch ({annee})"),
    "p.alertes.motifs": ("Motifs", "Reasons"),
    "p.alertes.anomalies_t": ("Départements atypiques (score moyen à plus de 2 écarts-types)",
                              "Atypical departments (average score more than 2 standard deviations away)"),
    "p.alertes.aucune_anomalie": ("Aucun département atypique pour cette sélection.",
                                  "No atypical department for this selection."),
    "p.alertes.rapport": ("⬇️ Télécharger le rapport d'alertes (CSV)", "⬇️ Download alert report (CSV)"),
    "motif.saut_score": ("score en forte hausse", "sharp score increase"),
    "motif.fonds_propres_negatifs": ("fonds propres devenus négatifs", "equity turned negative"),
    "motif.chute_ca": ("chute du CA", "turnover drop"),

    # ------------------------------------------------------------ recommandations
    "p.reco.surtitre": ("13 · Recommandations", "13 · Recommendations"),
    "p.reco.titre": ("Constats, implications et actions", "Findings, implications and actions"),
    "p.reco.intro": ("Constats recalculés à partir des filtres en cours, puis implications et recommandations "
                     "priorisées.",
                     "Findings recomputed from the current filters, then implications and prioritised "
                     "recommendations."),
    "p.reco.constats": ("Constats chiffrés", "Evidence-based findings"),
    "p.reco.implications": ("Implications", "Implications"),
    "p.reco.actions": ("Recommandations priorisées", "Prioritised recommendations"),
    "p.reco.levier": ("Levier", "Lever"), "p.reco.suivi": ("Indicateur de suivi", "Monitoring indicator"),
    "p.reco.haute": ("Haute", "High"), "p.reco.moyenne": ("Moyenne", "Medium"), "p.reco.suivre": ("Suivi", "Monitor"),
    "p.reco.export": ("⬇️ Télécharger les constats (CSV)", "⬇️ Download findings (CSV)"),
    "ins.risque_t": ("{pct} des entreprises sont en risque élevé ou critique ({sens} de {d} pt en un an)",
                     "{pct} of companies are at high or critical risk ({sens} {d} pt in one year)"),
    "ins.hausse": ("en hausse", "up"), "ins.baisse": ("en baisse", "down"),
    "ins.risque_p": ("Score moyen {score}/100 en {annee} ; taux de cessation observé à 24 mois : {cess}.",
                     "Average score {score}/100 in {annee}; observed 24-month closure rate: {cess}."),
    "ins.secteur_t": ("{secteur} : score moyen {v}, le plus élevé des secteurs", "{secteur}: average score {v}, the highest of all sectors"),
    "ins.secteur_p": ("Moyenne tous secteurs : {moy}. Suivent : {suivants}.", "All-sector average: {moy}. Next: {suivants}."),
    "ins.territoire_t": ("{dep} : {pct} d'entreprises en risque élevé ou critique", "{dep}: {pct} of companies at high or critical risk"),
    "ins.territoire_p": ("Contre {nat} en moyenne sur les départements comparables.", "Versus {nat} on average across comparable departments."),
    "ins.fp_t": ("{pct} des entreprises ont des fonds propres négatifs", "{pct} of companies have negative equity"),
    "ins.fp_p": ("Leur taux de cessation à 24 mois est {ratio} fois celui des autres ({a} contre {b}).",
                 "Their 24-month closure rate is {ratio} times that of the others ({a} versus {b})."),
    "ins.taille_t": ("Les très petites entreprises (0 salarié) ont le score moyen le plus élevé ({v})",
                     "Very small companies (no employees) have the highest average score ({v})"),
    "ins.taille_p": ("Contre {v} pour les entreprises de 50 salariés et plus.", "Versus {v} for companies with 50+ employees."),
    "ins.modele_t": ("Le modèle repère {rappel} des cessations en ne signalant que {part} des entreprises",
                     "The model catches {rappel} of closures while flagging only {part} of companies"),
    "ins.modele_p": ("{modele}, AUC-ROC {auc} sur des exercices jamais vus à l'apprentissage.",
                     "{modele}, ROC AUC {auc} on financial years never seen during training."),
    "ins.alertes_t": ("{n} entreprises montrent une dégradation nette sur le dernier exercice",
                      "{n} companies show a sharp deterioration on the latest year"),
    "ins.alertes_p": ("Dont {fp} passages en fonds propres négatifs et {saut} hausses de score de 15 points ou plus.",
                      "Including {fp} switches to negative equity and {saut} score rises of 15 points or more."),
    "imp.1": ("Le risque est concentré : un suivi ciblé des secteurs et départements les plus exposés est plus "
              "efficace qu'une surveillance uniforme.",
              "Risk is concentrated: targeted monitoring of the most exposed sectors and departments is more "
              "effective than uniform surveillance."),
    "imp.2": ("Les fonds propres négatifs et la faible liquidité sont des signaux précoces : ils doivent déclencher "
              "une revue avant tout nouvel engagement.",
              "Negative equity and low liquidity are early signals: they should trigger a review before any new "
              "commitment."),
    "imp.3": ("Les plus petites structures cumulent fragilité et manque d'information (comptes confidentiels) : "
              "il faut compléter les comptes par d'autres sources (historique de paiement, échanges directs).",
              "The smallest firms combine fragility and lack of information (confidential accounts): accounts must "
              "be complemented by other sources (payment history, direct contact)."),
    "rec.1_t": ("Placer en surveillance renforcée les entreprises en risque critique", "Put critical-risk companies under enhanced monitoring"),
    "rec.1_l": ("Revue trimestrielle, réduction des encours non garantis, demande de garanties.",
                "Quarterly review, reduction of unsecured exposure, request for guarantees."),
    "rec.1_k": ("Part des entreprises en risque critique", "Share of critical-risk companies"),
    "rec.2_t": ("Déclencher une alerte automatique sur les fonds propres négatifs", "Trigger an automatic alert on negative equity"),
    "rec.2_l": ("Contrôle à chaque dépôt de comptes ; accompagnement (renforcement des fonds propres, médiation du crédit).",
                "Check at each account filing; support (equity strengthening, credit mediation)."),
    "rec.2_k": ("Nombre de passages en fonds propres négatifs", "Number of switches to negative equity"),
    "rec.3_t": ("Adapter les limites de crédit par secteur", "Adjust credit limits by sector"),
    "rec.3_l": ("Limites et délais de paiement modulés selon le score moyen du secteur et sa tendance.",
                "Limits and payment terms adjusted to the sector's average score and its trend."),
    "rec.3_k": ("Score moyen par secteur", "Average score by sector"),
    "rec.4_t": ("Cibler l'accompagnement sur les départements atypiques", "Target support on atypical departments"),
    "rec.4_l": ("Actions avec les réseaux locaux (CCI, collectivités) là où la part d'entreprises en risque est la plus forte.",
                "Actions with local networks (chambers of commerce, local authorities) where the at-risk share is highest."),
    "rec.4_k": ("Part en risque élevé ou critique par département", "High/critical share by department"),
    "rec.5_t": ("Raccourcir les délais clients des entreprises fragiles", "Shorten customer payment days of fragile firms"),
    "rec.5_l": ("Affacturage, relances systématiques, respect des délais légaux de paiement.",
                "Factoring, systematic reminders, compliance with legal payment terms."),
    "rec.5_k": ("Délai clients médian", "Median customer payment days"),
    "rec.6_t": ("Réentraîner et contrôler le modèle chaque année", "Retrain and monitor the model every year"),
    "rec.6_l": ("Nouveau test temporel à chaque millésime, suivi de l'AUC et du taux de fausses alertes.",
                "New temporal test for each vintage, tracking of AUC and false-alarm rate."),
    "rec.6_k": ("AUC-ROC et rappel sur le dernier millésime", "ROC AUC and recall on the latest vintage"),

    # ------------------------------------------------------------ méthodologie
    "p.methodo.surtitre": ("14 · À propos", "14 · About"),
    "p.methodo.titre": ("Méthodologie et définitions", "Methodology and definitions"),
    "p.methodo.intro": ("Définition des indicateurs, du score et du modèle ; organisation du projet.",
                        "Definitions of indicators, score and model; project organisation."),
    "p.methodo.definitions": ("Définitions", "Definitions"),
    "p.methodo.formule": ("Définition", "Definition"),
    "def.score": ("100 × p / (p + p̄), où p est la probabilité de cessation prédite et p̄ le taux moyen observé : "
                  "50 = risque moyen.",
                  "100 × p / (p + p̄), where p is the predicted closure probability and p̄ the observed average rate: "
                  "50 = average risk."),
    "def.niveaux": ("Faible < 25 ≤ modéré < 45 ≤ élevé < 65 ≤ critique.", "Low < 25 ≤ moderate < 45 ≤ high < 65 ≤ critical."),
    "def.cessation": ("Part des exercices suivis d'une cessation Sirene dans les 24 mois.",
                      "Share of financial years followed by a Sirene closure within 24 months."),
    "def.marge_ebe": ("EBE / chiffre d'affaires × 100 (médiane).", "EBITDA / turnover × 100 (median)."),
    "def.endettement": ("Dettes financières / fonds propres × 100 (médiane).", "Financial debt / equity × 100 (median)."),
    "def.liquidite": ("Actif circulant / dettes à court terme (médiane).", "Current assets / current liabilities (median)."),
    "def.fp": ("Autonomie financière (fonds propres / total du bilan) négative.", "Negative equity ratio (equity / total assets)."),
    "def.delai": ("Créances clients / CA × 365 (médiane).", "Trade receivables / turnover × 365 (median)."),
    "def.alerte": ("Score en hausse de 15 points ou plus, passage en fonds propres négatifs ou CA en baisse de 30 % ou plus.",
                   "Score up 15 points or more, switch to negative equity or turnover down 30% or more."),
    "p.methodo.methodes": ("Méthodes", "Methods"),
    "p.methodo.m1": ("Validation temporelle : apprentissage 2020-2021, test 2022 ; seuil de décision choisi sur "
                     "l'apprentissage (F1 maximal).",
                     "Temporal validation: training 2020-2021, test 2022; decision threshold chosen on training "
                     "(maximum F1)."),
    "p.methodo.m2": ("Déséquilibre des classes traité par pondération (class_weight, scale_pos_weight).",
                     "Class imbalance handled by weighting (class_weight, scale_pos_weight)."),
    "p.methodo.m3": ("Segmentation : k-means sur six ratios standardisés, projection par analyse en composantes principales.",
                     "Segmentation: k-means on six standardised ratios, projection by principal component analysis."),
    "p.methodo.m4": ("Anomalies : z-score des départements sur le score moyen (|z| > 2).",
                     "Anomalies: department z-score on average score (|z| > 2)."),
    "p.methodo.structure": ("Organisation du code", "Code organisation"),
    "p.methodo.reproduire": ("Reproduire l'analyse", "Reproduce the analysis"),

    # ------------------------------------------------------------ visuels supplémentaires
    "g.autres": ("Autres", "Other"), "g.exercices": ("Exercices", "Financial years"),
    "g.modele": ("Modèle", "Model"), "g.parfait": ("Calibration parfaite", "Perfect calibration"),
    "g.part_entreprises": ("Part des entreprises", "Share of companies"),
    "g.precision": ("Précision", "Precision"), "g.rappel": ("Rappel", "Recall"),
    "g.proba_predite": ("Probabilité prédite", "Predicted probability"),
    "g.taux_observe": ("Taux observé", "Observed rate"),
    "g.score_final": ("Score de l'entreprise", "Company score"), "g.score_moyen": ("Score moyen", "Average score"),
    "p.accueil.a_risque": ("à risque", "at risk"),
    "p.accueil.carte_t": ("Part d'entreprises à risque par département", "Share of at-risk companies by department"),
    "p.accueil.cessation_t": ("Environ 4 % des entreprises cessent leur activité dans les deux ans",
                              "About 4% of companies close within two years"),
    "p.accueil.en_savoir_plus": ("En savoir plus : public, questions, parcours", "Learn more: audience, questions, path"),
    "p.alertes.treemap_t": ("{secteur} concentre le plus d'alertes", "{secteur} has the most alerts"),
    "p.donnees.publics": ("Comptes publics", "Public accounts"),
    "p.donnees.confidentiels": ("Partiellement confidentiels", "Partially confidential"),
    "p.donnees.couverture_t": ("Environ 70 000 exercices par année, dont près d'un tiers partiellement confidentiels",
                               "About 70,000 financial years per year, nearly a third partially confidential"),
    "p.donnees.correlations_t": ("Corrélations (Spearman) entre les ratios et le score de risque",
                                 "Spearman correlations between ratios and the risk score"),
    "p.donnees.entonnoir_t": ("Des bilans bruts aux {n} exercices analysés", "From raw balance sheets to {n} analysed financial years"),
    "p.donnees.entonnoir_aide": ("Lecture via l'API → un bilan par entreprise et par an → échantillon de 120 000 entreprises "
                                 "→ jointure Sirene et suppression des comptes vides.",
                                 "API read → one balance sheet per company and year → sample of 120,000 companies → "
                                 "Sirene join and removal of empty accounts."),
    "p.donnees.f_lus": ("Bilans lus (API)", "Balance sheets read (API)"),
    "p.donnees.f_dedoublonnes": ("Sans doublons", "Deduplicated"),
    "p.donnees.f_echantillon": ("Échantillon", "Sample"), "p.donnees.f_nettoyes": ("Nettoyés et joints", "Cleaned and joined"),
    "p.fiche.radar_t": ("Position de l'entreprise dans son secteur (centiles)", "Company position within its sector (percentiles)"),
    "p.fiche.radar_aide": ("100 = meilleure entreprise du secteur sur ce critère, 50 = médiane.",
                           "100 = best company of the sector on this criterion, 50 = median."),
    "p.methodo.en_ligne": ("Application en ligne", "Online app"),
    "p.methodo.pipeline_t": ("De l'API au score : la chaîne de traitement", "From the API to the score: the pipeline"),
    "p.methodo.n_api": ("API data.gouv.fr", "data.gouv.fr API"), "p.methodo.n_ratios": ("Ratios INPI", "INPI ratios"),
    "p.methodo.n_sirene": ("Sirene (DuckDB)", "Sirene (DuckDB)"), "p.methodo.n_nettoyage": ("Nettoyage", "Cleaning"),
    "p.methodo.n_comptes": ("Exercices analysés", "Analysed years"), "p.methodo.n_modele": ("3 modèles ML", "3 ML models"),
    "p.methodo.n_score": ("Score 0-100", "0-100 score"), "p.methodo.n_app": ("Application", "App"),
    "p.modele.pr_t": ("Courbe précision-rappel", "Precision-recall curve"),
    "p.modele.calibration_t": ("Calibration : probabilités prédites et taux observés", "Calibration: predicted vs observed"),
    "p.modele.histo_t": ("Les entreprises qui cessent ont des scores plus élevés", "Closing companies have higher scores"),
    "p.modele.trois_aide": ("Précision-rappel : utile quand les cessations sont rares. Calibration : les points proches de la "
                            "diagonale signalent des probabilités fiables. Histogrammes : séparation des deux populations.",
                            "Precision-recall: useful when closures are rare. Calibration: points close to the diagonal mean "
                            "reliable probabilities. Histograms: separation of the two populations."),
    "p.reco.signaux_t": ("{signal} : {v} % de cessations à 24 mois", "{signal}: {v}% closures within 24 months"),
    "p.reco.impact_t": ("Priorités : fréquence du signal et risque associé", "Priorities: signal frequency and associated risk"),
    "p.reco.volume": ("Nombre d'exercices concernés", "Number of financial years concerned"),
    "p.reco.s_fp": ("Fonds propres négatifs", "Negative equity"), "p.reco.s_perte": ("Exercice en perte", "Loss-making year"),
    "p.reco.s_liquidite": ("Liquidité < 1", "Liquidity < 1"), "p.reco.s_endettement": ("Endettement > 200 %", "Debt > 200%"),
    "p.reco.s_ca": ("CA en baisse de 30 % ou plus", "Turnover down 30%+"), "p.reco.s_delai": ("Délai clients > 90 j", "Customer days > 90"),
    "p.tableau.bulles_t": ("Endettement, marge et niveau de risque des entreprises",
                           "Debt, margin and risk level of companies"),
    "p.tableau.bulles_aide": ("Chaque bulle est une entreprise (échantillon de 2 500) ; taille = chiffre d'affaires ; couleur = niveau de risque.",
                              "Each bubble is a company (sample of 2,500); size = turnover; colour = risk level."),
    "p.tendances.migration_t": ("{pct} des entreprises montent d'au moins un niveau de risque entre {a1} et {a2}",
                                "{pct} of companies move up at least one risk level between {a1} and {a2}"),
    "p.tendances.migration_aide": ("Flux des entreprises entre niveaux de risque d'une année à l'autre (mêmes entreprises).",
                                   "Flows of companies between risk levels from one year to the next (same companies)."),
    "p.tendances.secteurs_t": ("Part d'entreprises en perte par secteur et par année", "Share of loss-making companies by sector and year"),
    # ------------------------------------------------------------ visuels complémentaires
    "v.sunburst_t": ("Secteurs et niveaux de risque (8 principaux secteurs)", "Sectors and risk levels (top 8 sectors)"),
    "v.tailles_t": ("Niveaux de risque selon l'effectif salarié", "Risk levels by headcount"),
    "v.violons_marge_t": ("La marge EBE chute nettement avec le niveau de risque", "EBITDA margin drops sharply with risk level"),
    "v.boites_ratios_t": ("Dispersion des principaux ratios après bornage", "Spread of the main ratios after capping"),
    "v.secteurs_100_t": ("Niveaux de risque par secteur — cliquez sur une barre pour filtrer",
                         "Risk levels by sector — click a bar to filter"),
    "v.selection_aide": ("Un clic sur un secteur l'applique comme filtre à toutes les pages.",
                         "Clicking a sector applies it as a filter on every page."),
    "v.reinitialiser_selection": ("Effacer la sélection de secteur", "Clear sector selection"),
    "v.halteres_t": ("Part en risque élevé ou critique : {a1} → {a2} par secteur", "High/critical share: {a1} → {a2} by sector"),
    "v.densite_t": ("Où se concentrent les entreprises : endettement et marge", "Where companies cluster: debt and margin"),
    "v.heatmap_annees_t": ("Part en risque élevé ou critique (%) par secteur et par année", "High/critical share (%) by sector and year"),
    "v.pentes_t": ("Score moyen par région : {a1} → {a2}", "Average score by region: {a1} → {a2}"),
    "v.pf_donut_t": ("Niveaux de risque de la sélection", "Risk levels of the selection"),
    "v.pf_treemap_t": ("Chiffre d'affaires exposé (risque élevé ou critique) par secteur", "Turnover at risk (high or critical) by sector"),
    "v.pf_histo_t": ("Distribution des scores (50 = risque moyen)", "Score distribution (50 = average risk)"),
    "v.regions_100_t": ("Niveaux de risque par région — cliquez pour filtrer", "Risk levels by region — click to filter"),
    "v.selection_region_aide": ("Un clic sur une région l'applique comme filtre à toutes les pages.",
                                "Clicking a region applies it as a filter on every page."),
    "v.boites_regions_t": ("Dispersion des scores par région", "Score spread by region"),
    "v.bench_radar_t": ("Profil comparé (indice France = 100, ramené sur 100)", "Compared profile (France = 100 index, rescaled)"),
    "v.bench_100_t": ("Niveaux de risque des groupes comparés", "Risk levels of the compared groups"),
    "v.bench_boites_t": ("Dispersion des scores dans chaque groupe", "Score spread within each group"),
    "v.gain_t": ("Courbe de gain : part des cessations repérées selon la part d'entreprises contrôlées",
                 "Gain curve: share of closures caught by share of companies reviewed"),
    "v.seuil_libelle": ("Part des entreprises signalées (les plus risquées)", "Share of companies flagged (riskiest)"),
    "v.seuil_t": ("En signalant {part} % des entreprises : {rappel} des cessations repérées, précision {precision}",
                  "Flagging {part}% of companies: {rappel} of closures caught, precision {precision}"),
    "v.sim_histo_t": ("Position de l'entreprise parmi toutes les entreprises de la même année",
                      "Company position among all companies of the same year"),
    "v.seg_radar_t": ("Profil de chaque segment (centiles médians)", "Profile of each segment (median percentiles)"),
    "v.seg_cessation_t": ("Taux de cessation observé par segment", "Observed closure rate by segment"),
    "v.seg_paralleles_t": ("Coordonnées parallèles : ratios et score de 1 500 entreprises",
                           "Parallel coordinates: ratios and score of 1,500 companies"),
    "v.pareto_t": ("Pareto des alertes par secteur (part cumulée au-dessus des barres)",
                   "Pareto of alerts by sector (cumulative share above bars)"),
    "v.alertes_regions_t": ("Alertes par région", "Alerts by region"),
    "v.variations_t": ("Ampleur des hausses de score chez les entreprises en alerte", "Size of score increases among alerted companies"),
    "v.reco_liquidite_t": ("Ratio de liquidité selon le niveau de risque : peu discriminant seul",
                           "Liquidity ratio by risk level: weakly discriminating on its own"),
    "v.reco_autonomie_t": ("L'autonomie financière médiane passe de 42 % (faible) à 13 % (critique)",
                           "Median equity ratio falls from 42% (low) to 13% (critical)"),
    "v.fiche_historique_t": ("Score de l'entreprise année par année, face à son secteur et à la France",
                             "Company score year by year, versus its sector and France"),
    "v.echelle_t": ("Lecture du score : 50 = probabilité égale au taux moyen ({p})", "Reading the score: 50 = probability equal to the average rate ({p})"),
    "v.decoupage_t": ("Apprentissage (2020-2021) et test (2022) : environ 4 % de cessations", "Training (2020-2021) and test (2022): about 4% closures"),
    "v.pf_tailles_t": ("Scores par effectif salarié", "Scores by headcount"),
    "v.pf_critiques_t": ("Secteurs comptant le plus d'entreprises critiques", "Sectors with the most critical companies"),
    "v.sim_p_t": ("Probabilité de cessation à 24 mois", "24-month closure probability"),
    "v.seg_donut_t": ("Taille des profils", "Profile sizes"),
    "v.seg_boites_t": ("Dispersion des scores par profil", "Score spread by profile"),
    "v.motifs_t": ("Motifs des alertes", "Alert reasons"),
    "v.alertes_tailles_t": ("Niveaux de risque des entreprises en alerte, par effectif", "Risk levels of alerted companies, by headcount"),
    "v.reco_volumes_t": ("Nombre d'exercices concernés par chaque signal", "Number of financial years concerned by each signal"),
    "v.bench_halteres_t": ("Score moyen des groupes : {a1} → {a2}", "Average score of the groups: {a1} → {a2}"),
    "g.part_controlee": ("Part des entreprises contrôlées", "Share of companies reviewed"),
    "g.cessations_captees": ("Part des cessations repérées", "Share of closures caught"),
    # ------------------------------------------------------------ graphiques
    "g.score": ("Score de risque", "Risk score"),
    "g.entreprises": ("Entreprises", "Companies"),
    "g.hasard": ("Hasard", "Chance"),
    "g.faux_positifs": ("Taux de faux positifs", "False positive rate"),
    "g.vrais_positifs": ("Taux de vrais positifs (rappel)", "True positive rate (recall)"),
    "g.active": ("Active", "Active"), "g.cessation": ("Cessation", "Closure"),
    "g.predit": ("Prédit", "Predicted"), "g.reel": ("Réel", "Actual"),
    "g.valeur_variable": ("Valeur", "Value"), "g.basse": ("basse", "low"), "g.haute": ("haute", "high"),
    "g.impact_shap": ("Effet sur le risque (valeur SHAP)", "Effect on risk (SHAP value)"),
    "g.effet_risque": ("Effet sur le risque", "Effect on risk"),
    "g.axe1": ("Axe 1", "Axis 1"), "g.axe2": ("Axe 2", "Axis 2"),
    "g.moyenne": ("Moyenne", "Average"), "g.manquants": ("Valeurs manquantes (%)", "Missing values (%)"),
    "g.indice": ("Indice (France = 100)", "Index (France = 100)"),
}

CODIFICATIONS: dict[str, dict] = {
    "section": {
        "A": ("Agriculture", "Agriculture"), "B": ("Industries extractives", "Mining"),
        "C": ("Industrie manufacturière", "Manufacturing"), "D": ("Énergie", "Energy"),
        "E": ("Eau, déchets", "Water, waste"), "F": ("Construction", "Construction"),
        "G": ("Commerce", "Trade"), "H": ("Transports", "Transport"), "I": ("Hébergement-restauration", "Hotels & restaurants"),
        "J": ("Information-communication", "Information & communication"), "K": ("Finance-assurance", "Finance & insurance"),
        "L": ("Immobilier", "Real estate"), "M": ("Activités spécialisées", "Professional services"),
        "N": ("Services administratifs", "Administrative services"), "O": ("Administration", "Public administration"),
        "P": ("Enseignement", "Education"), "Q": ("Santé, action sociale", "Health & social work"),
        "R": ("Arts, spectacles", "Arts & entertainment"), "S": ("Autres services", "Other services"),
        "T": ("Ménages employeurs", "Households"), "U": ("Extraterritorial", "Extraterritorial"),
    },
    "taille": {"0": ("0 salarié", "No employees"), "1-9": ("1 à 9 salariés", "1-9 employees"),
               "10-49": ("10 à 49 salariés", "10-49 employees"), "50-249": ("50 à 249 salariés", "50-249 employees"),
               "250+": ("250 salariés et plus", "250+ employees")},
    "niveau": {"faible": ("Faible", "Low"), "modere": ("Modéré", "Moderate"), "eleve": ("Élevé", "High"),
               "critique": ("Critique", "Critical")},
    "variable": {
        "log_ca": ("Taille (log du CA)", "Size (log turnover)"), "marge_ebe": ("Marge EBE (%)", "EBITDA margin (%)"),
        "marge_nette": ("Marge nette (%)", "Net margin (%)"), "taux_d_endettement": ("Taux d'endettement (%)", "Debt ratio (%)"),
        "autonomie_financiere": ("Autonomie financière (%)", "Equity ratio (%)"),
        "ratio_de_liquidite": ("Ratio de liquidité", "Liquidity ratio"),
        "poids_bfr_exploitation_sur_ca_jours": ("BFR (jours de CA)", "Working capital (days)"),
        "credit_clients_jours": ("Délai clients (jours)", "Customer days"),
        "credit_fournisseurs_jours": ("Délai fournisseurs (jours)", "Supplier days"),
        "caf_sur_ca": ("CAF / CA (%)", "Cash flow / turnover (%)"),
        "capacite_de_remboursement": ("Capacité de remboursement", "Repayment capacity"),
        "couverture_des_interets": ("Couverture des intérêts", "Interest coverage"),
        "evolution_ca": ("Évolution du CA", "Turnover growth"), "age": ("Âge de l'entreprise", "Company age"),
        "chiffre_d_affaires": ("Chiffre d'affaires", "Turnover"), "resultat_net": ("Résultat net", "Net income"),
        "ebe": ("EBE", "EBITDA"), "ratio_de_vetuste": ("Vétusté (%)", "Asset age (%)"),
        "rotation_des_stocks_jours": ("Rotation des stocks (jours)", "Stock days"),
        "poids_bfr_exploitation_sur_ca": ("BFR / CA (%)", "Working capital / turnover (%)"),
        "resultat_courant_avant_impots_sur_ca": ("Résultat courant / CA (%)", "Pre-tax income / turnover (%)"),
        "marge_brute": ("Marge brute", "Gross margin"), "ebit": ("Résultat d'exploitation", "EBIT"),
    },
}

JOURNAL_EN = {
    "lecture (exercices 2020-2024)": "read (financial years 2020-2024)",
    "SIREN et date de clôture valides": "valid SIREN and closing date",
    "suppression des doublons exacts": "exact duplicate removal",
    "un bilan par entreprise et par année": "one balance sheet per company and year",
    "priorité : complet (C) > simplifié (S) > consolidé (K)": "priority: complete (C) > simplified (S) > consolidated (K)",
    "jointure avec Sirene": "join with Sirene", "clé SIREN": "key SIREN",
    "suppression des comptes vides": "empty account removal",
}


class Traducteur:
    """Fournit les textes dans la langue choisie (figée pour toute l'exécution de la page)."""

    CLE = "langue"

    def __init__(self, langue: str | None = None) -> None:
        if langue is None:
            st.session_state.setdefault(self.CLE, "fr")
            langue = st.session_state[self.CLE] or "fr"
        self._langue = langue

    @property
    def langue(self) -> str:
        return self._langue

    @property
    def i(self) -> int:
        return 0 if self._langue == "fr" else 1

    def t(self, cle: str, **valeurs) -> str:
        couple = TEXTES.get(cle)
        if couple is None:
            return cle
        return couple[self.i].format(**valeurs) if valeurs else couple[self.i]

    __call__ = t

    def libelle(self, domaine: str, code) -> str:
        couple = CODIFICATIONS.get(domaine, {}).get(str(code) if domaine != "variable" else code)
        if couple is None and domaine == "variable" and isinstance(code, str) and "=" in code:
            var, val = code.split("=", 1)
            return f"{self.libelle('variable', var) if var not in ('section', 'taille') else var} = {val}"
        return couple[self.i] if couple else str(code)

    def libelles(self, domaine: str) -> dict:
        return {k: v[self.i] for k, v in CODIFICATIONS[domaine].items()}

    def journal(self, texte: str) -> str:
        if self._langue == "fr":
            return texte
        if texte.startswith("échantillon aléatoire de"):
            return texte.replace("échantillon aléatoire de", "random sample of").replace("entreprises", "companies")
        if texte.endswith("entreprises disponibles"):
            return texte.replace("entreprises disponibles", "companies available")
        return JOURNAL_EN.get(texte, texte)

    # ------------------------------------------------------------------ formats
    def nombre(self, v: float, decimales: int = 0, signe: bool = False) -> str:
        if v is None or v != v:
            return "–"
        texte = f"{v:{'+' if signe else ''},.{decimales}f}"
        if self._langue == "fr":
            texte = texte.replace(",", " ").replace(".", ",")
        return texte.replace("-", "−")

    def pct(self, v: float, decimales: int = 1, signe: bool = False) -> str:
        if v is None or v != v:
            return "–"
        return self.nombre(v * 100, decimales, signe) + (" %" if self._langue == "fr" else "%")

    def euros(self, v: float) -> str:
        if v is None or v != v:
            return "–"
        a = abs(v)
        unites = [(1e9, "Md€", "bn€"), (1e6, "M€", "m€"), (1e3, "k€", "k€")]
        for seuil, fr, en in unites:
            if a >= seuil:
                return f"{self.nombre(v / seuil, 1)} {fr if self._langue == 'fr' else en}"
        return f"{self.nombre(v)} €"
