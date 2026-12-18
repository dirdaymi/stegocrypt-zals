"""Démonstration complète, en 7 actes, pour l'exposé.

    cd code
    python demo/demo_complete.py                      # image fournie demo/images/couverture.png
    python demo/demo_complete.py --image ma_photo.png # votre propre photo

Produit dans demo/resultats/ :
    stego_disperse.png, stego_sequentiel.png, stego_clair.png
    figure_comparaison.png   (originale | stégo | plans LSB | pixels modifiés)
    figure_chi2.png          (attaque du χ² : séquentiel vs dispersé vs original)
    figure_histogramme.png   (paires de valeurs 2k / 2k+1)
    resultats.txt            (tous les chiffres cités dans l'exposé)
"""

from __future__ import annotations

import argparse
import io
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

from stegocrypt import DecryptionError, StegoError, encrypt, hide, reveal  # noqa: E402
from stegocrypt.console import configure_console  # noqa: E402
from stegocrypt.analyse import (changed_fraction, chi_square_attack,  # noqa: E402
                                entropy_bits, psnr)
from stegocrypt.crypto_aes import OVERHEAD  # noqa: E402
from stegocrypt.stego_lsb import capacity_bytes, embed, extract, load_rgb  # noqa: E402

PASSWORD = "Mundiapolis-2026!"
WRONG = "Mundiapolis-2025!"
SECRET = ("Rapport confidentiel ZALS — le serveur de sauvegarde sera migré "
          "le 15/01 à 02h00. Code d'accès provisoire : 7F-3A-91.")


def titre(t):
    print("\n" + "=" * 72 + f"\n{t}\n" + "=" * 72)


def main():
    configure_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default=str(ROOT / "demo" / "images" / "couverture.png"))
    ap.add_argument("--remplissage", type=float, default=0.5,
                    help="part de la capacité remplie pour la démo χ² (défaut 0.5)")
    ap.add_argument("--dossier", default=str(ROOT / "demo" / "resultats"),
                    help="dossier de sortie (défaut : demo/resultats)")
    a = ap.parse_args()
    if not 0 < a.remplissage <= 1:
        ap.error("--remplissage doit être dans l'intervalle ]0, 1]")

    out = Path(a.dossier).resolve()
    out.mkdir(parents=True, exist_ok=True)
    cover = Path(a.image)
    log = []

    def note(line=""):
        print(line)
        log.append(line)

    # ------------------------------------------------------------------ Acte 1
    titre("ACTE 1 — L'image de couverture et sa capacité")
    w, h = Image.open(cover).size
    cap = capacity_bytes(w, h)
    note(f"Image : {cover.name}, {w}×{h} px, {w*h*3} octets de couleur")
    note(f"Capacité LSB : {cap} octets ({cap/1024:.1f} Ko), "
         f"soit {cap - OVERHEAD} octets de message après chiffrement")

    # ------------------------------------------------------------------ Acte 2
    titre("ACTE 2 — Chiffrer PUIS cacher")
    msg = SECRET.encode()
    t0 = time.perf_counter()
    blob = encrypt(msg, PASSWORD)
    t_enc = time.perf_counter() - t0
    note(f"Message clair : {len(msg)} octets — « {SECRET[:50]}… »")
    note(f"Bloc AES-256-GCM : {len(blob)} octets (= {len(msg)} + {OVERHEAD} : "
         f"version 1 + sel 16 + nonce 12 + tag 16)")
    note(f"Début du chiffré (hex) : {blob[29:29+24].hex(' ')} …")
    note(f"Temps de chiffrement (dont scrypt) : {t_enc*1000:.0f} ms")

    stego = out / "stego_disperse.png"
    info = hide(cover, msg, PASSWORD, stego)
    note(f"Caché en mode {info['mode']} : {info['bits_ecrits']} bits écrits "
         f"({info['taux_remplissage']:.3%} des octets de couleur)")
    note(f"PSNR originale / stégo : {psnr(cover, stego):.2f} dB")
    note(f"Octets de couleur réellement modifiés : {changed_fraction(cover, stego):.4%}")

    # ------------------------------------------------------------------ Acte 3
    titre("ACTE 3 — Révéler avec le bon mot de passe")
    t0 = time.perf_counter()
    clair = reveal(stego, PASSWORD).decode()
    note(f"Message retrouvé ({(time.perf_counter()-t0)*1000:.0f} ms) : « {clair} »")
    note(f"Identique à l'original : {clair == SECRET}")

    # ------------------------------------------------------------------ Acte 4
    titre("ACTE 4 — Pourquoi chiffrer ? LSB seul vs LSB + AES")
    clair_png = out / "stego_clair.png"
    embed(cover, msg, clair_png)  # LSB sans chiffrement, séquentiel
    fuite = extract(clair_png)
    note(f"LSB seul : quiconque connaît la méthode lit → « {fuite.decode()[:60]}… »")
    seq = out / "stego_sequentiel.png"
    hide(cover, msg, PASSWORD, seq, disperse=False)
    brut = extract(seq)
    note(f"LSB + AES : l'extraction donne → {brut[29:29+20].hex(' ')} …")
    grand_clair = msg * 300
    grand_chiffre = encrypt(grand_clair, PASSWORD)
    note(f"Entropie sur {len(grand_clair)} octets : clair {entropy_bits(grand_clair):.2f} "
         f"bits/octet, chiffré {entropy_bits(grand_chiffre):.4f} bits/octet (max 8)")
    note("(sur un message court, l'entropie mesurée est plafonnée par sa taille : "
         f"{entropy_bits(brut):.2f} sur {len(brut)} octets)")

    # ------------------------------------------------------------------ Acte 5
    titre("ACTE 5 — Attaques sur le secret : mauvais mot de passe, falsification")
    for label, fn in [
        ("Mauvais mot de passe (mode dispersé)", lambda: reveal(stego, WRONG)),
        ("Mauvais mot de passe (mode séquentiel)", lambda: reveal(seq, WRONG, disperse=False)),
    ]:
        try:
            fn()
            note(f"{label} : ⚠ réussi (inattendu)")
        except (DecryptionError, StegoError) as e:
            note(f"{label} : refusé → {type(e).__name__}: {e}")

    # falsification : on inverse UN bit de poids faible dans la zone du chiffré
    rgb, _ = load_rgb(seq)
    flat = rgb.reshape(-1)
    flat[(6 + 40) * 8] ^= 1  # 6 octets de trame + 40 octets dans le bloc chiffré
    falsifie = out / "stego_falsifie.png"
    Image.fromarray(flat.reshape(rgb.shape)).save(falsifie)
    try:
        reveal(falsifie, PASSWORD, disperse=False)
        note("Falsification d'un bit : ⚠ non détectée")
    except DecryptionError as e:
        note(f"Falsification d'un seul bit : détectée par le tag GCM → {e}")

    # ------------------------------------------------------------------ Acte 6
    titre("ACTE 6 — Robustesse : ce que le LSB ne supporte pas")
    for q in (95, 75):
        buf = io.BytesIO()
        Image.open(stego).convert("RGB").save(buf, "JPEG", quality=q)
        rejpeg = out / f"stego_jpeg{q}.png"
        Image.open(buf).save(rejpeg)
        try:
            reveal(rejpeg, PASSWORD)
            note(f"Recompression JPEG qualité {q} : message intact (inattendu)")
        except (DecryptionError, StegoError) as e:
            note(f"Recompression JPEG qualité {q} : message perdu → {type(e).__name__}")
    img = Image.open(stego)
    redim = out / "stego_redim.png"
    img.resize((w // 2, h // 2)).resize((w, h)).save(redim)
    try:
        reveal(redim, PASSWORD)
        note("Redimensionnement : message intact (inattendu)")
    except (DecryptionError, StegoError) as e:
        note(f"Redimensionnement aller-retour : message perdu → {type(e).__name__}")

    # ------------------------------------------------------------------ Acte 7
    titre("ACTE 7 — Stéganalyse : l'attaque du χ² (Westfeld & Pfitzmann)")
    n_bytes = int(cap * a.remplissage)
    if n_bytes < OVERHEAD:
        raise ValueError("Le remplissage demandé est trop faible pour l'en-tête AES-GCM.")
    gros = b"\x00" * (n_bytes - OVERHEAD)  # le chiffré, lui, sera aléatoire
    seq_big, disp_big = out / "chi2_sequentiel.png", out / "chi2_disperse.png"
    hide(cover, gros, PASSWORD, seq_big, disperse=False)
    hide(cover, gros, PASSWORD, disp_big, disperse=True)
    steps = 20
    r_orig = chi_square_attack(cover, steps)
    r_seq = chi_square_attack(seq_big, steps)
    r_disp = chi_square_attack(disp_big, steps)
    note(f"Message de {n_bytes} octets ({a.remplissage:.0%} de la capacité)")
    note("part lue | originale | séquentiel | dispersé")
    for (x, p0), (_, p1), (_, p2) in zip(r_orig, r_seq, r_disp):
        if round(x * steps) % 2 == 0:
            note(f"  {x:5.0%}  |   {p0:5.3f}   |   {p1:5.3f}    |  {p2:5.3f}")

    fig, ax = plt.subplots(figsize=(8, 4.2))
    xs = [x * 100 for x, _ in r_orig]
    ax.plot(xs, [p for _, p in r_orig], "o-", color="#6b7280", label="Image originale")
    ax.plot(xs, [p for _, p in r_seq], "s-", color="#dc2626", label="LSB séquentiel")
    ax.plot(xs, [p for _, p in r_disp], "^-", color="#2563eb", label="LSB dispersé (clé)")
    ax.axvline(a.remplissage * 100, ls="--", color="#9ca3af")
    ax.text(a.remplissage * 100 + 1, 0.5, "fin du message", color="#6b7280")
    ax.set_xlabel("Part de l'image analysée, dans l'ordre de lecture (%)")
    ax.set_ylabel("Probabilité d'insertion")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"Attaque du χ² — message occupant {a.remplissage:.0%} de la capacité")
    ax.legend(loc="center right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out / "figure_chi2.png", dpi=150)
    plt.close(fig)

    # histogramme des paires
    a0, _ = load_rgb(cover)
    a1, _ = load_rgb(seq_big)
    zone = slice(0, int(a0.size * a.remplissage * 0.9))
    h0 = np.bincount(a0.reshape(-1)[zone], minlength=256)
    h1 = np.bincount(a1.reshape(-1)[zone], minlength=256)
    centre = int(np.argmax(h0))
    lo = max(0, (centre - 20) // 2 * 2)
    v = np.arange(lo, min(256, lo + 40))
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for axx, hh, t in [(axs[0], h0, "Originale"), (axs[1], h1, "Après insertion LSB")]:
        axx.bar(v, hh[v], color=["#2563eb" if x % 2 == 0 else "#f59e0b" for x in v])
        axx.set_title(t)
        axx.set_xlabel("Valeur d'octet (bleu = pair, orange = impair)")
    axs[0].set_ylabel("Effectif")
    fig.suptitle("Les paires (2k, 2k+1) s'égalisent après insertion d'un chiffré")
    fig.tight_layout()
    fig.savefig(out / "figure_histogramme.png", dpi=150)
    plt.close(fig)

    # ------------------------------------------------------------------ figure comparaison
    o, _ = load_rgb(cover)
    s, _ = load_rgb(seq_big)
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.5))
    axs[0, 0].imshow(o); axs[0, 0].set_title("Originale")
    axs[0, 1].imshow(s); axs[0, 1].set_title(f"Stégo ({a.remplissage:.0%} rempli, PSNR "
                                             f"{psnr(cover, seq_big):.1f} dB)")
    axs[0, 2].imshow(np.any(o != s, axis=2), cmap="gray")
    axs[0, 2].set_title("Pixels modifiés (blanc)")
    axs[1, 0].imshow(o[..., 0] & 1, cmap="gray"); axs[1, 0].set_title("Plan LSB rouge — originale")
    axs[1, 1].imshow(s[..., 0] & 1, cmap="gray"); axs[1, 1].set_title("Plan LSB rouge — séquentiel")
    d, _ = load_rgb(disp_big)
    axs[1, 2].imshow(d[..., 0] & 1, cmap="gray"); axs[1, 2].set_title("Plan LSB rouge — dispersé")
    for axx in axs.flat:
        axx.axis("off")
    fig.tight_layout()
    fig.savefig(out / "figure_comparaison.png", dpi=130)
    plt.close(fig)

    (out / "resultats.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    titre(f"Terminé. Figures et chiffres dans {out}")


if __name__ == "__main__":
    main()
