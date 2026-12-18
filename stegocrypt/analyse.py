"""Outils d'analyse pour la démonstration et l'exposé.

- psnr()           : qualité de l'image stégo par rapport à l'originale (dB).
- lsb_plane()      : image noir/blanc du plan des bits de poids faible.
- diff_map()       : carte des pixels modifiés.
- chi_square_attack() : attaque statistique de Westfeld & Pfitzmann (1999),
  appliquée sur des portions croissantes de l'image (lecture séquentielle).
- entropy_bits()   : entropie de Shannon d'une suite d'octets (bits/octet).
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.stats import chi2

from .stego_lsb import load_rgb


def psnr(original_path: str | Path, stego_path: str | Path) -> float:
    a, _ = load_rgb(original_path)
    b, _ = load_rgb(stego_path)
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return float("inf") if mse == 0 else 10 * math.log10(255**2 / mse)


def changed_fraction(original_path: str | Path, stego_path: str | Path) -> float:
    """Part des octets de couleur réellement modifiés (≈ moitié des bits écrits)."""
    a, _ = load_rgb(original_path)
    b, _ = load_rgb(stego_path)
    return float(np.mean(a != b))


def lsb_plane(path: str | Path, out_path: str | Path, channel: int = 0) -> None:
    """Enregistre le plan LSB d'un canal (0=R, 1=G, 2=B) : bit 1 -> blanc, 0 -> noir."""
    rgb, _ = load_rgb(path)
    plane = (rgb[..., channel] & 1) * 255
    Image.fromarray(plane.astype(np.uint8)).save(out_path)


def diff_map(original_path: str | Path, stego_path: str | Path, out_path: str | Path) -> None:
    """Pixels modifiés en blanc, inchangés en noir."""
    a, _ = load_rgb(original_path)
    b, _ = load_rgb(stego_path)
    changed = np.any(a != b, axis=2).astype(np.uint8) * 255
    Image.fromarray(changed).save(out_path)


def chi_square_attack(path: str | Path, steps: int = 20) -> list[tuple[float, float]]:
    """Retourne [(part de l'image analysée, probabilité d'insertion)].

    Idée : remplacer les LSB par des bits aléatoires (message chiffré) égalise les
    effectifs des paires de valeurs (2k, 2k+1). Dans une image naturelle, ces paires
    ont des effectifs différents. Le test du χ² mesure à quel point les paires sont
    « trop égales » : une probabilité proche de 1 signale une insertion.
    """
    rgb, _ = load_rgb(path)
    flat = rgb.reshape(-1)
    results = []
    for i in range(1, steps + 1):
        part = flat[: int(flat.size * i / steps)]
        hist = np.bincount(part, minlength=256).astype(np.float64)
        even, odd = hist[0::2], hist[1::2]
        expected = (even + odd) / 2
        mask = expected > 4  # le test du χ² exige des effectifs attendus suffisants
        if mask.sum() < 2:
            results.append((i / steps, 0.0))
            continue
        stat = np.sum((even[mask] - expected[mask]) ** 2 / expected[mask])
        p = 1 - chi2.cdf(stat, mask.sum() - 1)
        results.append((i / steps, float(p)))
    return results


def entropy_bits(data: bytes) -> float:
    """Entropie de Shannon (0 à 8 bits par octet). Un bon chiffré est proche de 8."""
    if not data:
        return 0.0
    n = len(data)
    return -sum(c / n * math.log2(c / n) for c in Counter(data).values())
