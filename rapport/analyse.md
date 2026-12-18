# Analyse expérimentale et sécurité

## 1. Protocole reproductible

Les mesures proviennent de `python demo/experiences.py`, exécuté depuis la racine du dépôt. L'image est `demo/images/couverture.png`, issue de la collection d'exemples scikit-image et fournie avec le projet. **Il ne s'agit pas d'une photo personnelle.**

| Paramètre | Valeur |
|---|---|
| dimensions | 600 × 400 pixels |
| octets de couleur | 720 000 |
| capacité après trame | 89 994 octets |
| message maximal après chiffrement | 89 949 octets |
| SHA-256 de l'image | `da1c4e1ef0482a7056592f6981cf503b2b460dca9c8c141e6181577b43cd9c6b` |
| environnement | Python 3.11.9, Windows |
| mot de passe | valeur publique de démonstration uniquement |

Les versions exactes figurent dans `resultats/versions.txt`. Les sorties intégrales se trouvent dans `resultats/demo-50.txt`, `resultats/demo-05.txt` et `resultats/mesures.json`. Les sels et nonces aléatoires peuvent faire légèrement varier les chiffres d'une exécution à l'autre.

## 2. Validation fonctionnelle

La suite comprend **27 tests réussis**. Elle couvre :

- le vecteur officiel AES-256 de FIPS 197 ;
- les allers-retours AES et LSB ;
- le refus d'un mauvais mot de passe ;
- la détection d'une modification du chiffré ;
- la variation du sel et du nonce ;
- l'écart maximal de 1 sur les octets modifiés ;
- la capacité et le refus du JPEG en sortie ;
- les modes séquentiel et dispersé ;
- la conservation du canal alpha ;
- la perte du message après recompression JPEG ;
- les messages vides et binaires ;
- les images RGB, RGBA, niveaux de gris et palette ;
- les images trop petites et longueurs de trame corrompues ;
- les erreurs contrôlées de la CLI ;
- l'exécution de la CLI avec un encodage initial CP1252.

Preuve : `resultats/tests.txt`.

## 3. Chaîne complète et imperceptibilité

Pour le message de démonstration de 122 octets, le bloc AES-GCM mesure 167 octets. Avec la trame, 1 384 bits sont écrits, soit environ 0,192 % des positions LSB disponibles. Lors de la démonstration à 50 %, le PSNR du message court est 78,39 dB et 0,0943 % des octets de couleur changent réellement.

La série PSNR indépendante donne :

| Message | Bloc chiffré | PSNR | Octets de couleur modifiés |
|---:|---:|---:|---:|
| 100 octets | 145 octets | 78,77 dB | 0,0863 % |
| 1 Kio | 1 069 octets | 70,37 dB | 0,5975 % |
| 10 Kio | 10 285 octets | 60,57 dB | 5,7035 % |
| 44 952 octets | 44 997 octets | 54,15 dB | 24,9903 % |

![PSNR selon la taille du message](figures/figure-psnr.png)

Le PSNR diminue lorsque la charge augmente, ce qui est cohérent avec la hausse du nombre de LSB remplacés. Un PSNR supérieur à 40 dB est utilisé ici comme **repère empirique** : il ne constitue ni une preuve universelle d'invisibilité ni une preuve d'indétectabilité statistique.

## 4. Confidentialité et intégrité

Trois résultats sont observés :

1. sans chiffrement, `extract()` retourne directement le texte inséré ;
2. avec AES-GCM et un mauvais mot de passe, l'extraction échoue sur la dispersion ou sur le tag ;
3. après inversion d'un seul bit dans la zone du chiffré séquentiel, le déchiffrement est refusé par GCM.

Sur un message répété de 36 600 octets, l'entropie du clair vaut 4,88 bits/octet contre environ 7,995 bits/octet pour le chiffré. Cette mesure illustre l'aspect pseudo-aléatoire du chiffré ; elle ne prouve pas à elle seule la sécurité d'AES.

La portée de GCM doit être précisée : il protège les données cachées qui sont extraites. Modifier des pixels inutilisés ou des bits qui n'influencent pas la trame n'est pas nécessairement détecté.

## 5. Robustesse

La démonstration applique deux recompressions JPEG et un redimensionnement aller-retour :

| Transformation | Résultat |
|---|---|
| JPEG qualité 95 | message perdu |
| JPEG qualité 75 | message perdu |
| réduction de moitié puis retour à la taille initiale | message perdu |

Le LSB replacement est donc adapté à une transmission PNG sans perte, pas à une image recompressée. Un test réel sur une messagerie doit être réalisé séparément si l'on veut affirmer le comportement d'une plateforme précise ; la simulation JPEG ne doit pas être présentée comme une capture WhatsApp.

## 6. Attaque du χ² à 50 %

L'attaque compare les effectifs des paires `(2k, 2k+1)`. Après insertion d'un flux pseudo-aléatoire dans une zone, leurs effectifs tendent à s'égaliser. Une valeur `p` proche de 1 signale ici une régularité anormalement compatible avec une insertion LSB.

Valeurs issues de `resultats/chi2.json` :

| Part lue | Originale | Séquentiel | Dispersé |
|---:|---:|---:|---:|
| 5 % | 0,014 | ≈ 1,000 | 0,996 |
| 10 % | 0,000 | ≈ 1,000 | 0,107 |
| 20 % | 0,000 | ≈ 1,000 | ≈ 0,000 |
| 40 % | 0,000 | 1,000 | 0,000 |
| 50 % | 0,000 | 1,000 | 0,000 |
| 60 % | 0,000 | 0,0035 | 0,000 |

![Attaque χ² à 50 %](figures/figure_chi2-50.png)

Le mode séquentiel est trahi dans la zone remplie, puis la probabilité chute lorsque la zone non modifiée devient dominante. La dispersion répartit les changements et affaiblit ce test séquentiel global, mais le premier échantillon donne encore un signal fort. Elle ne garantit donc pas l'indétectabilité.

## 7. Attaque du χ² à 5 %

| Part lue | Originale | Séquentiel | Dispersé |
|---:|---:|---:|---:|
| 1 % | 0,639 | ≈ 1,000 | 0,833 |
| 2 % | 0,430 | ≈ 1,000 | 0,574 |
| 3 % | 0,366 | ≈ 1,000 | 0,522 |
| 4 % | 0,220 | ≈ 1,000 | 0,289 |
| 5 % | 0,014 | ≈ 1,000 | 0,057 |
| 6 % | 0,000003 | 0,913 | 0,000061 |
| 7 % | 0,000 | 0,0046 | 0,000 |
| 8 % | 0,000 | ≈ 0,000 | 0,000 |

![Attaque χ² à 5 %](figures/figure_chi2-05.png)

Le signal séquentiel reste localisé autour de la zone du message. L'image originale produit elle-même une valeur élevée à 1 % : un petit échantillon peut donc causer un faux positif. Une valeur isolée ne doit jamais être assimilée à une preuve certaine de présence d'un message.

## 8. Menaces et limites

| Menace ou limite | Conséquence | Parade ou perspective |
|---|---|---|
| mot de passe faible | dictionnaire possible | phrase de passe longue, Argon2id |
| couverture originale disponible | comparaison directe des images | couverture inédite, ne pas la publier avec le stégo |
| fort taux de remplissage | détection statistique plus facile | réduire la charge, insertion adaptative |
| recompression ou redimensionnement | destruction du message | PNG en fichier, ou méthodes DCT/F5 |
| LSB replacement | asymétrie des paires de valeurs | LSB matching |
| algorithme public | extraction possible si la dispersion est retrouvée | AES-GCM protège le contenu |
| très grande image | permutation coûteuse en mémoire | génération de positions plus économe |

Le système offre une confidentialité du contenu sous l'hypothèse d'un mot de passe robuste et d'une implémentation correcte des bibliothèques. Il ne promet ni robustesse aux transformations, ni indétectabilité, ni anonymat de l'échange.
