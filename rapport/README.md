# Rapport et preuves StegoCrypt

## Livrables

- `RAPPORT.md` : rapport principal en Markdown ;
- `StegoCrypt_Rapport.pdf` : version PDF générée ;
- `exercice-lsb.md` : calcul manuel d'une insertion ;
- `notes-aes.md` : format, GCM, scrypt et calcul dictionnaire ;
- `analyse.md` : interprétation détaillée des expériences ;
- `matrice-exigences.md` : traçabilité entre besoins, code et tests ;
- `figures/` : figures effectivement produites par la démonstration ;
- `resultats/` : journaux et données brutes des mesures.

La présentation se trouve dans `../presentation/`.

## Reproduire les mesures

Depuis la racine du dépôt :

```bash
python -m pip install -r requirements.txt
python demo/experiences.py
```

Pour utiliser une autre image :

```bash
python demo/experiences.py --image demo/images/ma_photo.png
```

Le script :

1. exécute la démonstration complète à 50 % puis 5 % ;
2. conserve les 100 points des trois courbes χ² ;
3. mesure le PSNR pour quatre tailles de message ;
4. chronomètre cinq dérivations scrypt ;
5. exécute les tests et conserve leur résultat ;
6. enregistre les versions de l'environnement.

Les sels et nonces sont aléatoires : les valeurs hexadécimales, les fractions modifiées et les derniers chiffres du PSNR peuvent changer. Les conclusions doivent être réévaluées si une autre image produit des résultats sensiblement différents.

## Important avant le rendu

Les mesures archivées utilisent l'image publique `couverture.png`. Elles ne sont pas présentées comme des mesures sur une photo personnelle. Si l'enseignant impose une photo de l'étudiant, ajouter `demo/images/ma_photo.png`, relancer le script et régénérer les livrables.

Le test de messagerie réelle et la vidéo de secours ne sont pas simulés dans ces preuves.
