"""Interface en ligne de commande.

    python -m stegocrypt capacite  image.png
    python -m stegocrypt cacher    image.png sortie.png -m "Message secret"
    python -m stegocrypt cacher    image.png sortie.png -f secret.txt
    python -m stegocrypt reveler   sortie.png
    python -m stegocrypt analyser  image.png sortie.png --dossier resultats/

Le mot de passe est demandé au clavier (non affiché, absent de l'historique du shell).
Option --sequentiel : désactive la dispersion pseudo-aléatoire (utile pour la démo χ²).
"""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

from PIL import Image

from . import DecryptionError, StegoError, capacity_bytes, hide, reveal
from .console import configure_console
from .crypto_aes import OVERHEAD


def _password(confirm: bool, given: str | None) -> str:
    if given is not None:  # réservé aux scripts de démo / tests automatiques
        return given
    pwd = getpass.getpass("Mot de passe : ")
    if confirm and getpass.getpass("Confirmer : ") != pwd:
        sys.exit("Les mots de passe ne correspondent pas.")
    return pwd


def cmd_capacite(a):
    w, h = Image.open(a.image).size
    cap = capacity_bytes(w, h)
    print(f"{a.image} : {w}×{h} px")
    print(f"Capacité LSB : {cap} octets, soit {cap - OVERHEAD} octets de message "
          f"(AES-GCM ajoute {OVERHEAD} octets).")


def cmd_cacher(a):
    message = Path(a.fichier).read_bytes() if a.fichier else a.message.encode("utf-8")
    info = hide(a.couverture, message, _password(True, a.mot_de_passe), a.sortie,
                disperse=not a.sequentiel)
    print(f"Message de {info['octets_message']} octets chiffré ({info['charge_octets']} octets) "
          f"et caché dans {a.sortie}")
    print(f"Mode {info['mode']} — {info['bits_ecrits']} bits écrits, "
          f"remplissage {info['taux_remplissage']:.2%} de la capacité.")


def cmd_reveler(a):
    data = reveal(a.stego, _password(False, a.mot_de_passe), disperse=not a.sequentiel)
    if a.sortie:
        Path(a.sortie).write_bytes(data)
        print(f"Message déchiffré écrit dans {a.sortie} ({len(data)} octets).")
    else:
        print(data.decode("utf-8", errors="replace"))


def cmd_analyser(a):
    from .analyse import chi_square_attack, diff_map, lsb_plane, psnr

    d = Path(a.dossier)
    d.mkdir(parents=True, exist_ok=True)
    print(f"PSNR : {psnr(a.originale, a.stego):.2f} dB "
          "(au-delà de 40 dB, la différence est généralement imperceptible à l'œil)")
    lsb_plane(a.originale, d / "lsb_originale.png")
    lsb_plane(a.stego, d / "lsb_stego.png")
    diff_map(a.originale, a.stego, d / "pixels_modifies.png")
    print("Attaque du χ² (part analysée -> probabilité d'insertion) :")
    for part, p in chi_square_attack(a.stego, steps=10):
        print(f"  {part:4.0%}  {p:6.3f}  {'█' * int(p * 30)}")
    print(f"Images écrites dans {d}/")


def main(argv=None):
    configure_console()
    p = argparse.ArgumentParser(prog="stegocrypt", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("capacite", help="capacité d'une image")
    s.add_argument("image")
    s.set_defaults(func=cmd_capacite)

    s = sub.add_parser("cacher", help="chiffrer puis cacher un message")
    s.add_argument("couverture")
    s.add_argument("sortie", help="image de sortie, obligatoirement .png")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("-m", "--message")
    g.add_argument("-f", "--fichier")
    s.set_defaults(func=cmd_cacher)

    s = sub.add_parser("reveler", help="extraire puis déchiffrer")
    s.add_argument("stego")
    s.add_argument("-o", "--sortie", help="écrire le résultat dans un fichier")
    s.set_defaults(func=cmd_reveler)

    s = sub.add_parser("analyser", help="PSNR, plans LSB, carte des différences, χ²")
    s.add_argument("originale")
    s.add_argument("stego")
    s.add_argument("--dossier", default="resultats")
    s.set_defaults(func=cmd_analyser)

    for name in ("cacher", "reveler"):
        sp = sub.choices[name]
        sp.add_argument("--sequentiel", action="store_true",
                        help="écriture séquentielle, sans dispersion")
        sp.add_argument("--mot-de-passe", help=argparse.SUPPRESS)

    a = p.parse_args(argv)
    try:
        a.func(a)
    except (DecryptionError, StegoError, OSError, ValueError) as e:
        sys.exit(f"Erreur : {e}")


if __name__ == "__main__":
    main()
