"""Tests d'intégration de la ligne de commande dans un processus réel."""

from pathlib import Path
import os
import subprocess
import sys

import pytest

from stegocrypt import hide

ROOT = Path(__file__).resolve().parents[1]
COVER = ROOT / "demo" / "images" / "couverture.png"


def run_cli(*args, encoding="utf-8"):
    env = os.environ.copy()
    # Force le défaut historique Windows pour vérifier que le programme se
    # reconfigure bien au lieu de dépendre du réglage du terminal.
    env["PYTHONIOENCODING"] = "cp1252"
    env["PYTHONUTF8"] = "0"
    return subprocess.run(
        [sys.executable, "-m", "stegocrypt", *map(str, args)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        check=False,
    )


def test_cli_aller_retour_fichier_binaire(tmp_path):
    original = tmp_path / "original.bin"
    recovered = tmp_path / "recupere.bin"
    stego = tmp_path / "secret.png"
    payload = bytes(range(256)) * 2
    original.write_bytes(payload)

    hidden = run_cli("cacher", COVER, stego, "-f", original,
                     "--mot-de-passe", "pw-test", "--sequentiel")
    assert hidden.returncode == 0, hidden.stderr.decode(encoding="utf-8", errors="replace")

    revealed = run_cli("reveler", stego, "-o", recovered,
                       "--mot-de-passe", "pw-test", "--sequentiel")
    assert revealed.returncode == 0, revealed.stderr.decode(encoding="utf-8", errors="replace")
    assert recovered.read_bytes() == payload


def test_cli_analyser_ne_plante_pas_en_cp1252(tmp_path):
    stego = tmp_path / "secret.png"
    hide(COVER, b"test encodage", "pw", stego, disperse=False)
    result = run_cli("analyser", COVER, stego, "--dossier", tmp_path / "resultats")
    stdout = result.stdout.decode("utf-8")
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    assert "Attaque du χ²" in stdout
    assert "PSNR" in stdout
    assert (tmp_path / "resultats" / "lsb_stego.png").is_file()


@pytest.mark.parametrize("args", [
    ("capacite", "fichier-absent.png"),
    ("cacher", COVER, "sortie.jpg", "-m", "secret", "--mot-de-passe", "pw"),
    ("cacher", COVER, "sortie.png", "-m", "secret", "--mot-de-passe", ""),
])
def test_cli_erreurs_controlees_sans_traceback(args):
    result = run_cli(*args)
    stderr = result.stderr.decode("utf-8")
    assert result.returncode == 1
    assert stderr.startswith("Erreur :")
    assert "Traceback" not in stderr
