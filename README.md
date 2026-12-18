# StegoCrypt — LSB + AES-256-GCM

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Tests-27%20passing-34D399)](rapport/resultats/tests.txt)

Projet de cryptographie — Mundiapolis, sujet 4 — **groupe ZALS**.

Finalisation technique, expérimentale et documentaire organisée par **Louki (`dirdaymi`)**.

StegoCrypt chiffre un message ou un fichier avec **AES-256-GCM**, dérive la clé avec **scrypt**, puis cache le bloc obtenu dans les bits de poids faible d’une image PNG. L’extraction inverse vérifie la trame et le tag GCM avant de rendre le message.

> **Périmètre :** prototype pédagogique. La méthode réduit la visibilité du message dans les conditions mesurées ; elle ne garantit ni indétectabilité, ni anonymat, ni robustesse après recompression ou redimensionnement.

## Fonctionnalités

- AES-256-GCM avec sel et nonce aléatoires ;
- scrypt `N=2^15, r=8, p=1` et clé de 256 bits ;
- insertion LSB séquentielle ou dispersée par mot de passe ;
- messages Unicode et fichiers binaires ;
- images RGB/RGBA, niveaux de gris et palette converties ;
- conservation du canal alpha et sortie PNG obligatoire ;
- CLI `capacite`, `cacher`, `reveler`, `analyser` ;
- PSNR, entropie, plans LSB, différences et attaque du χ² ;
- console UTF-8 corrigée pour Windows, y compris CP1252 ;
- **27 tests** unitaires et d’intégration ;
- expériences, rapport PDF, PowerPoint et figures reproductibles.

## Architecture

```text
Message ou fichier
       │
       ▼
scrypt(mot de passe, sel aléatoire)
       │
       ▼
AES-256-GCM
       │ version | sel | nonce | chiffré | tag
       ▼
Trame "ZS" + longueur sur 32 bits
       │
       ▼
Insertion LSB séquentielle ou dispersée
       │
       ▼
Image PNG stégo
```

Le chiffrement ajoute **45 octets** au message et la trame **6 octets**, soit **51 octets de surcoût total**.

## Installation

Python **3.11 ou plus récent** est recommandé.

```bash
git clone https://github.com/dirdaymi/stegocrypt-zals.git
cd stegocrypt-zals
python -m venv .venv
```

Activer l’environnement :

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Pour utiliser le programme :

```bash
python -m pip install -r requirements.txt
```

Pour exécuter les tests, les expériences et la génération documentaire :

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Pour retrouver exactement les versions de l’environnement du rapport :

```bash
python -m pip install -r requirements-lock.txt
```

## Utilisation

```bash
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -m "Message secret"
python -m stegocrypt cacher demo/images/couverture.png secret.png -f document.txt
python -m stegocrypt reveler secret.png
python -m stegocrypt reveler secret.png -o document_recupere.txt
python -m stegocrypt analyser demo/images/couverture.png secret.png --dossier resultats
```

Le mot de passe est demandé sans être affiché. Pour un vrai secret, préférer `-f` à `-m`, dont le texte reste dans l’historique du terminal. Ne jamais utiliser les mots de passe publics de la démonstration ailleurs.

L’option `--sequentiel`, disponible avec `cacher` et `reveler`, désactive la dispersion. Elle sert à la pédagogie et à la démonstration du χ².

## Démonstrations et reproduction

Démonstration guidée en sept actes :

```bash
python demo/demo_complete.py
```

Choisir une autre image, un remplissage ou un dossier de sortie :

```bash
python demo/demo_complete.py --image demo/images/ma_photo.png --remplissage 0.05 --dossier demo/resultats/test
```

Régénérer toutes les preuves du rapport :

```bash
python demo/experiences.py
```

Régénérer le rapport et la présentation :

```bash
python tools/generate_livrables.py
```

La génération PDF utilise Chrome, Chromium ou Edge en mode headless. Utiliser `--chrome chemin/vers/navigateur` si nécessaire, ou `--skip-pdf` pour générer seulement HTML, Markdown et PowerPoint.

## Validation du dépôt et CI optionnelle

```bash
python tools/validate_depot.py
```

Ce contrôle vérifie les fichiers requis, les liens Markdown, les PDF, les 14 diapositives, les notes orateur et l’absence de chemins personnels dans les livrables.

Un modèle de workflow Ubuntu/Windows est fourni dans `tools/github-actions-ci.yml`. Pour activer GitHub Actions, le copier vers `.github/workflows/ci.yml` puis committer avec un compte autorisé à modifier les workflows (scope OAuth `workflow`). Cette activation est optionnelle : tous les contrôles sont déjà exécutables localement.

## Résultats archivés

Mesures sur l’image publique fournie `couverture.png`, 600 × 400 pixels :

| Message | PSNR mesuré |
|---:|---:|
| 100 octets | 78,77 dB |
| 1 Kio | 70,37 dB |
| 10 Kio | 60,57 dB |
| 50 % de la capacité | 54,15 dB |

- capacité après trame : **89 994 octets** ;
- récupération du message : exacte avec le bon mot de passe ;
- mauvais mot de passe et chiffré modifié : refusés ;
- JPEG 95/75 et redimensionnement : message perdu ;
- χ² à 50 % et 5 % : mode séquentiel détecté dans la zone écrite ;
- médiane scrypt : **69,5 ms** sur l’environnement du rapport.

Ces valeurs ne sont pas présentées comme des mesures sur une photo personnelle. Les données et journaux sont dans [`rapport/resultats/`](rapport/resultats/).

## Livrables

- [Rapport PDF](rapport/StegoCrypt_Rapport.pdf) — 14 pages ;
- [Rapport HTML autonome](rapport/StegoCrypt_Rapport.html) ;
- [Rapport source Markdown](rapport/RAPPORT.md) ;
- [Présentation PowerPoint](presentation/StegoCrypt_Expose.pptx) — 14 diapositives avec notes ;
- [Présentation PDF](presentation/StegoCrypt_Expose.pdf) ;
- [Présentation HTML autonome](presentation/StegoCrypt_Expose.html) ;
- [Guide oral en solo](presentation/GUIDE-ORAL.md) ;
- [Questions du jury](presentation/QUESTIONS-JURY.md) ;
- [Matrice exigences/tests](rapport/matrice-exigences.md) ;
- [Suivi des corrections](CORRECTIONS-A-FAIRE.md).

## Structure du dépôt

```text
stegocrypt-zals/
├── stegocrypt/              # bibliothèque et CLI
├── tests/                   # 27 tests
├── demo/                    # démonstration et expériences
├── rapport/                 # rapport, figures et données brutes
├── presentation/            # sources et livrables de l'exposé
├── tools/                   # génération documentaire
├── tools/github-actions-ci.yml # modèle de CI à activer
├── requirements*.txt
└── CORRECTIONS-A-FAIRE.md
```

## Limites de sécurité

- Transmettre le PNG **comme fichier sans recompression**.
- Un PSNR élevé ne prouve pas l’indétectabilité statistique.
- La dispersion ne remplace pas le chiffrement.
- GCM protège les données cachées extraites, pas nécessairement chaque pixel inutilisé.
- Une couverture connue peut être comparée au stégo-objet.
- Un mot de passe faible reste vulnérable malgré scrypt.
- La permutation complète peut consommer beaucoup de mémoire sur une très grande image.

## Contributions et attribution

La mention du groupe initial **Soufiane & Louki (ZALS)** est conservée. Cette version organise la finalisation en autonomie dans le dépôt de Louki : corrections, tests supplémentaires, expériences reproductibles, documentation et présentation. Aucune relecture croisée ou pull request fictive n’est revendiquée.

L’image `couverture.png` provient de la collection d’exemples scikit-image (`coffee`) : https://scikit-image.org/docs/stable/auto_examples/data/plot_general.html

Les primitives AES-GCM et scrypt sont fournies par [PyCA `cryptography`](https://cryptography.io/). Les autres dépendances et références sont citées dans le rapport.

Projet académique publié pour consultation. Aucune licence open source explicite n’est déclarée tant que l’ensemble des droits et contributions n’a pas été validé.
