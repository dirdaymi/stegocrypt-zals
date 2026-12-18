# Guide de présentation en solo

## Durée cible

Environ 15 minutes, hors questions : théorie 6 minutes, démonstration 3 min 30, résultats et analyse 4 minutes, conclusion 30 secondes. Les durées sont inscrites sur chaque diapositive et dans les notes du PowerPoint.

## Préparation du terminal

Depuis la racine du dépôt :

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
python -m stegocrypt capacite demo/images/couverture.png
```

Le correctif UTF-8 est intégré aux points d'entrée : il n'est plus nécessaire de définir `PYTHONUTF8`. Utiliser uniquement le mot de passe public de démonstration `Mundiapolis-2026!`.

Préparer deux onglets dans l'explorateur : `rapport/figures/` et `rapport/resultats/`. Garder `rapport/resultats/demo-50.txt` ouvert si une commande live échoue.

## Déroulé conseillé

### Diapositives 1 à 3 — Problème et LSB

Présenter rapidement la différence entre contenu illisible et présence discrète. Faire le calcul `200 → 201` au tableau si nécessaire. Ne pas dire que le LSB seul assure la confidentialité.

### Diapositives 4 à 7 — AES, GCM, scrypt et architecture

Insister sur trois idées : bibliothèque reconnue, tag d'authentification, deux dérivations distinctes. Le calcul scrypt est une estimation sur un processus, pas une mesure universelle de résistance.

### Diapositives 8 et 9 — Démonstration

Commandes de la partie 1 :

```bash
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -m "Rendez-vous à 14 h"
python -m stegocrypt reveler secret.png
```

Pour la falsification, créer d'abord l'image séquentielle :

```bash
python -m stegocrypt cacher demo/images/couverture.png secret_seq.png -m "Rendez-vous à 14 h" --sequentiel
python demo/falsifier.py secret_seq.png secret_falsifie.png
python -m stegocrypt reveler secret_falsifie.png --sequentiel
```

Supprimer `secret.png`, `secret_seq.png` et `secret_falsifie.png` avant la répétition suivante. Si une commande échoue, montrer le journal et continuer. Ne pas consacrer plus de 30 secondes au débogage live.

### Diapositives 10 et 11 — Mesures

Les chiffres correspondent à `rapport/resultats/mesures.json` et `chi2.json`. Expliquer la tendance plutôt que réciter toutes les valeurs. Mentionner explicitement le faux positif de l'image originale sur un petit échantillon.

### Diapositives 12 à 14 — Limites et conclusion

Dire que GCM protège les données extraites, pas chaque bit de chaque pixel. Conclure sans employer « indétectable » ou « infalsifiable » de manière absolue.

## Plan B hors ligne

Les éléments suivants sont déjà dans le dépôt et peuvent être copiés sur une clé USB :

- `presentation/StegoCrypt_Expose.pptx` ;
- `presentation/StegoCrypt_Expose.pdf` ;
- `presentation/StegoCrypt_Expose.html` ;
- `rapport/StegoCrypt_Rapport.pdf` ;
- `rapport/resultats/demo-50.txt` et `demo-05.txt` ;
- `rapport/figures/`.

**Reste à faire par le présentateur :** enregistrer une courte vidéo de la démonstration réelle et vérifier le PowerPoint sur l'ordinateur de la salle. Aucun enregistrement vidéo n'est affirmé dans les livrables actuels.

## Répétition obligatoire avant le rendu

- [ ] Présenter une fois sans lire les notes, chronomètre en main.
- [ ] Vérifier la lisibilité au fond de la salle.
- [ ] Refaire les commandes dans un nouveau terminal.
- [ ] Répondre à voix haute aux 16 questions du jury.
- [ ] Vérifier les fichiers sur clé USB sans réseau.
