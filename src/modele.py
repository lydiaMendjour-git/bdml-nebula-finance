"""Modèle de risque : prédire la cessation d'une entreprise à partir de ses comptes.

Cible : l'entreprise est radiée (cessation enregistrée dans Sirene) dans les
24 mois qui suivent la date de clôture de l'exercice.

Validation temporelle : apprentissage sur les exercices clos en 2020 et 2021,
test sur les exercices clos en 2022 (jamais vus pendant l'apprentissage).
Trois modèles sont comparés : régression logistique, forêt aléatoire et
gradient boosting (XGBoost si la bibliothèque est installée).

Le score de risque (0 à 100) se lit ainsi : 50 = risque égal au taux moyen
de cessation ; au-dessus, l'entreprise est plus risquée que la moyenne.
"""

from __future__ import annotations

from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix, f1_score,
                             precision_recall_curve, precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src import config

VARIABLES_NUM = [
    "log_ca", "marge_ebe", "marge_nette", "taux_d_endettement", "autonomie_financiere", "ratio_de_liquidite",
    "poids_bfr_exploitation_sur_ca_jours", "credit_clients_jours", "credit_fournisseurs_jours", "caf_sur_ca",
    "capacite_de_remboursement", "couverture_des_interets", "evolution_ca", "age",
]
# L'effectif Sirene n'est pas utilisé : c'est la valeur actuelle du répertoire, souvent
# vide pour une entreprise déjà cessée, ce qui ferait « fuiter » la réponse dans le modèle.
VARIABLES_CAT = ["section"]
VARIABLES = VARIABLES_NUM + VARIABLES_CAT
ANNEES_APPRENTISSAGE = [2020, 2021]
ANNEE_TEST = 2022


def construire_matrice(comptes: pd.DataFrame, entreprises: pd.DataFrame) -> pd.DataFrame:
    """Assemble les variables explicatives (une ligne par entreprise et par exercice)."""
    ent = entreprises[["siren", "section", "taille", "age"]].copy()
    ent["section"] = ent["section"].astype(str).replace("nan", "ND")
    ent["taille"] = ent["taille"].astype(str)
    df = comptes.merge(ent, on="siren", how="left")
    df["log_ca"] = np.log10(df["chiffre_d_affaires"].clip(lower=0) + 1)
    # Âge de l'entreprise à la date de clôture de l'exercice
    df["age"] = (df["age"] - (config.ANNEE_MAX - df["annee"])).clip(lower=0)
    return df


def corriger_ponderation(proba, poids: float) -> np.ndarray:
    """Ramène une probabilité apprise avec des classes repondérées à l'échelle réelle.

    Pondérer les cessations par ``poids`` multiplie les cotes (odds) par ``poids`` :
    on divise donc les cotes prédites par ``poids`` pour retrouver une probabilité
    cohérente avec le taux de cessation observé.
    """
    proba = np.clip(np.asarray(proba, dtype=float), 1e-6, 1 - 1e-6)
    cotes = proba / (1 - proba) / poids
    return cotes / (1 + cotes)


def score_depuis_proba(proba, taux_moyen: float) -> np.ndarray:
    """Score 0-100 : 50 correspond au taux moyen de cessation."""
    proba = np.asarray(proba, dtype=float)
    return 100 * proba / (proba + taux_moyen)


def niveau_depuis_score(score) -> np.ndarray:
    return np.array(config.NIVEAUX)[np.digitize(score, config.SEUILS_SCORE)]


class ModeleRisque:
    """Entraîne, évalue et applique les modèles de risque."""

    def __init__(self, paquet: dict | None = None) -> None:
        self.paquet = paquet or {}

    # ------------------------------------------------------------------ définition
    @staticmethod
    def _preparation(echelle: bool) -> ColumnTransformer:
        etapes_num = [("imputation", SimpleImputer(strategy="median"))]
        if echelle:
            etapes_num.append(("echelle", StandardScaler()))
        return ColumnTransformer([
            ("num", Pipeline(etapes_num), VARIABLES_NUM),
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=200, sparse_output=False), VARIABLES_CAT),
        ])

    def _modeles(self, poids_positif: float) -> dict:
        modeles = {
            "Régression logistique": Pipeline([
                ("prep", self._preparation(True)),
                ("clf", LogisticRegression(max_iter=2000, class_weight="balanced", C=0.5))]),
            "Forêt aléatoire": Pipeline([
                ("prep", self._preparation(False)),
                ("clf", RandomForestClassifier(n_estimators=250, min_samples_leaf=40, max_features="sqrt",
                                               class_weight="balanced_subsample", n_jobs=-1,
                                               random_state=config.GRAINE))]),
        }
        try:
            from xgboost import XGBClassifier

            modeles["XGBoost"] = Pipeline([
                ("prep", self._preparation(False)),
                ("clf", XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8,
                                      colsample_bytree=0.8, scale_pos_weight=poids_positif,
                                      eval_metric="aucpr", n_jobs=-1, random_state=config.GRAINE))])
        except ImportError:  # pragma: no cover
            modeles["Gradient boosting"] = Pipeline([
                ("prep", self._preparation(False)),
                ("clf", HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06, class_weight="balanced",
                                                       random_state=config.GRAINE))])
        return modeles

    # ------------------------------------------------------------------ apprentissage
    def entrainer(self, matrice: pd.DataFrame) -> dict:
        app = matrice[matrice["annee"].isin(ANNEES_APPRENTISSAGE)]
        test = matrice[matrice["annee"] == ANNEE_TEST]
        y_app, y_test = app["cessation_24m"].astype(int), test["cessation_24m"].astype(int)
        poids = float((1 - y_app.mean()) / max(y_app.mean(), 1e-6))

        metriques, courbes, matrices, modeles_ok, probas_test = {}, {}, {}, {}, {}
        for nom, pipe in self._modeles(poids).items():
            pipe.fit(app[VARIABLES], y_app)
            p_app = corriger_ponderation(pipe.predict_proba(app[VARIABLES])[:, 1], poids)
            p_test = corriger_ponderation(pipe.predict_proba(test[VARIABLES])[:, 1], poids)
            # Seuil de décision : celui qui maximise le F1 sur l'échantillon d'apprentissage
            grille = np.quantile(p_app, np.linspace(0.5, 0.995, 120))
            seuil = float(max(grille, key=lambda s: f1_score(y_app, p_app >= s)))
            pred = p_test >= seuil
            metriques[nom] = {
                "AUC-ROC": roc_auc_score(y_test, p_test),
                "AUC-PR": average_precision_score(y_test, p_test),
                "Précision": precision_score(y_test, pred, zero_division=0),
                "Rappel": recall_score(y_test, pred, zero_division=0),
                "F1": f1_score(y_test, pred, zero_division=0),
                "Brier": brier_score_loss(y_test, p_test),
                "seuil": seuil,
            }
            fpr, tpr, _ = roc_curve(y_test, p_test)
            pas = max(1, len(fpr) // 300)
            courbes[nom] = {"fpr": fpr[::pas].tolist() + [1.0], "tpr": tpr[::pas].tolist() + [1.0]}
            matrices[nom] = confusion_matrix(y_test, pred).tolist()
            modeles_ok[nom] = pipe
            probas_test[nom] = p_test

        meilleur = max(metriques, key=lambda n: metriques[n]["AUC-PR"])
        p_best = probas_test[meilleur]
        precision, rappel, _ = precision_recall_curve(y_test, p_best)
        pas = max(1, len(precision) // 300)
        # Calibration : probabilité moyenne prédite vs taux observé, par décile de risque
        deciles = pd.qcut(pd.Series(p_best).rank(method="first"), 10, labels=False)
        calibration = pd.DataFrame({"predit": p_best, "observe": y_test.to_numpy(), "d": deciles.to_numpy()}
                                   ).groupby("d")[["predit", "observe"]].mean()
        scores_test = score_depuis_proba(p_best, float(y_app.mean()))
        histo = {str(v): np.histogram(scores_test[y_test.to_numpy() == v], bins=20, range=(0, 100))[0].tolist()
                 for v in (0, 1)}
        self.paquet = {
            "modeles": modeles_ok, "meilleur": meilleur, "metriques": metriques, "roc": courbes,
            "confusion": matrices, "taux_moyen": float(y_app.mean()), "poids": poids, "taux_test": float(y_test.mean()),
            "n_app": len(app), "n_test": len(test), "positifs_app": int(y_app.sum()),
            "positifs_test": int(y_test.sum()), "date": date.today().isoformat(),
            "importances": self._importances(modeles_ok[meilleur]),
            "pr": {"precision": precision[::pas].tolist(), "rappel": rappel[::pas].tolist()},
            "calibration": calibration.to_dict(orient="list"), "histo_scores": histo,
            "test_y": y_test.to_numpy().astype("int8"), "test_p": p_best.astype("float32"),
        }
        self.paquet["shap"] = self._shap(modeles_ok[meilleur], test)
        return self.paquet

    @staticmethod
    def noms_transformes(pipe: Pipeline) -> list[str]:
        """Noms des colonnes après préparation (ex. « log_ca », « section=C »)."""
        noms = pipe.named_steps["prep"].get_feature_names_out()
        propres = []
        for nom in noms:
            nom = nom.split("__", 1)[1]
            for var in VARIABLES_CAT:
                if nom.startswith(var + "_"):
                    nom = f"{var}={nom[len(var) + 1:]}".replace("infrequent_sklearn", "autres")
            propres.append(nom)
        return propres

    def _importances(self, pipe: Pipeline) -> dict:
        clf = pipe.named_steps["clf"]
        valeurs = getattr(clf, "feature_importances_", None)
        if valeurs is None:
            valeurs = np.abs(clf.coef_[0])
        noms = self.noms_transformes(pipe)[: len(valeurs)]
        return dict(sorted(zip(noms, map(float, valeurs)), key=lambda x: -x[1]))

    def _shap(self, pipe: Pipeline, test: pd.DataFrame, n: int = 1500) -> dict | None:
        """Valeurs SHAP sur un échantillon du jeu de test (si la bibliothèque est installée)."""
        try:
            import shap
        except ImportError:  # pragma: no cover
            return None
        echant = test.sample(min(n, len(test)), random_state=config.GRAINE)
        X = pipe.named_steps["prep"].transform(echant[VARIABLES])
        noms = self.noms_transformes(pipe)[: X.shape[1]]
        try:
            expl = shap.TreeExplainer(pipe.named_steps["clf"])
            valeurs = expl.shap_values(X)
        except Exception:  # pragma: no cover - modèle non arborescent
            return None
        if isinstance(valeurs, list):
            valeurs = valeurs[1]
        valeurs = np.asarray(valeurs)
        if valeurs.ndim == 3:
            valeurs = valeurs[:, :, 1]
        garder = [i for i, nom in enumerate(noms) if nom in VARIABLES_NUM]
        return {
            "variables": [noms[i] for i in garder],
            "valeurs": valeurs[:, garder].astype("float32"),
            "donnees": echant[[noms[i] for i in garder]].to_numpy(dtype="float32"),
            "moyenne_abs": {noms[i]: float(np.abs(valeurs[:, i]).mean()) for i in garder},
        }

    # ------------------------------------------------------------------ application
    def probabilite(self, X: pd.DataFrame, nom: str | None = None) -> np.ndarray:
        pipe = self.paquet["modeles"][nom or self.paquet["meilleur"]]
        return corriger_ponderation(pipe.predict_proba(X[VARIABLES])[:, 1], self.paquet["poids"])

    def scorer(self, matrice: pd.DataFrame) -> pd.DataFrame:
        proba = self.probabilite(matrice)
        score = score_depuis_proba(proba, self.paquet["taux_moyen"])
        return pd.DataFrame({"proba": proba.astype("float32"), "score": score.astype("float32"),
                             "niveau": niveau_depuis_score(score)}, index=matrice.index)

    def contributions(self, ligne: pd.DataFrame) -> pd.Series | None:
        """Contributions SHAP d'une entreprise (variables numériques), pour la fiche."""
        try:
            import shap
        except ImportError:  # pragma: no cover
            return None
        pipe = self.paquet["modeles"][self.paquet["meilleur"]]
        X = pipe.named_steps["prep"].transform(ligne[VARIABLES])
        try:
            valeurs = np.asarray(shap.TreeExplainer(pipe.named_steps["clf"]).shap_values(X))
        except Exception:  # pragma: no cover
            return None
        if valeurs.ndim == 3:
            valeurs = valeurs[:, :, 1]
        noms = self.noms_transformes(pipe)[: X.shape[1]]
        serie = pd.Series(valeurs[0], index=noms)
        return serie[[n for n in noms if n in VARIABLES_NUM]]

    def sauvegarder(self) -> None:
        config.DOSSIER_MODELES.mkdir(exist_ok=True)
        joblib.dump(self.paquet, config.FICHIER_MODELE, compress=3)

    @classmethod
    def charger(cls) -> "ModeleRisque":
        return cls(joblib.load(config.FICHIER_MODELE))
