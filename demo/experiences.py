"""Rejoue toutes les mesures citées dans le rapport.

    python demo/experiences.py
    python demo/experiences.py --image demo/images/ma_photo.png

Les images stégo intermédiaires restent dans demo/resultats/ (ignoré par Git).
Les journaux, données et figures utiles sont écrits dans rapport/.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from stegocrypt import hide  # noqa: E402
from stegocrypt.analyse import changed_fraction, chi_square_attack, psnr  # noqa: E402
from stegocrypt.console import configure_console  # noqa: E402
from stegocrypt.crypto_aes import OVERHEAD, derive_key  # noqa: E402
from stegocrypt.stego_lsb import capacity_bytes  # noqa: E402

PASSWORD = "Mundiapolis-2026!"
FIGURE_NAMES = ("figure_chi2.png", "figure_comparaison.png", "figure_histogramme.png")


def run_demo(cover: Path, filling: float, label: str, results: Path, figures: Path) -> Path:
    work = ROOT / "demo" / "resultats" / f"experience-{label}"
    command = [
        sys.executable,
        str(ROOT / "demo" / "demo_complete.py"),
        "--image", str(cover),
        "--remplissage", str(filling),
        "--dossier", str(work),
    ]
    completed = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log = completed.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    # Ne pas enregistrer de chemin utilisateur absolu dans les preuves publiées.
    log = log.replace(str(ROOT), "<projet>").replace(str(cover), cover.name)
    (results / f"demo-{label}.txt").write_text(log, encoding="utf-8", newline="\n")
    if completed.returncode:
        raise RuntimeError(f"La démonstration {label} a échoué ; voir demo-{label}.txt")
    for name in FIGURE_NAMES:
        shutil.copy2(work / name, figures / name.replace(".png", f"-{label}.png"))
    return work


def measure_chi2(cover: Path, work50: Path, work05: Path, results: Path) -> None:
    """Conserve les 100 points des trois courbes, notamment autour de 5 %."""
    data = {}
    for label, work in (("50", work50), ("05", work05)):
        paths = {
            "originale": cover,
            "sequentiel": work / "chi2_sequentiel.png",
            "disperse": work / "chi2_disperse.png",
        }
        data[label] = {
            name: [[round(part, 4), round(probability, 8)]
                   for part, probability in chi_square_attack(path, steps=100)]
            for name, path in paths.items()
        }
    (results / "chi2.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def measure_psnr(cover: Path, results: Path, figures: Path) -> list[dict]:
    w, h = Image.open(cover).size
    cap = capacity_bytes(w, h)
    sizes = [100, 1024, 10240, int(cap * 0.5) - OVERHEAD]
    labels = ["100 octets", "1 Kio", "10 Kio", "50 % capacité"]
    rng = np.random.default_rng(20261218)
    work = ROOT / "demo" / "resultats" / "experience-psnr"
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for label, size in zip(labels, sizes):
        if size < 0:
            raise ValueError("Image trop petite pour la série de mesures PSNR.")
        payload = rng.bytes(size)
        out = work / f"psnr-{size}.png"
        hide(cover, payload, PASSWORD, out, disperse=False)
        row = {
            "categorie": label,
            "message_octets": size,
            "bloc_chiffre_octets": size + OVERHEAD,
            "psnr_db": round(psnr(cover, out), 4),
            "octets_modifies_pourcent": round(changed_fraction(cover, out) * 100, 6),
        }
        rows.append(row)
        print(f"PSNR {label:14s} : {row['psnr_db']:.2f} dB")

    with (results / "psnr.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    fig, ax = plt.subplots(figsize=(8, 4.4))
    x = np.arange(len(rows))
    values = [row["psnr_db"] for row in rows]
    bars = ax.bar(x, values, color=["#0f766e", "#2563eb", "#7c3aed", "#dc2626"])
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set_xticks(x, labels)
    ax.set_ylabel("PSNR (dB)")
    ax.set_ylim(0, max(values) + 12)
    ax.set_title("Imperceptibilité mesurée selon la taille du message")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(figures / "figure-psnr.png", dpi=160)
    plt.close(fig)
    return rows


def measure_scrypt() -> dict:
    timings = []
    for _ in range(5):
        start = time.perf_counter()
        derive_key("mot-de-passe-de-mesure", b"\x00" * 16)
        timings.append(time.perf_counter() - start)
    median = statistics.median(timings)
    return {
        "essais": 5,
        "median_secondes": round(median, 6),
        "min_secondes": round(min(timings), 6),
        "max_secondes": round(max(timings), 6),
        "dictionnaire_10_millions_jours": round(median * 10_000_000 / 86400, 3),
        "note": "Estimation sur un seul processus, sans parallélisme ni matériel spécialisé.",
    }


def dependency_versions() -> dict:
    names = ("cryptography", "pillow", "numpy", "scipy", "matplotlib", "pytest")
    return {name: importlib.metadata.version(name) for name in names}


def main() -> None:
    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default=str(ROOT / "demo" / "images" / "couverture.png"))
    args = parser.parse_args()
    cover = Path(args.image).resolve()
    if not cover.is_file():
        parser.error(f"Image introuvable : {cover}")

    report = ROOT / "rapport"
    results = report / "resultats"
    figures = report / "figures"
    results.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)

    print("Démonstration à 50 % de remplissage…")
    work50 = run_demo(cover, 0.50, "50", results, figures)
    print("Démonstration à 5 % de remplissage…")
    work05 = run_demo(cover, 0.05, "05", results, figures)
    print("Mesures χ² détaillées…")
    measure_chi2(cover, work50, work05, results)
    print("Mesures PSNR…")
    psnr_rows = measure_psnr(cover, results, figures)
    print("Mesure du coût de scrypt…")
    scrypt = measure_scrypt()

    tests = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    tests_log = tests.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    (results / "tests.txt").write_text(tests_log, encoding="utf-8", newline="\n")
    if tests.returncode:
        raise RuntimeError("Les tests ont échoué ; voir rapport/resultats/tests.txt")

    w, h = Image.open(cover).size
    data = {
        "protocole": {
            "date": "2026-12-18",
            "image": cover.name,
            "sha256_image": hashlib.sha256(cover.read_bytes()).hexdigest(),
            "largeur": w,
            "hauteur": h,
            "capacite_octets": capacity_bytes(w, h),
            "mot_de_passe_public_demo": PASSWORD,
            "avertissement": "Les mesures utilisent l'image de démonstration fournie, pas une photo personnelle.",
        },
        "environnement": {
            "python": platform.python_version(),
            "systeme": platform.system(),
            "plateforme": platform.platform(),
            "dependances": dependency_versions(),
        },
        "psnr": psnr_rows,
        "scrypt": scrypt,
        "tests": tests_log.strip().splitlines()[-1],
    }
    (results / "mesures.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    versions = [
        f"Python {platform.python_version()}",
        platform.platform(),
        *(f"{name} {version}" for name, version in dependency_versions().items()),
    ]
    (results / "versions.txt").write_text(
        "\n".join(versions) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"Terminé : résultats dans {results} et figures dans {figures}")


if __name__ == "__main__":
    main()
