"""StegoCrypt — cacher un message chiffré AES-256-GCM dans une image par LSB.

Projet de cryptographie, Mundiapolis — Soufiane & Louki (groupe ZALS).
"""

from .crypto_aes import DecryptionError, decrypt, encrypt
from .stego_lsb import StegoError, capacity_bytes, embed, extract, permutation_key


def hide(cover, message: bytes, password: str, out, disperse: bool = True) -> dict:
    """Chaîne complète : chiffrer (AES-GCM) PUIS cacher (LSB)."""
    blob = encrypt(message, password)
    key = permutation_key(password) if disperse else None
    info = embed(cover, blob, out, key=key)
    info["octets_message"] = len(message)
    return info


def reveal(stego, password: str, disperse: bool = True) -> bytes:
    """Chaîne inverse : extraire (LSB) PUIS déchiffrer (AES-GCM)."""
    key = permutation_key(password) if disperse else None
    blob = extract(stego, key=key)
    return decrypt(blob, password)


__all__ = ["hide", "reveal", "encrypt", "decrypt", "embed", "extract",
           "capacity_bytes", "permutation_key", "DecryptionError", "StegoError"]
