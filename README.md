# StegoCrypt — message chiffré AES-256-GCM caché par LSB dans une image

Projet de cryptographie, Mundiapolis, sujet 4 — **Soufiane & Louki (groupe ZALS)**.

```
message ──► AES-256-GCM (clé = scrypt(mot de passe, sel)) ──► bloc chiffré
bloc chiffré ──► trame "ZS" + longueur ──► bits de poids faible des pixels (ordre dispersé par clé) ──► image .png
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q                # 16 tests doivent passer
```

## Utilisation

```bash
python -m stegocrypt capacite  demo/images/couverture.png
python -m stegocrypt cacher    demo/images/couverture.png secret.png -m "Message secret"
python -m stegocrypt cacher    demo/images/couverture.png secret.png -f document.txt
python -m stegocrypt reveler   secret.png
python -m stegocrypt reveler   secret.png -o document_recupere.txt
python -m stegocrypt analyser  demo/images/couverture.png secret.png --dossier resultats
```

Le mot de passe est demandé au clavier. Pour un vrai secret, préférez `-f fichier`
à `-m "…"` : le texte passé avec `-m` reste dans l'historique du terminal.

Option `--sequentiel` (avec `cacher` **et** `reveler`) : écrit les bits dans l'ordre des
pixels, sans dispersion. Sert uniquement à montrer l'attaque du χ².

## Démonstration complète (exposé)

```bash
python demo/demo_complete.py                         # image fournie
python demo/demo_complete.py --image ma_photo.png    # votre photo (PNG, ou JPEG converti)
```

Résultats dans `demo/resultats/` : figures et `resultats.txt`.

## Arborescence

| Fichier | Rôle | Responsable |
|---|---|---|
| `stegocrypt/crypto_aes.py` | AES-256-GCM + scrypt, format du bloc | Soufiane |
| `stegocrypt/stego_lsb.py` | insertion / extraction LSB, trame, dispersion | Louki |
| `stegocrypt/__init__.py` | chaîne `hide()` / `reveal()` | Louki |
| `stegocrypt/__main__.py` | ligne de commande | Louki |
| `stegocrypt/analyse.py` | PSNR, plans LSB, attaque du χ², entropie | Soufiane |
| `tests/test_stegocrypt.py` | 16 tests | les deux |
| `demo/demo_complete.py` | démo en 7 actes + figures | les deux |
| `demo/falsifier.py` | inverse 1 bit pour la démo d’intégrité | Soufiane |

## Limites connues (à dire à l'oral)

- Le LSB ne survit ni à la recompression JPEG, ni au redimensionnement, ni aux réseaux
  sociaux / messageries qui recompressent les images. Envoyer le PNG **comme fichier**.
- Un message qui occupe une grande part de la capacité est détectable par stéganalyse
  (χ², RS, SPA), même dispersé. Garder un taux de remplissage faible.
- Le sel de dispersion est fixe (le sel AES est caché dans l'image, on ne peut pas s'en
  servir pour savoir où lire). La sécurité repose sur AES-GCM, pas sur le secret de la position.
