# NEBULA · Risk Intelligence — suivi du risque financier des entreprises

## Application en ligne

👉 **https://<nom>.streamlit.app** (adresse définitive à compléter après le déploiement sur Streamlit Community Cloud)

Code source : https://github.com/lydiaMendjour-git/bdml-nebula-finance

Projet individuel BDML. Application web de visualisation interactive et de Business Intelligence (Streamlit, Plotly). Elle s'appuie sur des données publiques réelles de data.gouv.fr et sur un modèle d'apprentissage automatique.

> **English summary.** NEBULA is a Streamlit BI app that monitors the financial health of French companies. It uses real public data fetched through the data.gouv.fr API:
> - **INPI/BCE financial ratios**: 3.4 million balance sheets for financial years 2020-2024. A random sample of 120,000 companies is kept.
> - **Insee Sirene register**: sector, headcount, head-office location and closure date, extracted remotely with DuckDB.
>
> Three models (logistic regression, random forest, XGBoost) predict whether a company will close within 24 months of its closing date. They are trained on 2020-2021 accounts and tested on 2022 accounts. The selected model is XGBoost (ROC AUC 0.72, best PR AUC). Its output is turned into a 0-100 risk score that is used throughout the app.
>
> Each page works like a BI report page: a slicer bar, KPI cards and a grid of visuals (donut, stacked areas, Sankey, treemap, waterfall, radar, lollipop rankings, map, ROC/PR/calibration curves, SHAP). Fourteen pages follow the story *Problem → Data & quality → KPIs → Trends → Portfolio → Company sheet → Sectors & territories (map) → Benchmark → ML model (ROC, confusion matrix, SHAP) → What-if simulator → Segmentation (k-means) → Alerts → Recommendations → Methodology*.
>
> The app has global filters kept across pages, FR/EN languages and a dark (neon violet) or light (pale violet) theme.

---

## 1. Problème, public, questions

**Problème.** Une cessation d'activité coûte cher à ceux qui sont exposés : prêteurs, fournisseurs, clients, collectivités. Les comptes annuels publiés contiennent souvent des signaux de fragilité avant la cessation : pertes, fonds propres négatifs, liquidité faible, délais de paiement longs.

**Public.** Analystes crédit et risk managers (banques, assureurs-crédit). Directions financières qui suivent leurs clients et fournisseurs. Réseaux d'accompagnement : CCI, Bpifrance, collectivités.

**Questions.**
1. Quelle part des entreprises est en risque élevé, et la situation se dégrade-t-elle ?
2. Quels secteurs et territoires concentrent les fragilités ?
3. Quels ratios annoncent le mieux une cessation ?
4. Quelles entreprises surveiller en priorité, et quelles actions engager ?

## 2. Sources de données

| Source | Producteur | Lien (identifiant data.gouv.fr) | Licence |
|---|---|---|---|
| Ratios financiers (BCE / INPI) : CA, EBE, marges, endettement, autonomie financière, liquidité, BFR, délais clients et fournisseurs, capacité de remboursement… par SIREN et date de clôture | INPI / ministères économiques et financiers | https://www.data.gouv.fr/datasets/ratios-financiers-bce-inpi (`63cb2e29b22886911440440d`) | Licence Ouverte 2.0 |
| Base Sirene des entreprises (StockUniteLegale et StockEtablissement, format Parquet) | Insee | https://www.data.gouv.fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret (`5b7ffc618b4c4169d30727e0`) | Licence Ouverte 2.0 |
| Contours simplifiés des départements | france-geojson (d'après IGN) | https://github.com/gregoiredavid/france-geojson | Licence Ouverte |

**Récupération par le code** (`scripts/telecharger_donnees.py`) :
- Les adresses des fichiers sont lues dans les métadonnées de l'API data.gouv.fr.
- Ratios : la ressource renvoie vers le portail data.economie.gouv.fr. Le script demande l'export Parquet limité aux exercices clos de 2020 à 2024, soit 3 434 123 lignes (environ 340 Mo).
- Sirene : DuckDB lit les fichiers Parquet à distance (près de 3 Go au total). Il ne transfère que les colonnes utiles et ne garde que les SIREN présents dans les ratios.
- Les fichiers sont mis en cache dans `data/raw/` et décrits dans `data/raw/manifeste.json`.
- Le script est idempotent. L'option `--rafraichir` force la mise à jour ; un bouton fait la même chose sur la page « Données & qualité ».

**Défaillances.** Les statistiques de défaillances (Banque de France) n'ont pas été jointes, car aucun fichier exploitable par secteur et département n'est publié sur data.gouv.fr. La cible du modèle est donc la cessation enregistrée dans Sirene.

## 3. Installation et lancement (Windows / PowerShell)

```powershell
python -m venv .venv --system-site-packages
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/telecharger_donnees.py      # --rafraichir pour forcer la mise à jour
python scripts/preparer_donnees.py         # nettoyage + entraînement des modèles (~1 min)
streamlit run app.py
```

Les fichiers traités (`data/processed/`) et le modèle (`models/`) sont fournis dans l'archive : l'application démarre sans retélécharger les données brutes. Seul le fond de carte en ligne nécessite internet.

**Tests.** `python tests/test_app.py` exécute les 14 pages (via `streamlit.testing.AppTest`) dans quatre configurations : français et anglais, thème sombre et clair. Il les relance ensuite avec des filtres (un département, deux années, un secteur) et vérifie que toutes les clés de traduction existent.

**Démonstration.** La narration à lire pendant la démonstration se trouve dans `DEMO_SCRIPT.md` (environ 3 minutes).

**Mise en ligne (Streamlit Community Cloud).** Le dépôt contient tout ce qu'il faut pour démarrer sans données brutes : `data/processed/`, `models/` et `data/geo/`, soit environ 50 Mo au total, aucun fichier au-delà de 35 Mo. Sur share.streamlit.io :
- dépôt `bdml-nebula-finance`, branche `main`, fichier principal `app.py` ;
- dans *Advanced settings*, choisir **Python 3.12**.

Le fichier `requirements.txt` s'installe en Python 3.11 à 3.14. Si le modèle sauvegardé ne peut pas être relu avec les versions installées, l'application le réentraîne automatiquement au premier lancement (environ une minute).

## 4. Structure du projet

```
app.py                         # navigation (menu NEBULA), langue, thème, filtres, bannière
vues/01_accueil.py … 14_methodologie.py
src/config.py                  # chemins, sources, référentiels (régions, sections NAF, tailles)
src/i18n.py                    # Traducteur : tous les textes FR/EN
src/theme.py                   # GestionnaireTheme : thème sombre / clair + gabarit Plotly
src/chargement.py              # ChargeurDonnees : lecture, cache, rafraîchissement
src/nettoyage.py               # PreparateurDonnees, QualiteDonnees (journal qualité)
src/modele.py                  # ModeleRisque : 3 modèles, validation temporelle, SHAP
src/indicateurs.py             # CalculateurKPI : mesures, agrégations, alertes, anomalies
src/graphiques.py              # FabriqueGraphiques : figures Plotly
src/filtres.py                 # FiltresGlobaux : filtres persistants entre les pages
src/insights.py                # GenerateurInsights : constats et recommandations
src/composants.py              # logo, bannière, cartes KPI, encadrés
assets/style.css, style_clair.css
scripts/telecharger_donnees.py, preparer_donnees.py, enregistrer_demo.py
data/processed/                # comptes.parquet, entreprises.parquet, qualite.json
data/geo/departements.geojson
models/modele_risque.joblib
tests/test_app.py
```

## 5. Préparation des données

Le journal complet se trouve dans `data/processed/qualite.json` et s'affiche dans l'application.

1. **Lecture et validation** : 3 434 123 bilans ; SIREN sur 9 chiffres ; dates de clôture comprises entre 2020 et 2024.
2. **Doublons** : aucune ligne strictement identique. Quand une même entreprise a plusieurs bilans la même année (22 410 cas), un seul est gardé : le bilan complet de préférence, sinon le simplifié, sinon le consolidé, et le plus récent si la date de clôture a changé.
3. **Échantillon** : 120 000 entreprises tirées au hasard (graine fixe) parmi 1 159 511, soit 353 021 exercices.
4. **Valeurs impossibles et extrêmes** :
   - CA négatif mis à vide (288 cas).
   - Ratios rapportés au CA mis à vide quand le CA est nul.
   - Ratios (% et jours) bornés aux 1er et 99e centiles (winsorisation).
   - 395 comptes entièrement vides supprimés.
5. **Confidentialité** : 29,8 % des bilans sont partiellement confidentiels (compte de résultat non publié), d'où des ratios manquants.
6. **Jointure Sirene** : 119 997 entreprises sur 120 000 sont retrouvées. On en tire la section NAF, la tranche d'effectif, le département et la région du siège, la date de création et la date de cessation. Les noms ne sont affichés que pour les sociétés en diffusion publique.
7. **Variables dérivées** : évolution du CA, marge nette, fonds propres négatifs, exercice en perte, et la cible (cessation dans les 24 mois suivant la clôture).
8. **Volumes finaux** : 352 619 exercices pour 119 826 entreprises.

## 6. Indicateurs et modèle

| Indicateur | Définition |
|---|---|
| Score de risque | 100 × p / (p + p̄) : p est la probabilité de cessation prédite, p̄ le taux moyen observé ; 50 = risque moyen |
| Niveau | faible < 25 ≤ modéré < 45 ≤ élevé < 65 ≤ critique |
| Taux de cessation à 24 mois | part des exercices suivis d'une cessation Sirene dans les 24 mois (observable jusqu'aux exercices 2022) |
| Marge EBE, endettement, liquidité, délai clients | médianes des ratios de la source |
| Fonds propres négatifs | autonomie financière < 0 |
| Écarts | variation par rapport à N-1 ; écart à la France avec les mêmes filtres de secteur et de taille |
| Alerte | score en hausse de 15 points ou plus, passage en fonds propres négatifs, ou CA en baisse de 30 % ou plus |
| Anomalie territoriale | département dont le score moyen est à plus de 2 écarts-types de la moyenne |

**Modèle.**
- Variables : 14 ratios et caractéristiques (taille du CA, marges, endettement, liquidité, BFR, délais, capacité de remboursement, évolution du CA, âge) et le secteur.
- Validation temporelle : apprentissage sur les exercices 2020-2021 (142 061 exercices), test sur 2022 (69 739 exercices, 3,8 % de cessations).
- Résultats sur le jeu de test :

| Modèle | AUC-ROC | AUC-PR |
|---|---|---|
| Régression logistique | 0,61 | 0,06 |
| Forêt aléatoire | 0,73 | 0,11 |
| XGBoost (retenu, meilleure AUC-PR) | 0,72 | 0,11 |

- Les probabilités sont corrigées de la repondération des classes.
- L'effectif Sirene a été volontairement exclu des variables. C'est la valeur actuelle du répertoire, souvent vide pour une entreprise déjà cessée : elle faisait « fuiter » la réponse et gonflait artificiellement l'AUC (0,88).
- Explications : importance des variables et valeurs SHAP.

## 7. Hypothèses et limites

- **Échantillon** : 120 000 entreprises, donc des estimations ; marge d'erreur inférieure à 0,3 point au niveau national.
- **Cessation et défaillance** : une cessation n'est pas toujours une défaillance (retraite, fusion, cession).
- **Sortie de l'échantillon** : les entreprises qui cessent de déposer leurs comptes sortent de l'échantillon, et l'exercice 2024 est encore incomplètement déposé.
- **Sirene actuel** : secteur, effectif et localisation viennent du fichier Sirene actuel (novembre 2026), pas de l'année de l'exercice.
- **Comptes confidentiels** : les comptes partiellement confidentiels ont des ratios manquants.
- **Usage du score** : c'est une aide à la décision, pas une notation officielle.
