# StegoCrypt — suivi de finalisation

> **État au 18 décembre 2026 :** partie technique, expérimentale et documentaire terminée et validée. Le dépôt est public. Quelques actions humaines restent nécessaires avant une soutenance réelle.
>
> **Responsable de la finalisation :** Louki (`dirdaymi`)
> **Dépôt :** https://github.com/dirdaymi/stegocrypt-zals

## Légende

- `[x]` : réalisé et vérifié ;
- `[ ]` : encore à faire ;
- **Utilisateur** : action qui ne peut pas être réalisée honnêtement sans le présentateur, une photo ou un compte externe.

---

## 1. Résultats validés

| Domaine | Résultat | Preuve |
|---|---|---|
| Tests | **27 tests réussis** | `rapport/resultats/tests.txt` |
| Console Windows | démonstration et analyse réussies sans `PYTHONUTF8` manuel | `tests/test_cli.py` |
| Chaîne complète | chiffrement, dissimulation, extraction et déchiffrement validés | tests et journaux demo |
| Fichiers binaires | octets 0 à 255 et récupération par CLI identiques | `tests/test_cli.py` |
| Formats d'image | RGB, RGBA, niveaux de gris, palette et petites images | `tests/test_cas_limites.py` |
| Expériences | remplissages 50 % et 5 %, PSNR, scrypt, versions | `rapport/resultats/` |
| Figures | sept figures générées par le code | `rapport/figures/` |
| Rapport | **14 pages PDF**, source Markdown et HTML autonome | `rapport/` |
| Présentation | **14 diapositives**, PDF, PPTX et notes orateur | `presentation/` |
| Clone neuf | installation, tests, démo, génération et validation réussies | `rapport/resultats/validation-clone.txt` |
| Dépôt | liens relatifs, documents et chemins personnels contrôlés | `tools/validate_depot.py` |

---

## 2. Corrections et travaux terminés

### C01 — Encodage Windows

- [x] Ajouter une configuration UTF-8 commune dans `stegocrypt/console.py`.
- [x] L'utiliser dans la démonstration et la CLI.
- [x] Corriger l'échec sur `→`, `χ²` et les autres caractères Unicode.
- [x] Tester un processus initialisé avec `PYTHONIOENCODING=cp1252`.
- [x] Vérifier la démonstration complète sans variable `PYTHONUTF8`.

### C02 — Validation fonctionnelle

- [x] Créer un environnement virtuel et installer les dépendances.
- [x] Exécuter les tests : 27 réussites.
- [x] Tester `capacite`, `cacher`, `reveler` et `analyser`.
- [x] Tester `-m`, `-f` et `reveler -o`.
- [x] Vérifier un fichier binaire récupéré à l'identique.
- [x] Vérifier le mauvais mot de passe, le mot de passe vide et le JPEG refusé.
- [x] Vérifier l'absence de trace Python brute pour les erreurs CLI attendues.
- [x] Vérifier les messages vides, les trames corrompues et les images trop petites.

### C03/C04 — Démonstrations et image de référence

- [x] Exécuter les sept actes sur `demo/images/couverture.png`.
- [x] Conserver les journaux complets, les mesures et les figures.
- [x] Ajouter une option `--dossier` pour séparer les sorties.
- [x] Indiquer explicitement que l'image est publique et non personnelle.
- [ ] **Utilisateur — seulement si exigé :** ajouter une photo personnelle `ma_photo.png` et refaire les mesures.

### C05 — Stéganalyse

- [x] Régénérer la démonstration à 50 %.
- [x] Régénérer la démonstration à 5 %.
- [x] Conserver 100 points par courbe dans `rapport/resultats/chi2.json`.
- [x] Comparer originale, séquentiel et dispersé.
- [x] Documenter la localisation du message séquentiel.
- [x] Documenter les faux positifs sur petit échantillon.
- [x] Éviter toute promesse d'indétectabilité.

### C06 — Imperceptibilité

- [x] Mesurer 100 octets : 78,77 dB.
- [x] Mesurer 1 Kio : 70,37 dB.
- [x] Mesurer 10 Kio : 60,57 dB.
- [x] Mesurer environ 50 % de la capacité : 54,15 dB.
- [x] Produire `psnr.csv`, `mesures.json` et `figure-psnr.png`.
- [x] Présenter 40 dB comme un repère empirique, pas une garantie.

### C07 — Preuves graphiques et journaux

- [x] Conserver la sortie des 27 tests.
- [x] Conserver les deux journaux complets de démonstration.
- [x] Produire les figures χ², comparaison, histogramme et PSNR.
- [x] Vérifier l'absence de chemins utilisateurs et de secrets privés dans les preuves.
- [ ] **Utilisateur — seulement si des captures d'écran sont imposées :** capturer le terminal et l'exercice réalisé soi-même. Les journaux et figures sont déjà disponibles.

### C08 — Messagerie réelle

- [ ] **Utilisateur :** envoyer une image stégo comme photo puis comme document et noter le résultat réel.
- [x] Ne pas présenter la simulation JPEG comme une preuve WhatsApp.

### C09 — Annexes techniques

- [x] Rédiger `rapport/exercice-lsb.md`.
- [x] Rédiger `rapport/notes-aes.md` avec le calcul du dictionnaire.
- [x] Rédiger `rapport/analyse.md`.
- [x] Rédiger `rapport/matrice-exigences.md`.
- [x] Vérifier les références NIST, RFC, PyCA et scikit-image utilisées.

### C10 — Rapport final

- [x] Rédiger tous les chapitres dans `rapport/RAPPORT.md`.
- [x] Décrire architecture, format, deux dérivations, tests et résultats.
- [x] Inclure menaces, limites et perspectives.
- [x] Générer un rapport HTML autonome.
- [x] Générer et contrôler un PDF de 14 pages.
- [ ] **Utilisateur :** lire le rapport pour pouvoir l'expliquer et adapter les éléments personnels exigés par l'enseignant.

### C11 — Exposé en solo

- [x] Produire 14 diapositives depuis `presentation/slides.json`.
- [x] Adapter les durées et transitions à un seul présentateur.
- [x] Intégrer les notes à toutes les diapositives PowerPoint.
- [x] Exporter en PPTX, PDF, HTML et Markdown.
- [x] Rédiger `GUIDE-ORAL.md` et `QUESTIONS-JURY.md`.
- [x] Décrire honnêtement la finalisation en autonomie.
- [ ] **Utilisateur :** faire une répétition chronométrée et répondre aux questions à voix haute.

### C12 — Plan B

- [x] Préparer PDF, HTML, journaux et figures utilisables hors ligne.
- [x] Documenter le plan B dans `presentation/GUIDE-ORAL.md`.
- [ ] **Utilisateur :** enregistrer une courte vidéo de la démonstration réelle si elle est exigée.
- [ ] **Utilisateur :** tester les fichiers sur le PC de la salle et sur une clé USB.

### C13/C14/C15 — Dépôt public

- [x] Initialiser Git dans `code/` avec `main` et `origin`.
- [x] Exclure environnements, caches, résultats temporaires et secrets.
- [x] Normaliser les fins de ligne avec `.gitattributes`.
- [x] Rédiger un README d'installation et d'utilisation.
- [x] Ajouter `NOTICE.md` sans inventer de licence ou de contribution.
- [x] Séparer dépendances runtime, développement et versions verrouillées.
- [x] Organiser des commits thématiques.
- [x] Cloner le dépôt dans un dossier neuf.
- [x] Réinstaller depuis `requirements-lock.txt`.
- [x] Refaire tests, démo, génération et validation dans ce clone.

### C16 — Rigueur des affirmations

- [x] Ne pas assimiler PSNR élevé et indétectabilité.
- [x] Préciser la portée de GCM sur les données extraites.
- [x] Rappeler le risque d'un mot de passe faible.
- [x] Distinguer simulation JPEG et test de messagerie réel.
- [x] Distinguer test de la primitive FIPS et validation de l'application.

### C17 — Tests renforcés

- [x] Ajouter un test de régression CP1252 en sous-processus.
- [x] Tester message vide et fichier binaire.
- [x] Tester longueur de trame incohérente.
- [x] Tester image trop petite.
- [x] Tester niveaux de gris et palette.
- [x] Tester erreurs CLI sans trace brute.

### C18 — Reproductibilité et CI

- [x] Déplacer pytest et les outils documentaires dans `requirements-dev.txt`.
- [x] Ajouter `requirements-lock.txt`.
- [x] Ajouter les versions mesurées dans le rapport.
- [x] Préparer un modèle de CI Ubuntu/Windows ; activation différée car elle exige la permission OAuth `workflow`.
- [x] Ajouter `tools/validate_depot.py`.

### Améliorations facultatives

- [x] Documenter la mémoire de la permutation complète.
- [ ] Interface graphique.
- [ ] LSB matching.
- [ ] Argon2id dans une nouvelle version de format.
- [ ] Démonstration « image dans l'image ».

Ces quatre dernières extensions sont des bonus, pas des manques du sujet.

---

## 3. Actions restantes avant la soutenance

1. **Lire et comprendre** le rapport, les 14 diapositives et les réponses au jury.
2. **Répéter** la présentation en respectant environ 15 minutes.
3. **Tester le plan B** sur le PC de présentation et sans réseau.
4. **Enregistrer la vidéo** si elle est demandée.
5. **Ajouter une photo personnelle et refaire les mesures** uniquement si le sujet l'exige.
6. **Faire le test de messagerie réel** uniquement si vous souhaitez le présenter.
7. Vérifier les consignes de l'enseignant : format du rapport, nombre de pages, durée et captures obligatoires.

Pour régénérer après une nouvelle image :

```bash
python demo/experiences.py --image demo/images/ma_photo.png
python tools/generate_livrables.py
python tools/validate_depot.py
```

Après une modification personnelle :

```bash
git status
git add <fichiers>
git diff --cached
git commit -m "docs: personnaliser les resultats du rendu"
git push
```

---

## 4. Historique des commits de finalisation

| Commit | Objet |
|---|---|
| `9c53d4b` | version initiale publiée |
| `9b3af02` | plan de corrections |
| `682a9b0` | console Windows et cas limites |
| `5aff105` | expériences et résultats reproductibles |
| `82ca048` | rapport et support oral sources |
| `d75e5b7` | exports PDF, HTML et PowerPoint |
| — | README, modèle de CI, dépendances et validation du dépôt |

## 5. Conclusion du suivi

La partie réalisable sans le présentateur est terminée : **code corrigé, tests, mesures, figures, rapport, présentation, documentation et clone de validation**. Le projet ne doit pas être présenté comme un test sur photo personnelle, un test WhatsApp ou une répétition orale déjà effectuée. Ces dernières actions restent volontairement transparentes.
