"""Contrôles non destructifs du dépôt public et de ses livrables."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

from pypdf import PdfReader
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stegocrypt.console import configure_console  # noqa: E402

REQUIRED = [
    "README.md",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-lock.txt",
    "rapport/StegoCrypt_Rapport.pdf",
    "rapport/StegoCrypt_Rapport.html",
    "rapport/RAPPORT.md",
    "rapport/resultats/mesures.json",
    "rapport/resultats/chi2.json",
    "rapport/resultats/tests.txt",
    "presentation/StegoCrypt_Expose.pptx",
    "presentation/StegoCrypt_Expose.pdf",
    "presentation/StegoCrypt_Expose.html",
    "presentation/slides.json",
    "presentation/GUIDE-ORAL.md",
    "presentation/QUESTIONS-JURY.md",
]


def check_required_files() -> None:
    missing = [relative for relative in REQUIRED if not (ROOT / relative).is_file()]
    if missing:
        raise AssertionError("Fichiers manquants : " + ", ".join(missing))


def check_documents() -> None:
    report_pages = len(PdfReader(str(ROOT / "rapport/StegoCrypt_Rapport.pdf")).pages)
    slides_pdf = len(PdfReader(str(ROOT / "presentation/StegoCrypt_Expose.pdf")).pages)
    deck = Presentation(str(ROOT / "presentation/StegoCrypt_Expose.pptx"))
    if report_pages < 8:
        raise AssertionError(f"Rapport trop court : {report_pages} pages")
    if slides_pdf != 14 or len(deck.slides) != 14:
        raise AssertionError("La présentation doit contenir 14 diapositives en PDF et PPTX.")
    missing_notes = [index for index, slide in enumerate(deck.slides, 1)
                     if not slide.notes_slide.notes_text_frame.text.strip()]
    if missing_notes:
        raise AssertionError(f"Notes orateur absentes : {missing_notes}")
    slides = json.loads((ROOT / "presentation/slides.json").read_text(encoding="utf-8"))
    if [slide["number"] for slide in slides] != list(range(1, 15)):
        raise AssertionError("slides.json doit numéroter les diapositives de 1 à 14.")
    print(f"Documents : {report_pages} pages de rapport, 14 diapositives avec notes.")


def markdown_files() -> list[Path]:
    files = list(ROOT.glob("*.md"))
    for directory in ("rapport", "presentation"):
        files.extend((ROOT / directory).rglob("*.md"))
    return files


def check_markdown_links() -> None:
    broken = []
    link_pattern = re.compile(r"!?\[[^]]*\]\(([^)]+)\)")
    for source in markdown_files():
        text = source.read_text(encoding="utf-8")
        for target in link_pattern.findall(text):
            target = target.strip().split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if not (source.parent / target).resolve().exists():
                broken.append(f"{source.relative_to(ROOT)} -> {target}")
    if broken:
        raise AssertionError("Liens relatifs invalides :\n" + "\n".join(broken))
    print(f"Liens : {len(markdown_files())} fichiers Markdown contrôlés.")


def check_results_and_privacy() -> None:
    results = json.loads((ROOT / "rapport/resultats/mesures.json").read_text(encoding="utf-8"))
    if not results["tests"].startswith("27 passed"):
        raise AssertionError("Le résumé archivé ne correspond pas aux 27 tests attendus.")
    suspicious = []
    for directory in ("rapport", "presentation"):
        for path in (ROOT / directory).rglob("*"):
            if path.suffix.lower() not in {".md", ".txt", ".json", ".html"}:
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"[A-Za-z]:\\Users\\|/home/[^/]+/|/Users/[^/]+/", text):
                suspicious.append(str(path.relative_to(ROOT)))
    if suspicious:
        raise AssertionError("Chemins personnels détectés : " + ", ".join(suspicious))
    print("Résultats : 27 tests archivés, aucun chemin utilisateur absolu détecté.")


def main() -> None:
    configure_console()
    check_required_files()
    check_documents()
    check_markdown_links()
    check_results_and_privacy()
    print("Validation du dépôt : OK")


if __name__ == "__main__":
    main()
