"""Tests de fumée : chaque page s'exécute sans erreur en FR/EN et en thème clair/sombre.

Lancement : ``python -m pytest tests`` (ou ``python tests/test_app.py``).
"""

from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from streamlit.testing.v1 import AppTest  # noqa: E402

from src.i18n import TEXTES  # noqa: E402

PAGES = sorted(p.name for p in (RACINE / "vues").glob("*.py"))
LANGUES = ["fr", "en"]
THEMES = [False, True]


def executer_page(page: str, langue: str, sombre: bool, filtres: dict | None = None) -> AppTest:
    app = AppTest.from_file(str(RACINE / "app.py"), default_timeout=180)
    app.session_state["langue"] = langue
    app.session_state["theme_sombre"] = sombre
    for cle, valeur in (filtres or {}).items():
        app.session_state[cle] = valeur
    app.run()
    app.switch_page(f"vues/{page}")
    app.run()
    return app


def test_cles_de_traduction_existantes():
    """Toutes les clés utilisées dans le code existent dans le dictionnaire."""
    motif = re.compile(r"""\bt\(\s*["']([a-z0-9_.]+)["']""")
    manquantes = set()
    for fichier in list((RACINE / "vues").glob("*.py")) + list((RACINE / "src").glob("*.py")) + [RACINE / "app.py"]:
        for cle in motif.findall(fichier.read_text(encoding="utf-8")):
            if not cle.endswith(".") and cle not in TEXTES:  # les préfixes dynamiques sont ignorés
                manquantes.add(f"{fichier.name}:{cle}")
    assert not manquantes, manquantes


def test_toutes_les_pages():
    erreurs = []
    for page, langue, sombre in itertools.product(PAGES, LANGUES, THEMES):
        app = executer_page(page, langue, sombre)
        if app.exception:
            erreurs.append((page, langue, sombre, [e.message for e in app.exception]))
    assert not erreurs, erreurs


def test_pages_avec_filtres_territoriaux():
    """Pages exécutées avec un département, deux années et un secteur."""
    filtres = {"f_region": "Bretagne", "f_dep": "29", "f_annees": (2023, 2024), "f_sections": ["F"]}
    erreurs = []
    for page in PAGES:
        app = executer_page(page, "fr", False, filtres)
        if app.exception:
            erreurs.append((page, [e.message for e in app.exception]))
    assert not erreurs, erreurs


if __name__ == "__main__":
    test_cles_de_traduction_existantes()
    print("traductions OK")
    for page, langue, sombre in itertools.product(PAGES, LANGUES, THEMES):
        app = executer_page(page, langue, sombre)
        etat = "OK" if not app.exception else f"ERREUR {[e.message for e in app.exception]}"
        print(f"{page:28s} {langue} {'sombre' if sombre else 'clair ':6s} {etat}")
    test_pages_avec_filtres_territoriaux()
    print("filtres territoriaux OK")
