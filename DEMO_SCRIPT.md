# Script de narration — démonstration de NEBULA (environ 3 minutes)

À lire à voix haute pendant que tu filmes l'application en ligne (sur ton téléphone ou ton ordinateur).
Un bloc par page, avec une durée indicative ; les chiffres sont ceux affichés sans filtre.

**Accueil & enjeux (~15 s)**
Bonjour, je vous présente NEBULA, un tableau de bord qui repère les entreprises fragiles. J'ai travaillé sur près de 120 000 entreprises réelles. D'après le dernier bilan déposé par chacune, 36 % sont en risque élevé ou critique. C'est plus que les 29 % de 2024, car les entreprises qui arrêtent de déposer leurs comptes sont souvent fragiles. Environ 4 % cessent leur activité dans les deux ans.

**Données & qualité (~15 s)**
Les données viennent de data.gouv.fr, par l'API : 3,4 millions de bilans de l'INPI, croisés avec la base Sirene de l'Insee. L'entonnoir montre le nettoyage : doublons retirés, échantillon, puis 352 619 exercices analysés. Près d'un tiers des comptes sont partiellement confidentiels.

**Tableau de bord (~15 s)**
En 2024, 29 % des entreprises sont en risque élevé ou critique, et près de 9 % ont des fonds propres négatifs. Le nuage de bulles croise l'endettement, la marge et le niveau de risque.

**Tendances (~15 s)**
La part d'entreprises à risque baisse de 3,7 points entre 2020 et 2024. Mais le diagramme de flux montre qu'entre 2023 et 2024, une entreprise sur cinq monte d'au moins un niveau de risque.

**Portefeuille clients (~10 s)**
Ici, toutes les entreprises sont classées de la plus risquée à la moins risquée. On peut chercher un nom et exporter la liste.

**Fiche client (~15 s)**
La fiche montre le score avec une jauge, la position de l'entreprise dans son secteur sur un radar, et une cascade qui explique ce qui fait monter ou baisser son score.

**Secteurs & territoires (~15 s)**
Sur la carte, la Seine-Saint-Denis arrive en tête avec un score moyen de 46. Le secteur des autres services est le plus exposé.

**Benchmark (~10 s)**
Je compare ici plusieurs secteurs, avec un indice où la France vaut 100.

**Modèle ML (~20 s)**
J'ai comparé trois modèles pour prédire une cessation dans les 24 mois. J'ai entraîné sur 2020-2021 et testé sur 2022. XGBoost est retenu, avec une AUC de 0,72. On voit aussi la courbe précision-rappel, la calibration et les valeurs SHAP : la capacité de remboursement pèse le plus.

**Simulateur what-if (~10 s)**
Le simulateur permet de changer les ratios d'une entreprise et de voir l'effet sur son score.

**Segmentation (~10 s)**
Un k-means regroupe les entreprises en profils. Le profil « Fragiles » a le score le plus élevé, autour de 65.

**Alertes & rapports (~15 s)**
En 2024, on compte 9 791 alertes, dont 1 141 passages en fonds propres négatifs. Le treemap montre que le commerce concentre le plus d'alertes.

**Recommandations (~15 s)**
Les signaux les plus graves sont une baisse du chiffre d'affaires de 30 % : 7,7 % de cessations, contre 3,9 % en moyenne. Viennent ensuite les fonds propres négatifs, à 6,6 %. Je recommande donc une surveillance renforcée des entreprises critiques et une alerte automatique sur ces signaux.

**Méthodologie (~10 s)**
Pour finir, le schéma montre toute la chaîne, de l'API jusqu'au score. Le score est une aide à la décision, à compléter par une analyse humaine. Merci !
