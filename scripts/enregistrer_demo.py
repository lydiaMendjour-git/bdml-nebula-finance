"""Enregistrement automatique de la vidéo de démonstration (sans son).

Prérequis facultatifs : ``pip install playwright`` puis ``python -m playwright install chromium``.
Lancer l'application dans un autre terminal (``streamlit run app.py``), puis ::

    python scripts/enregistrer_demo.py --url http://localhost:8501

Chaque page est affichée pendant une durée fixe, ce qui permet de caler une
narration enregistrée séparément (voir DEMO_SCRIPT.md). Les horaires réels
de chaque séquence sont écrits dans ``demo_horaires.json``.
"""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent.parent
LARGEUR, HAUTEUR = 1440, 900
DUREE_PAGE = 12.5  # secondes par page

# (titre du menu, action spéciale au début de la séquence)
SEQUENCE = [
    ("Accueil & enjeux", None), ("Données & qualité", None), ("Tableau de bord", None), ("Tendances", None),
    ("Portefeuille clients", None), ("Fiche client", None), ("Secteurs & territoires", "clair"),
    ("Benchmark", None), ("Modèle ML", "sombre"), ("Simulateur what-if", "curseur"), ("Segmentation", None),
    ("Alertes & rapports", None), ("Recommendations", "anglais"), ("Méthodologie", "francais"),
]


class Demonstration:
    def __init__(self, page) -> None:
        self.page = page
        self.debut = time.monotonic()
        self.horaires = []

    def pause(self, s: float) -> None:
        self.page.wait_for_timeout(int(s * 1000))

    def molette(self, pixels: float) -> None:
        self.page.mouse.move(LARGEUR * 0.62, HAUTEUR * 0.6)
        self.page.mouse.wheel(0, pixels)

    def menu(self, titre: str) -> None:
        self.page.frame_locator('[data-testid="stSidebar"] iframe').last.get_by_text(titre, exact=True).click(timeout=60000)

    def barre(self, texte: str) -> None:
        self.page.locator('[data-testid="stSidebar"]').get_by_text(texte, exact=True).first.click()

    def theme(self) -> None:
        self.page.locator('[data-testid="stSidebar"] [data-testid="stCheckbox"]').first.click()

    def jouer(self) -> None:
        for i, (titre, action) in enumerate(SEQUENCE):
            fin = self.debut + (i + 1) * DUREE_PAGE
            self.horaires.append((titre, round(time.monotonic() - self.debut_video, 1)))
            if action == "anglais":
                self.barre("English")
                self.pause(4)
                titre = "Recommendations"
            elif action == "francais":
                self.barre("Français")
                self.pause(4)
            elif action in ("clair", "sombre"):
                self.theme()
                self.pause(4)
            if i > 0:
                self.menu(titre)
            self.pause(3)
            if action == "curseur":
                # Amélioration simulée : hausse de la marge EBE
                try:
                    curseur = self.page.locator('[data-testid="stMain"] [role="slider"]').first
                    curseur.focus(timeout=8000)
                    for _ in range(40):
                        self.page.keyboard.press("ArrowRight")
                    self.pause(1.5)
                except Exception:
                    pass
            # Défilement régulier jusqu'à la fin de la séquence
            while time.monotonic() < fin - 1.2:
                self.molette(110)
                self.pause(0.7)
            self.molette(-6000)
            while time.monotonic() < fin:
                self.pause(0.1)


def main() -> None:
    parseur = argparse.ArgumentParser(description="Enregistre la vidéo de démonstration.")
    parseur.add_argument("--url", default="http://localhost:8501")
    parseur.add_argument("--sortie", default=str(RACINE / "demo_nebula.webm"))
    args = parseur.parse_args()
    dossier = Path(tempfile.mkdtemp())
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        # Premier passage non filmé : met les données en cache côté serveur.
        prechauffe = navigateur.new_page()
        prechauffe.goto(args.url)
        prechauffe.wait_for_timeout(12000)
        prechauffe.close()
        contexte = navigateur.new_context(viewport={"width": LARGEUR, "height": HAUTEUR},
                                          record_video_dir=str(dossier),
                                          record_video_size={"width": LARGEUR, "height": HAUTEUR})
        page = contexte.new_page()
        demo = Demonstration(page)
        demo.debut_video = time.monotonic()
        page.goto(args.url)
        page.wait_for_timeout(9000)
        demo.debut = time.monotonic()
        demo.jouer()
        video = page.video
        contexte.close()
        navigateur.close()
        shutil.move(video.path(), args.sortie)
    (RACINE / "demo_horaires.json").write_text(json.dumps(demo.horaires, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Vidéo :", args.sortie)
    for titre, t in demo.horaires:
        print(f"  {int(t // 60)}:{t % 60:04.1f}  {titre}")


if __name__ == "__main__":
    main()
