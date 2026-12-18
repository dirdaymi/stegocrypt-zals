"""Tests des formats d'image et des cas limites de la chaîne StegoCrypt."""

import numpy as np
import pytest
from PIL import Image

from stegocrypt import StegoError, hide, reveal
from stegocrypt.stego_lsb import capacity_bytes, embed, extract


@pytest.fixture
def cover(tmp_path):
    rng = np.random.default_rng(42)
    arr = rng.integers(0, 256, (80, 100, 3), dtype=np.uint8)
    path = tmp_path / "cover.png"
    Image.fromarray(arr).save(path)
    return path


def test_message_vide(cover, tmp_path):
    out = tmp_path / "vide.png"
    hide(cover, b"", "pw", out)
    assert reveal(out, "pw") == b""


def test_fichier_binaire_tous_les_octets(cover, tmp_path):
    payload = bytes(range(256)) + b"\x00\xff\x00" * 20
    out = tmp_path / "binaire.png"
    hide(cover, payload, "pw", out, disperse=False)
    assert reveal(out, "pw", disperse=False) == payload


def test_image_trop_petite_pour_la_trame(tmp_path):
    path = tmp_path / "mini.png"
    Image.fromarray(np.zeros((1, 1, 3), dtype=np.uint8)).save(path)
    assert capacity_bytes(1, 1) == 0
    with pytest.raises(StegoError, match="en-tête"):
        embed(path, b"", tmp_path / "mini_stego.png")


def test_image_niveaux_de_gris_convertie(tmp_path):
    arr = np.arange(80 * 100, dtype=np.uint8).reshape(80, 100)
    path = tmp_path / "gris.png"
    Image.fromarray(arr, "L").save(path)
    out = tmp_path / "gris_stego.png"
    payload = b"niveaux de gris"
    embed(path, payload, out)
    assert Image.open(out).mode == "RGB"
    assert extract(out) == payload


def test_image_palette_convertie(tmp_path):
    arr = np.random.default_rng(3).integers(0, 256, (60, 80), dtype=np.uint8)
    path = tmp_path / "palette.png"
    Image.fromarray(arr, "P").save(path)
    out = tmp_path / "palette_stego.png"
    payload = b"image palette"
    embed(path, payload, out)
    assert Image.open(out).mode == "RGB"
    assert extract(out) == payload


def test_longueur_de_trame_incoherente(cover, tmp_path):
    out = tmp_path / "longueur_corrompue.png"
    embed(cover, b"abc", out)

    image = Image.open(out).convert("RGB")
    rgb = np.array(image)
    flat = rgb.reshape(-1)
    # En séquentiel, les 32 bits après le marqueur ZS encodent la longueur.
    flat[16:48] = (flat[16:48] & 0xFE) | 1
    Image.fromarray(flat.reshape(rgb.shape)).save(out)

    with pytest.raises(StegoError, match="Longueur incohérente"):
        extract(out)
