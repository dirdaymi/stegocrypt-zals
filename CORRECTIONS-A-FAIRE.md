# StegoCrypt — corrections et finalisation

> **Objectif :** terminer le projet seul, produire un rendu universitaire complet et publier un dépôt GitHub propre.
>
> **Responsable actuel :** Louki
> **Dernière mise à jour :** 18 décembre 2026
> **Règle de travail :** traiter les tâches dans l'ordre, cocher uniquement après vérification et conserver une preuve (commande, test, capture ou fichier).

## Légende

- `[ ]` : à faire ;
- `[x]` : terminé et vérifié ;
- **P0** : bloquant avant toute présentation ou publication ;
- **P1** : nécessaire pour un rendu complet ;
- **P2** : fortement recommandé ;
- **P3** : amélioration facultative.

---

## 1. État initial vérifié

L'audit a été réalisé sur une copie isolée avec Python 3.11 et les dépendances de `code/requirements.txt`.

- [x] Installation des dépendances dans un environnement virtuel neuf.
- [x] Exécution des tests : **16 tests réussis sur 16**.
- [x] Dissimulation puis récupération d'un message Unicode avec le bon mot de passe.
- [x] Vérification des commandes `capacite`, `cacher` et `reveler`.
- [x] Vérification de la démonstration complète avec UTF-8 activé.
- [x] Vérification du refus d'un mauvais mot de passe.
- [x] Vérification de la détection d'une modification par le tag GCM.
- [x] Vérification de la perte du message après recompression JPEG et redimensionnement.

### Défaut reproductible identifié

Sous Windows avec l'encodage CP1252, sans UTF-8 :

- `python demo/demo_complete.py` échoue à l'acte 4 dans `code/demo/demo_complete.py`, notamment à cause du caractère `→` ;
- `python -m stegocrypt analyser ...` échoue dans `code/stegocrypt/__main__.py`, notamment à cause du caractère `χ`.

Contournement temporaire sous PowerShell :

```powershell
$env:PYTHONUTF8 = "1"
```

Ce contournement ne remplace pas la correction C01.

---

# P0 — Rendre le programme fiable sur le PC de présentation

## C01 — Corriger l'encodage Windows de la démo et de la CLI

- [ ] Choisir une correction commune et simple pour les sorties texte Unicode.
- [ ] Corriger `code/demo/demo_complete.py`.
- [ ] Corriger `code/stegocrypt/__main__.py`.
- [ ] Conserver un affichage lisible dans PowerShell, sans caractères remplacés ou tronqués.
- [ ] Ajouter si nécessaire une consigne UTF-8 dans `code/README.md`, sans en faire l'unique correction.
- [ ] Vérifier que les erreurs contrôlées restent compréhensibles.

**Critères d'acceptation :**

Les commandes suivantes doivent fonctionner depuis `code/` dans un nouveau terminal PowerShell, **sans** définir manuellement `PYTHONUTF8` :

```powershell
python -m stegocrypt analyser demo/images/couverture.png secret.png --dossier resultats
python demo/demo_complete.py
```

La démonstration doit atteindre la fin de l'acte 7 et générer ses figures.

## C02 — Refaire la validation complète après correction

- [ ] Créer ou recréer l'environnement virtuel dans `code/.venv/`.
- [ ] Installer les dépendances.
- [ ] Exécuter les 16 tests.
- [ ] Tester `capacite`.
- [ ] Tester `cacher` avec `-m`.
- [ ] Tester `cacher` avec `-f` et un fichier binaire ou texte UTF-8.
- [ ] Tester `reveler` avec le bon mot de passe.
- [ ] Tester `reveler` avec un mauvais mot de passe.
- [ ] Tester `reveler -o` et comparer le fichier récupéré à l'original.
- [ ] Tester `analyser`.
- [ ] Tester le refus d'une sortie `.jpg`.
- [ ] Exécuter toute la démonstration sans erreur.

**Commandes de base :**

```powershell
cd code
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -m "Message de vérification"
python -m stegocrypt reveler secret.png
python -m stegocrypt analyser demo/images/couverture.png secret.png --dossier resultats
python demo/demo_complete.py
```

**Critère d'acceptation :** `16 passed`, message récupéré identique, erreurs prévues correctement refusées et démonstration terminée.

---

# P1 — Produire ses propres preuves expérimentales

## C03 — Ajouter une image de couverture personnelle

- [ ] Choisir une photo personnelle, texturée, sans visage ni information privée.
- [ ] Ne pas utiliser une image déjà publiée si l'on veut éviter une comparaison avec l'originale.
- [ ] La redimensionner raisonnablement et l'enregistrer sous `code/demo/images/ma_photo.png`.
- [ ] Mesurer ses dimensions et sa capacité.
- [ ] Vérifier qu'elle accepte le message de démonstration et les messages utilisés pour les expériences.

## C04 — Rejouer la démonstration complète sur sa photo

- [ ] Lancer `python demo/demo_complete.py --image demo/images/ma_photo.png`.
- [ ] Vérifier les sept actes.
- [ ] Conserver `demo/resultats/resultats.txt`.
- [ ] Vérifier les trois figures générées.
- [ ] Reporter les valeurs réellement obtenues dans la documentation du rapport.
- [ ] Ne pas présenter les anciennes valeurs de `99-Annexes/resultats-demo.txt` comme des mesures faites sur sa propre photo.

## C05 — Refaire les expériences de stéganalyse

- [ ] Exécuter la démonstration avec un remplissage de 50 %.
- [ ] Exécuter la démonstration avec `--remplissage 0.05`.
- [ ] Comparer l'image originale, le LSB séquentiel et le LSB dispersé.
- [ ] Expliquer la zone où le χ² détecte le message séquentiel.
- [ ] Expliquer pourquoi un résultat isolé sur un petit échantillon peut produire un faux positif.
- [ ] Éviter toute affirmation selon laquelle la dispersion rend le message indétectable.

## C06 — Construire le tableau d'imperceptibilité

- [ ] Mesurer le PSNR pour un message d'environ 100 octets.
- [ ] Mesurer le PSNR pour 1 Ko.
- [ ] Mesurer le PSNR pour 10 Ko.
- [ ] Mesurer le PSNR pour environ 50 % de la capacité.
- [ ] Indiquer la photo utilisée, la taille exacte des messages et les commandes ou le script employés.
- [ ] Commenter l'évolution du PSNR sans présenter 40 dB comme une preuve absolue d'invisibilité.

## C07 — Réaliser les captures du rapport

- [ ] Capture des 16 tests réussis.
- [ ] Capture du vecteur FIPS 197 et explication de sa portée.
- [ ] Capture du chiffrement non déterministe avec deux blocs différents.
- [ ] Capture de l'exercice LSB réalisé à la main.
- [ ] Capture du scénario CLI complet.
- [ ] Capture de la démonstration sur sa photo.
- [ ] Captures des figures χ² et du tableau PSNR.
- [ ] Utiliser des noms de fichiers cohérents dans `code/rapport/captures/`.
- [ ] Vérifier qu'aucun vrai mot de passe, secret personnel ou chemin privé sensible n'apparaît.

## C08 — Tester la fragilité sur un canal réel

- [ ] Envoyer une image stégo comme **photo** sur une messagerie.
- [ ] Envoyer la même image comme **document/fichier**.
- [ ] Tenter l'extraction sur les deux fichiers reçus.
- [ ] Consigner le résultat réel, même s'il diffère du résultat attendu.
- [ ] Ajouter une capture utile si cette expérience est retenue dans le rapport.

---

# P1 — Finaliser le rapport et l'exposé en solo

## C09 — Créer les documents techniques intermédiaires

- [ ] Créer `code/rapport/exercice-lsb.md` avec le calcul manuel et sa vérification Python.
- [ ] Créer `code/rapport/notes-aes.md` avec le format du bloc, GCM, scrypt et le calcul du temps d'une attaque par dictionnaire.
- [ ] Créer `code/rapport/analyse.md` avec PSNR, χ², robustesse et limites.
- [ ] Ajouter une matrice « exigence → implémentation → test → preuve ».
- [ ] Vérifier que tous les chiffres cités correspondent aux expériences jointes.
- [ ] Vérifier les liens de `99-Annexes/Sources.md` et ajouter les dates de consultation dans le rapport final.

## C10 — Rédiger le rapport final

- [ ] Rédiger l'introduction et le problème posé.
- [ ] Présenter la stéganographie et le LSB.
- [ ] Présenter AES, GCM et scrypt.
- [ ] Décrire l'architecture et le format complet de la trame.
- [ ] Expliquer les deux dérivations distinctes du mot de passe.
- [ ] Décrire la réalisation et la CLI.
- [ ] Présenter les tests et les résultats personnels.
- [ ] Analyser le modèle de menace et les limites.
- [ ] Conclure avec des perspectives réalistes.
- [ ] Reformuler avec ses propres mots plutôt que copier le dossier théorique.
- [ ] Exporter le rapport en PDF et relire le PDF final.

## C11 — Adapter l'exposé pour un seul présentateur

- [ ] Produire les diapositives à partir de `04-Expose/Plan-expose.md`.
- [ ] Supprimer les transitions entre deux orateurs.
- [ ] Rééquilibrer les durées pour une présentation en solo.
- [ ] Réduire la démonstration live aux étapes les plus fiables et les plus utiles.
- [ ] Préparer les réponses à toutes les questions du jury, y compris AES et χ².
- [ ] Adapter la réponse « qui a fait quoi ? » à la situation réelle.
- [ ] Ne pas affirmer que des relectures ou des PR ont eu lieu si ce n'est pas le cas.
- [ ] Exporter les diapositives en PDF et conserver le format éditable.
- [ ] Faire au moins une répétition chronométrée complète.

## C12 — Préparer le plan B de la démonstration

- [ ] Enregistrer une courte vidéo lisible de la démonstration corrigée.
- [ ] Vérifier la vidéo sans connexion Internet.
- [ ] Préparer les images et captures nécessaires hors ligne.
- [ ] Tester le scénario complet sur le PC utilisé le jour de la présentation.

---

# P1 — Nettoyer et publier le dépôt GitHub

## C13 — Définir une arborescence publique propre

Le dépôt Git doit être créé depuis `code/`, ou contenir une arborescence équivalente :

```text
stegocrypt-zals/
├── README.md
├── requirements.txt
├── .gitignore
├── stegocrypt/
├── tests/
├── demo/
└── rapport/
```

- [ ] Ne pas publier les fichiers internes du dossier parent : `craft.json`, `feed.json`, `usage.json`, `build-activity.log`, `investigation.cany/`, `inbox/` et `capture/`.
- [ ] Ne pas publier `.venv/`, les caches Python ou les résultats temporaires.
- [ ] Ne pas publier de vrais mots de passe, documents secrets ou images stégo contenant des données privées.
- [ ] Vérifier le contenu de chaque image et capture avant publication.
- [ ] Examiner `git status` et `git diff --cached` avant chaque commit.

## C14 — Adapter le README et les mentions de contribution

- [ ] Présenter clairement le but, l'installation, l'utilisation, les tests et les limites.
- [ ] Ajouter un exemple de résultat et les liens vers le rapport ou les figures retenues.
- [ ] Documenter les versions de Python et les plateformes effectivement testées.
- [ ] Adapter les consignes de travail à deux devenues inapplicables.
- [ ] Décrire honnêtement la finalisation réalisée par Louki.
- [ ] Ne pas effacer d'éventuelles contributions antérieures du binôme et ne pas s'attribuer un travail qui n'est pas le sien.
- [ ] Vérifier les droits et la source de l'image de couverture publiée.
- [ ] Choisir une licence si le dépôt devient public et si les conditions du projet le permettent.

## C15 — Vérifier le dépôt avant publication

- [ ] Cloner le dépôt dans un nouveau dossier.
- [ ] Suivre uniquement les instructions du README pour installer le projet.
- [ ] Exécuter les tests depuis ce nouveau clone.
- [ ] Exécuter la démonstration depuis ce nouveau clone.
- [ ] Vérifier que les liens du README fonctionnent sur GitHub.
- [ ] Vérifier qu'aucun chemin local absolu ne casse les instructions.
- [ ] Créer des commits clairs et une version finale seulement après validation complète.

---

# P2 — Améliorations de qualité et de rigueur

## C16 — Nuancer les affirmations de sécurité

- [ ] Remplacer les formulations absolues comme « invisible » par une formulation mesurée : « différence imperceptible à l'œil dans cette expérience ».
- [ ] Préciser que GCM détecte les modifications des **données cachées protégées**, pas n'importe quel changement dans n'importe quel pixel de l'image.
- [ ] Présenter le PSNR supérieur à 40 dB comme un repère, pas comme une garantie.
- [ ] Rappeler qu'un mot de passe faible reste vulnérable à une attaque par dictionnaire.
- [ ] Rappeler qu'un faible remplissage réduit la détectabilité sans garantir l'indétectabilité.

## C17 — Renforcer les tests

- [ ] Ajouter un test de la CLI ou un test en sous-processus pour éviter une régression d'encodage.
- [ ] Tester le message vide.
- [ ] Tester un fichier binaire contenant tous les octets de 0 à 255.
- [ ] Tester une trame tronquée ou une longueur incohérente.
- [ ] Tester une image trop petite.
- [ ] Tester une image en niveaux de gris ou une image palette convertie en RGB.
- [ ] Tester l'absence de fichier et afficher une erreur CLI propre plutôt qu'une trace brute, si cette amélioration est retenue.

## C18 — Améliorer la reproductibilité

- [ ] Décider si `pytest` doit être déplacé dans un fichier de dépendances de développement.
- [ ] Conserver des versions minimales compatibles ou produire un fichier de versions verrouillées, selon le niveau de reproductibilité souhaité.
- [ ] Ajouter éventuellement une GitHub Actions qui installe les dépendances et lance les tests.
- [ ] Conserver une trace des versions utilisées pour les résultats du rapport.

---

# P3 — Améliorations facultatives, après le rendu obligatoire

- [ ] Documenter ou améliorer la consommation mémoire de `_order()` sur les très grandes images : la permutation complète peut devenir coûteuse.
- [ ] Ajouter une interface graphique uniquement si toutes les tâches P0/P1 sont terminées.
- [ ] Comparer LSB replacement et LSB matching.
- [ ] Étudier Argon2id dans une nouvelle version de format.
- [ ] Ajouter une démonstration « image dans l'image ».

---

# Definition of Done — projet réellement terminé

Le projet pourra être considéré comme complet lorsque toutes les affirmations suivantes seront vraies :

- [ ] La démonstration et la commande `analyser` fonctionnent sous Windows sans contournement manuel d'encodage.
- [ ] Tous les tests passent après les dernières modifications.
- [ ] Le scénario complet de dissimulation et de récupération a été refait sur sa propre image.
- [ ] Les mesures et figures du rapport sont reproductibles avec les commandes fournies.
- [ ] Le rapport final existe en PDF et a été relu.
- [ ] Les diapositives finales existent en PDF et en format éditable.
- [ ] L'exposé et les réponses au jury ont été adaptés à un seul présentateur.
- [ ] Une démonstration de secours est disponible hors ligne.
- [ ] Le dépôt GitHub ne contient ni secrets, ni fichiers internes, ni artefacts inutiles.
- [ ] Un clone neuf du dépôt permet d'installer, tester et exécuter le projet en suivant seulement le README.
- [ ] Les contributions et le travail de finalisation sont décrits honnêtement.

---

## Prochaine tâche

**Commencer par C01 : corriger l'encodage Windows de `demo_complete.py` et de la CLI, puis exécuter C02 avant de toucher au rapport ou aux améliorations facultatives.**

## Journal d'avancement

| Date | Tâche | Résultat | Preuve / remarque |
|---|---|---|---|
| 18/12/2026 | Audit initial | 16/16 tests réussis ; défaut CP1252 identifié | Démo complète réussie avec UTF-8 seulement |
