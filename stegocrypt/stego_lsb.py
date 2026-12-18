"""Stéganographie LSB (Least Significant Bit) dans une image PNG.

Principe : chaque pixel RGB contient 3 octets (R, G, B). On remplace le bit de
poids faible de chaque octet par un bit du message. Une valeur de 200 devient 200
ou 201 : une différence de 1 sur 255, invisible à l'œil.

Trame cachée dans l'image :

    +----------------+-------------------+------------------------+
    | marqueur "ZS"  | longueur (32 bits)| charge utile           |
    | 2 octets       | 4 octets, big-end.| `longueur` octets      |
    +----------------+-------------------+------------------------+

Ordre des bits :
- mode « séquentiel » (key=None) : pixels lus de gauche à droite, haut en bas ;
- mode « dispersé » (key fourni) : positions mélangées par une permutation
  pseudo-aléatoire dérivée de la clé. Sans la clé, on ne sait pas où lire, et les
  modifications sont réparties sur toute l'image (plus dur à détecter).

Capacité : largeur × hauteur × 3 bits, moins les 48 bits de la trame.
Le canal alpha éventuel est conservé tel quel. La sortie DOIT être en PNG
(compression sans perte) : un JPEG détruirait les bits de poids faible.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

MAGIC = b"ZS"
LEN_BYTES = 4
FRAME_HEADER = len(MAGIC) + LEN_BYTES  # 6 octets


class StegoError(Exception):
    """Image trop petite, aucun message trouvé, format de sortie invalide…"""


# --------------------------------------------------------------------------- outils

def load_rgb(path: str | Path) -> tuple[np.ndarray, Image.Image]:
    """Charge l'image ; retourne (tableau RGB uint8 H×W×3, image d'origine)."""
    img = Image.open(path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
    arr = np.array(img, dtype=np.uint8)
    return arr[..., :3].copy(), img


def capacity_bytes(width: int, height: int) -> int:
    """Nombre d'octets de charge utile disponible après l'en-tête de trame."""
    return max(0, (width * height * 3) // 8 - FRAME_HEADER)


def _order(n: int, key: bytes | None) -> np.ndarray:
    """Ordre des positions d'écriture : séquentiel ou permutation dérivée de la clé."""
    if key is None:
        return np.arange(n)
    seed = int.from_bytes(hashlib.sha256(b"stegocrypt-perm-v1" + key).digest()[:8], "big")
    return np.random.default_rng(seed).permutation(n)


def permutation_key(password: str) -> bytes:
    """Clé de dispersion dérivée du mot de passe (distincte de la clé AES).

    scrypt avec un sel fixe : le sel AES est caché DANS l'image, on ne peut donc pas
    l'utiliser pour savoir où lire. Le coût scrypt freine quand même la recherche
    exhaustive de la permutation.
    """
    return hashlib.scrypt(password.encode("utf-8"), salt=b"stegocrypt-perm-salt-v1",
                          n=2**14, r=8, p=1, dklen=32)


# --------------------------------------------------------------------------- cacher

def embed(cover_path: str | Path, payload: bytes, out_path: str | Path,
          key: bytes | None = None) -> dict:
    """Cache `payload` dans l'image `cover_path` et écrit `out_path` (PNG)."""
    out_path = Path(out_path)
    if out_path.suffix.lower() != ".png":
        raise StegoError("Le fichier de sortie doit être un .png (format sans perte).")

    rgb, original = load_rgb(cover_path)
    h, w, _ = rgb.shape
    cap = capacity_bytes(w, h)
    if len(payload) > cap:
        raise StegoError(f"Message trop long : {len(payload)} octets, capacité {cap} octets.")

    frame = MAGIC + len(payload).to_bytes(LEN_BYTES, "big") + payload
    bits = np.unpackbits(np.frombuffer(frame, dtype=np.uint8))

    flat = rgb.reshape(-1)  # vue à plat : R0 G0 B0 R1 G1 B1 ...
    if bits.size > flat.size:
        raise StegoError("Image trop petite pour contenir l'en-tête de la trame.")
    positions = _order(flat.size, key)[: bits.size]
    flat[positions] = (flat[positions] & 0xFE) | bits  # remplace le bit de poids faible

    stego = rgb.reshape(h, w, 3)
    if original.mode == "RGBA":
        alpha = np.array(original)[..., 3:4]
        stego = np.concatenate([stego, alpha], axis=2)
    Image.fromarray(stego).save(out_path, format="PNG", optimize=True)

    return {
        "largeur": w, "hauteur": h,
        "capacite_octets": cap,
        "charge_octets": len(payload),
        "bits_ecrits": int(bits.size),
        "taux_remplissage": bits.size / flat.size,
        "mode": "dispersé" if key is not None else "séquentiel",
    }


# --------------------------------------------------------------------------- extraire

def extract(stego_path: str | Path, key: bytes | None = None) -> bytes:
    """Lit la trame cachée et retourne la charge utile."""
    rgb, _ = load_rgb(stego_path)
    flat = rgb.reshape(-1)
    order = _order(flat.size, key)

    def read_bytes(start_bit: int, n_bytes: int) -> bytes:
        idx = order[start_bit : start_bit + n_bytes * 8]
        if idx.size < n_bytes * 8:
            raise StegoError("Longueur annoncée supérieure à la capacité de l'image.")
        return np.packbits(flat[idx] & 1).tobytes()

    header = read_bytes(0, FRAME_HEADER)
    if header[: len(MAGIC)] != MAGIC:
        raise StegoError("Aucun message trouvé (marqueur absent) : mauvaise image, "
                         "mauvaise clé de dispersion, ou image recompressée.")
    length = int.from_bytes(header[len(MAGIC):], "big")
    if length > capacity_bytes(rgb.shape[1], rgb.shape[0]):
        raise StegoError("Longueur incohérente : trame corrompue.")
    return read_bytes(FRAME_HEADER * 8, length)
