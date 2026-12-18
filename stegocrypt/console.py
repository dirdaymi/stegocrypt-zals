"""Configuration des flux texte pour les exécutables StegoCrypt.

Python peut hériter d'un encodage console historique (par exemple CP1252 sous
Windows) qui ne représente pas tous les caractères utilisés par la démonstration.
Les points d'entrée configurent explicitement UTF-8 au lieu de dépendre d'une
variable d'environnement ou d'un réglage du terminal.
"""

from __future__ import annotations

import sys
from typing import TextIO


def configure_utf8(stream: TextIO) -> None:
    """Demande UTF-8 à un flux texte reconfigurable, sans rendre le flux invalide."""
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is None:
        return
    try:
        reconfigure(encoding="utf-8", errors="strict")
    except (OSError, ValueError):
        # Un flux déjà détaché ou fermé ne doit pas empêcher le démarrage de l'outil.
        pass


def configure_console() -> None:
    """Configure la sortie standard et la sortie d'erreur en UTF-8."""
    configure_utf8(sys.stdout)
    configure_utf8(sys.stderr)
