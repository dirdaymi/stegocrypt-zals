# Présentation StegoCrypt

## Fichiers

- `slides.json` : source éditable des 14 diapositives et de leurs notes ;
- `StegoCrypt_Expose.pptx` : PowerPoint éditable ;
- `StegoCrypt_Expose.pdf` : version à projeter sans PowerPoint ;
- `StegoCrypt_Expose.html` : version autonome pour navigateur ;
- `EXPOSE.md` : contenu exporté en Markdown ;
- `GUIDE-ORAL.md` : déroulé, commandes et plan B ;
- `QUESTIONS-JURY.md` : réponses préparées en solo.

## Régénérer

Depuis la racine du dépôt :

```bash
python -m pip install -r requirements-dev.txt
python tools/generate_livrables.py
```

La génération des PDF utilise Chrome ou Chromium en mode headless. Le script recherche automatiquement le navigateur ; l'option `--chrome chemin/vers/chrome` permet de le préciser. Le PowerPoint, le HTML et le Markdown n'ont pas besoin du navigateur.

## Avant la présentation

Lire `GUIDE-ORAL.md`, répéter avec un chronomètre et vérifier le fichier PowerPoint sur l'ordinateur de la salle. Les figures et journaux du rapport servent déjà de plan B hors ligne. Une vidéo de secours réelle doit être enregistrée par le présentateur si elle est exigée.
