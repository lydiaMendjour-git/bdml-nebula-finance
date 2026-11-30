# Script de la vidéo de démonstration — NEBULA (environ 4 minutes)

Pour chaque page : 👉 ce qu'il faut montrer à l'écran, puis 🎙️ ce qu'il faut dire.
Fais défiler doucement la page pendant que tu parles. Chiffres avec les filtres par défaut.

---

**1. Accueil & enjeux (~20 s)**
👉 Montre la bannière, puis les 5 cartes chiffrées, puis l'anneau des niveaux de risque et la carte de France.
🎙️ « Bonjour, je vous présente NEBULA, un tableau de bord qui repère les entreprises fragiles. J'ai travaillé sur près de 120 000 entreprises réelles. D'après leur dernier bilan, 36 % sont en risque élevé ou critique, et environ 4 % cessent leur activité dans les deux ans. La carte montre déjà que le risque n'est pas le même partout. »

**2. Données & qualité (~20 s)**
👉 Montre l'entonnoir, puis le graphique des valeurs manquantes, puis ouvre « Sources ».
🎙️ « Les données sont publiques : j'ai récupéré par l'API de data.gouv.fr 3,4 millions de bilans de l'INPI, croisés avec la base Sirene de l'Insee. L'entonnoir montre le nettoyage : doublons retirés, échantillon, puis 352 619 exercices analysés. Ici, on voit les valeurs manquantes : près d'un tiers des comptes sont partiellement confidentiels. »

**3. Tableau de bord (~25 s)**
👉 Montre les cartes avec les flèches rouges/vertes, puis l'anneau, puis clique sur un secteur dans les barres « Niveaux de risque par secteur » pour montrer le filtrage, puis « Effacer la sélection ».
🎙️ « En 2024, 29 % des entreprises sont en risque élevé ou critique, et près de 9 % ont des fonds propres négatifs. Les flèches comparent avec l'année précédente. Si je clique sur un secteur, toute l'application se filtre sur ce secteur. »

**4. Tendances (~20 s)**
👉 Montre les petits graphiques en haut, puis les aires empilées, puis le diagramme de flux.
🎙️ « Ici, on suit l'évolution année par année. La part d'entreprises à risque baisse de 3,7 points entre 2020 et 2024. Mais le diagramme de flux montre qu'entre 2023 et 2024, une entreprise sur cinq monte d'au moins un niveau de risque. »

**5. Portefeuille clients (~15 s)**
👉 Tape un nom dans la recherche, montre le tableau, puis le treemap du chiffre d'affaires exposé.
🎙️ « Le portefeuille classe toutes les entreprises de la plus risquée à la moins risquée. On peut chercher une entreprise, exporter la liste, et voir le chiffre d'affaires exposé par secteur. »

**6. Fiche client (~20 s)**
👉 Montre la jauge, puis le radar, puis la cascade.
🎙️ « La fiche d'une entreprise affiche son score avec une jauge et ses signaux d'alerte. Le radar la compare à son secteur, et la cascade explique ce qui fait monter ou baisser son score. »

**7. Secteurs & territoires (~20 s)**
👉 Montre la carte, change l'indicateur avec les boutons du haut, puis clique sur une région dans les barres du bas.
🎙️ « Sur la carte, la Seine-Saint-Denis arrive en tête avec un score moyen de 46. Je peux changer d'indicateur, et cliquer sur une région pour filtrer toute l'application. »

**8. Benchmark (~15 s)**
👉 Montre les barres « France = 100 », puis le radar.
🎙️ « Le benchmark compare des secteurs, des régions ou des tailles d'entreprise, avec un indice où la France vaut 100. »

**9. Modèle ML (~30 s)**
👉 Montre le tableau des 3 modèles, puis les courbes ROC, puis le nuage SHAP, puis descends jusqu'au curseur et bouge-le.
🎙️ « J'ai comparé trois modèles pour prédire une cessation dans les 24 mois : régression logistique, forêt aléatoire et XGBoost. J'ai entraîné sur 2020-2021 et testé sur 2022. XGBoost est retenu, avec une AUC de 0,72. Le graphique SHAP montre que la capacité de remboursement pèse le plus. Avec ce curseur, si on signale 10 % des entreprises, on repère environ un tiers des cessations. »

**10. Simulateur what-if (~15 s)**
👉 Bouge le curseur « Autonomie financière » vers la droite et montre les jauges avant/après.
🎙️ « Le simulateur permet de changer les ratios d'une entreprise, par exemple ses fonds propres, et de voir tout de suite l'effet sur son score. »

**11. Segmentation (~15 s)**
👉 Montre la carte des profils, puis le radar des profils.
🎙️ « Avec un k-means, je regroupe les entreprises en profils financiers. Le profil "Fragiles" a le score le plus élevé, autour de 65. »

**12. Alertes & rapports (~20 s)**
👉 Montre les 4 cartes, puis le treemap, puis le Pareto.
🎙️ « Cette page liste les entreprises qui se dégradent : en 2024, 9 791 alertes, dont 1 141 passages en fonds propres négatifs. Le treemap et le Pareto montrent que le commerce concentre le plus d'alertes. »

**13. Recommandations (~25 s)**
👉 Montre les constats chiffrés, puis le graphique « taux de cessation par signal », puis les recommandations.
🎙️ « Les constats sont calculés automatiquement. Le signal le plus grave est une baisse du chiffre d'affaires de 30 % : 7,7 % de cessations, contre 3,9 % en moyenne. Les fonds propres négatifs suivent avec 6,6 %. Je recommande donc une surveillance renforcée des entreprises critiques, une alerte automatique sur ces signaux, et un suivi ciblé des secteurs et départements les plus exposés. »

**14. Méthodologie (~15 s)**
👉 Montre le schéma de la chaîne de traitement, puis bascule en anglais et en mode clair dans la barre de gauche.
🎙️ « Pour finir, le schéma résume toute la chaîne, de l'API jusqu'au score. L'application existe en français et en anglais, en mode sombre ou clair. Le score est une aide à la décision, à compléter par une analyse humaine. Merci ! »
