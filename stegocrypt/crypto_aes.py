"""Chiffrement authentifié AES-256-GCM avec clé dérivée d'un mot de passe (scrypt).

Format du bloc chiffré produit par encrypt() :

    +---------+-----------+------------+---------------------------+
    | version | sel       | nonce      | texte chiffré + tag (16)  |
    | 1 octet | 16 octets | 12 octets  | len(message) + 16 octets  |
    +---------+-----------+------------+---------------------------+

- version : 0x01. Elle est aussi passée en « données associées » (AAD) à GCM :
  la modifier fait échouer le déchiffrement.
- sel     : aléatoire, propre à chaque message ; empêche les tables précalculées
  et garantit une clé différente à chaque chiffrement, même mot de passe.
- nonce   : aléatoire, 96 bits, jamais réutilisé avec la même clé.
- tag     : 128 bits, calculé par GCM ; garantit intégrité et authenticité.
"""

from __future__ import annotations

import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

VERSION = 0x01
SALT_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
KEY_LEN = 32  # 256 bits -> AES-256

# Paramètres scrypt : N = 2^15 (coût CPU/mémoire), r = 8, p = 1 -> environ 32 Mo et
# une fraction de seconde par dérivation. Chaque essai de mot de passe coûte autant
# à un attaquant.
SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 1

HEADER_LEN = 1 + SALT_LEN + NONCE_LEN
OVERHEAD = HEADER_LEN + TAG_LEN  # 45 octets ajoutés à chaque message


class DecryptionError(Exception):
    """Mot de passe faux, ou données modifiées / corrompues."""


def derive_key(password: str, salt: bytes) -> bytes:
    """Dérive une clé AES-256 à partir du mot de passe et du sel (scrypt)."""
    kdf = Scrypt(salt=salt, length=KEY_LEN, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)
    return kdf.derive(password.encode("utf-8"))


def encrypt(plaintext: bytes, password: str) -> bytes:
    """Chiffre `plaintext` avec AES-256-GCM. Retourne version|sel|nonce|chiffré|tag."""
    if not password:
        raise ValueError("Le mot de passe ne peut pas être vide.")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = derive_key(password, salt)
    header = bytes([VERSION])
    ciphertext_and_tag = AESGCM(key).encrypt(nonce, plaintext, header)
    return header + salt + nonce + ciphertext_and_tag


def decrypt(blob: bytes, password: str) -> bytes:
    """Déchiffre un bloc produit par encrypt(). Lève DecryptionError si échec."""
    if len(blob) < OVERHEAD:
        raise DecryptionError("Bloc trop court : aucune donnée chiffrée valide.")
    version = blob[0]
    if version != VERSION:
        raise DecryptionError(f"Version de format inconnue : {version}.")
    salt = blob[1 : 1 + SALT_LEN]
    nonce = blob[1 + SALT_LEN : HEADER_LEN]
    ciphertext_and_tag = blob[HEADER_LEN:]
    key = derive_key(password, salt)
    try:
        return AESGCM(key).decrypt(nonce, ciphertext_and_tag, blob[:1])
    except InvalidTag as exc:
        raise DecryptionError(
            "Échec de l'authentification GCM : mot de passe incorrect "
            "ou image/données modifiées."
        ) from exc
