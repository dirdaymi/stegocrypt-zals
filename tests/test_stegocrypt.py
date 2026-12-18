"""Tests automatiques : python -m pytest -q (depuis le dossier code/)."""

import io

import numpy as np
import pytest
from PIL import Image

from stegocrypt import DecryptionError, StegoError, decrypt, encrypt, hide, reveal
from stegocrypt.crypto_aes import OVERHEAD
from stegocrypt.stego_lsb import capacity_bytes, embed, extract


@pytest.fixture
def cover(tmp_path):
    rng = np.random.default_rng(0)
    arr = rng.integers(0, 256, (120, 160, 3), dtype=np.uint8)
    p = tmp_path / "cover.png"
    Image.fromarray(arr).save(p)
    return p


# ---------------------------------------------------------------- AES-GCM
def test_vecteur_officiel_fips197_aes256():
    """FIPS 197, annexe C.3 : un bloc AES-256 brut doit donner le chiffré publié."""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    key = bytes(range(32))
    clair = bytes.fromhex("00112233445566778899aabbccddeeff")
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()  # ECB = 1 bloc, test uniquement
    assert (enc.update(clair) + enc.finalize()).hex() == "8ea2b7ca516745bfeafc49904b496089"


def test_aes_aller_retour():
    assert decrypt(encrypt(b"bonjour", "pw"), "pw") == b"bonjour"


def test_aes_mauvais_mot_de_passe():
    with pytest.raises(DecryptionError):
        decrypt(encrypt(b"bonjour", "pw"), "autre")


def test_aes_detecte_modification():
    blob = bytearray(encrypt(b"bonjour", "pw"))
    blob[-20] ^= 1  # un seul bit du chiffré inversé
    with pytest.raises(DecryptionError):
        decrypt(bytes(blob), "pw")


def test_aes_sel_et_nonce_differents():
    a, b = encrypt(b"x", "pw"), encrypt(b"x", "pw")
    assert a != b and len(a) == 1 + OVERHEAD


# ---------------------------------------------------------------- LSB
def test_lsb_aller_retour_sequentiel(cover, tmp_path):
    out = tmp_path / "s.png"
    embed(cover, b"abc" * 100, out)
    assert extract(out) == b"abc" * 100


def test_lsb_ecart_maximal_de_un(cover, tmp_path):
    out = tmp_path / "s.png"
    embed(cover, bytes(range(256)) * 10, out)
    a = np.array(Image.open(cover), dtype=int)
    b = np.array(Image.open(out), dtype=int)
    assert np.abs(a - b).max() <= 1


def test_lsb_capacite_depassee(cover, tmp_path):
    cap = capacity_bytes(160, 120)
    with pytest.raises(StegoError):
        embed(cover, b"x" * (cap + 1), tmp_path / "s.png")
    embed(cover, b"x" * cap, tmp_path / "s.png")  # pile la capacité : OK


def test_lsb_refuse_jpeg(cover, tmp_path):
    with pytest.raises(StegoError):
        embed(cover, b"x", tmp_path / "s.jpg")


def test_lsb_image_sans_message(cover):
    with pytest.raises(StegoError):
        extract(cover)


# ---------------------------------------------------------------- chaîne complète
@pytest.mark.parametrize("disperse", [True, False])
def test_chaine_complete(cover, tmp_path, disperse):
    out = tmp_path / "s.png"
    msg = "Rendez-vous à 14 h, salle B12 — ç é ✓".encode()
    hide(cover, msg, "Tr3s-S3cret!", out, disperse=disperse)
    assert reveal(out, "Tr3s-S3cret!", disperse=disperse) == msg


def test_chaine_mauvais_mot_de_passe(cover, tmp_path):
    out = tmp_path / "s.png"
    hide(cover, b"secret", "bon", out, disperse=False)
    with pytest.raises(DecryptionError):
        reveal(out, "mauvais", disperse=False)


def test_chaine_mauvais_mot_de_passe_disperse(cover, tmp_path):
    out = tmp_path / "s.png"
    hide(cover, b"secret", "bon", out)
    with pytest.raises((DecryptionError, StegoError)):
        reveal(out, "mauvais")


def test_jpeg_detruit_le_message(cover, tmp_path):
    out = tmp_path / "s.png"
    hide(cover, b"secret", "pw", out, disperse=False)
    buf = io.BytesIO()
    Image.open(out).save(buf, format="JPEG", quality=95)
    rejpeg = tmp_path / "rejpeg.png"
    Image.open(buf).save(rejpeg)
    with pytest.raises((DecryptionError, StegoError)):
        reveal(rejpeg, "pw", disperse=False)


def test_canal_alpha_conserve(tmp_path):
    rng = np.random.default_rng(1)
    arr = rng.integers(0, 256, (50, 50, 4), dtype=np.uint8)
    p = tmp_path / "rgba.png"
    Image.fromarray(arr, "RGBA").save(p)
    out = tmp_path / "s.png"
    hide(p, b"alpha", "pw", out)
    assert np.array_equal(np.array(Image.open(out))[..., 3], arr[..., 3])
    assert reveal(out, "pw") == b"alpha"
