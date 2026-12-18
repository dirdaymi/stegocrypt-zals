<div class="cover" markdown="1">

# StegoCrypt

## Cacher un message chiffré dans une image

**Stéganographie LSB et AES-256-GCM**

Mundiapolis — Filière ingénierie informatique<br>
Module de cryptographie — Sujet 4<br>
Groupe ZALS — Finalisation en autonomie par Louki<br>
Dépôt : https://github.com/dirdaymi/stegocrypt-zals<br>
18 décembre 2026

</div>

<div class="page-break"></div>

## Résumé

Ce projet étudie et réalise la dissimulation d'un message chiffré dans une image PNG. Le message est d'abord protégé par **AES-256-GCM**, avec une clé dérivée d'un mot de passe au moyen de **scrypt**. Le bloc chiffré est ensuite inscrit dans les bits de poids faible — LSB — des canaux rouge, vert et bleu. Une trame contenant un marqueur et une longueur permet l'extraction ; une permutation pseudo-aléatoire peut disperser les positions d'écriture.

L'objectif n'est pas seulement de produire une image visuellement proche de l'originale. Il s'agit de comprendre la différence entre **confidentialité**, **intégrité**, **imperceptibilité** et **robustesse**. Le programme comprend une bibliothèque Python, une interface en ligne de commande, une démonstration en sept actes et des outils d'analyse : PSNR, entropie, plans LSB et attaque du χ².

La version finale est validée par **27 tests automatisés**. Les expériences reproductibles sur l'image fournie donnent un PSNR de 78,77 dB pour un message de 100 octets et de 54,15 dB pour environ 50 % de la capacité. Un mauvais mot de passe et la modification du chiffré sont refusés. Les expériences confirment également les limites : destruction du message après recompression JPEG ou redimensionnement, et détection statistique du mode séquentiel lorsque le remplissage devient important.

**Mots-clés :** stéganographie, LSB, AES, GCM, scrypt, PNG, PSNR, χ², Python.

## Table des matières

1. Introduction et problème posé
2. Fondements de la stéganographie LSB
3. Chiffrement authentifié et dérivation du mot de passe
4. Conception de StegoCrypt
5. Réalisation logicielle
6. Protocole de validation
7. Résultats fonctionnels et imperceptibilité
8. Analyse de sécurité et stéganalyse
9. Limites et améliorations
10. Conclusion
11. Références et annexes

## 1. Introduction et problème posé

### 1.1 Contexte

Alice souhaite transmettre une information à Bob sans qu'Ève, qui observe le canal, puisse la lire. Le chiffrement répond à une première partie du problème : Ève ne voit qu'un chiffré. Elle sait toutefois qu'une information protégée circule et peut la bloquer, la modifier ou tenter une attaque sur le mot de passe.

La stéganographie adopte un point de vue complémentaire. Elle cherche à dissimuler l'existence de la donnée dans un support ordinaire. Une photo peut ainsi transporter quelques centaines d'octets sans modification visuelle évidente. Mais si la méthode d'insertion est connue et que le message est en clair, Ève peut l'extraire. La combinaison des deux techniques est donc pertinente : **la stéganographie dissimule la présence du bloc, tandis que la cryptographie protège son contenu et détecte son altération**.

### 1.2 Objectifs

Le projet poursuit cinq objectifs :

- expliquer le principe du LSB et calculer la capacité d'une image ;
- concevoir une chaîne qui chiffre avant de cacher ;
- garantir l'intégrité du chiffré avec GCM ;
- fournir une démonstration simple et reproductible ;
- évaluer honnêtement l'imperceptibilité, la robustesse et la détectabilité.

### 1.3 Principe de Kerckhoffs et périmètre

Les algorithmes et le format sont publics. Le secret se limite au mot de passe. Le projet ne prétend pas résister à un poste compromis, à un enregistreur de frappe ou à une couverture déjà connue de l'attaquant. L'échange du mot de passe doit se faire par un canal distinct et sûr.

## 2. Fondements de la stéganographie LSB

### 2.1 Vocabulaire

L'image d'origine est la **couverture**. La donnée à insérer est la **charge utile** et le résultat est le **stégo-objet**. Trois propriétés doivent être distinguées :

- la capacité mesure la quantité insérable ;
- l'imperceptibilité concerne la différence perceptible avec la couverture ;
- la robustesse mesure la survie du message aux transformations.

Une quatrième notion, l'**indétectabilité**, concerne la difficulté pour un analyste de distinguer statistiquement la couverture du stégo-objet. Elle n'est pas garantie par une bonne apparence visuelle.

### 2.2 Insertion dans le bit de poids faible

Un pixel RGB contient trois octets compris entre 0 et 255. Modifier seulement le LSB change la valeur de −1, 0 ou +1. Pour insérer un bit `b` dans un octet `x`, le programme réalise :

```text
nouvel_octet = (x AND 0xFE) OR b
```

Par exemple, `200 = 11001000₂` devient `201 = 11001001₂` si le bit à écrire vaut 1. Si le LSB possède déjà la bonne valeur, l'octet reste inchangé. Avec un chiffré pseudo-aléatoire, environ la moitié des positions écrites changent effectivement.

L'exercice manuel complet de la lettre `Z` figure en annexe A. Il montre que huit positions suffisent à coder un octet et que seulement trois valeurs changent dans l'exemple choisi.

### 2.3 Capacité et trame

Pour une image de largeur `L` et hauteur `H`, les trois canaux offrent :

```text
capacité brute en bits = L × H × 3
```

StegoCrypt retire les 48 bits de sa trame :

| Champ | Taille | Fonction |
|---|---:|---|
| marqueur `ZS` | 2 octets | reconnaître une trame StegoCrypt |
| longueur | 4 octets | taille du bloc chiffré, big-endian |
| charge utile | variable | bloc AES-GCM |

L'image de 600 × 400 pixels contient 720 000 octets de couleur, soit 90 000 octets de capacité brute. Après la trame, il reste **89 994 octets**. AES-GCM ajoutant 45 octets, le message utilisateur maximal est **89 949 octets**.

### 2.4 Écriture séquentielle ou dispersée

En mode séquentiel, les positions suivent l'ordre `R0, G0, B0, R1…`. Cette version est pédagogique et facilite la falsification contrôlée d'un bit, mais concentre les changements au début de l'image.

Le mode dispersé applique une permutation dérivée du mot de passe. Les modifications sont réparties sur toute l'image et l'extraction nécessite la même permutation. Cette dispersion améliore la discrétion face à certains tests locaux, mais ne remplace pas le chiffrement et ne garantit pas l'indétectabilité.

### 2.5 Pourquoi PNG

PNG conserve exactement les valeurs des pixels après décodage. JPEG utilise une compression avec perte qui recalcule les valeurs : les LSB insérés sont détruits. Le programme accepte une image JPEG comme couverture, la décode, mais impose une sortie `.png`. Pour préserver le message, le fichier PNG doit être transmis sans recompression, par exemple comme document plutôt que comme photo convertie par une plateforme.

## 3. Chiffrement authentifié et dérivation du mot de passe

### 3.1 AES-256

AES est un chiffrement symétrique par blocs de 128 bits normalisé par FIPS 197 [1]. La variante à clé de 256 bits applique 14 tours. Le projet utilise l'implémentation de la bibliothèque `cryptography`, et non une primitive réécrite manuellement.

Un test compare un bloc chiffré au vecteur officiel de l'annexe C.3 de FIPS 197. Ce test concerne la primitive AES de la bibliothèque. Les autres tests sont nécessaires pour valider le format, GCM, scrypt et l'intégration propres au projet.

### 3.2 Pourquoi GCM

ECB révèle les motifs entre blocs identiques. CBC et CTR peuvent assurer la confidentialité avec une construction correcte, mais ne fournissent pas à eux seuls l'intégrité du chiffré. GCM est un mécanisme AEAD : il combine le chiffrement en mode compteur et un tag d'authentification [2].

Dans StegoCrypt :

- la clé fait 32 octets ;
- le nonce aléatoire fait 12 octets ;
- le tag fait 16 octets ;
- l'octet de version est authentifié comme donnée associée ;
- toute modification du chiffré extrait provoque un échec du déchiffrement.

Le nonce ne doit jamais être réutilisé avec une même clé. Le programme génère un nouveau sel, donc une nouvelle clé, ainsi qu'un nouveau nonce à chaque chiffrement.

### 3.3 scrypt

Un mot de passe humain ne doit pas être transformé par un simple SHA-256, trop rapide face à une attaque par dictionnaire. scrypt est une fonction de dérivation à coût mémoire spécifiée dans RFC 7914 [3]. Les paramètres sont `N = 2¹⁵`, `r = 8`, `p = 1`, pour une sortie de 32 octets. La mémoire principale est approximativement :

```text
128 × N × r = 32 Mio
```

Le sel aléatoire de 16 octets est stocké en clair dans le bloc. Il n'a pas besoin d'être secret : il empêche la réutilisation directe de tables précalculées et donne une clé différente pour chaque message.

La mesure médiane de cinq dérivations est **0,06954 s** sur l'environnement du rapport. Une extrapolation strictement séquentielle donne :

```text
10 000 000 × 0,06954 / 86 400 = 8,049 jours
```

Cette estimation ne modélise pas le parallélisme ou du matériel spécialisé. Elle illustre le coût ajouté par scrypt, mais ne dispense pas d'une phrase de passe robuste.

### 3.4 Deux dérivations distinctes

La clé AES utilise le sel aléatoire stocké dans le bloc. La clé de dispersion ne peut pas utiliser ce sel, car il faut connaître les positions avant de lire le bloc. Une seconde dérivation scrypt utilise donc un sel fixe propre au format, puis SHA-256 et une graine NumPy. Cette conception explique pourquoi deux traitements distincts partent du même mot de passe.

## 4. Conception de StegoCrypt

### 4.1 Chaîne de traitement

À l'écriture :

```text
message en octets
    → scrypt(mot de passe, sel aléatoire)
    → AES-256-GCM
    → version | sel | nonce | chiffré | tag
    → "ZS" | longueur | bloc chiffré
    → insertion LSB séquentielle ou dispersée
    → image PNG stégo
```

À la lecture, le programme reconstruit l'ordre des positions, vérifie le marqueur et la longueur, extrait le bloc, dérive la clé puis appelle GCM. Le message n'est retourné que si l'authentification réussit.

### 4.2 Format complet

| Champ | Taille |
|---|---:|
| marqueur et longueur LSB | 6 octets |
| version | 1 octet |
| sel scrypt | 16 octets |
| nonce GCM | 12 octets |
| chiffré | taille du message |
| tag GCM | 16 octets |
| **Surcoût total hors message** | **51 octets** |

Le bloc chiffré seul ajoute 45 octets au message. La trame en ajoute 6 supplémentaires.

### 4.3 Choix d'architecture

Les primitives cryptographiques, la stéganographie et l'analyse sont séparées. La fonction `hide()` assemble le chiffrement puis l'insertion ; `reveal()` réalise l'inverse. La CLI ne contient pas de logique cryptographique propre : elle appelle ces deux fonctions.

Cette séparation facilite les tests unitaires et permet d'utiliser la bibliothèque sans terminal. Elle évite également qu'une future interface graphique duplique les décisions de sécurité.

## 5. Réalisation logicielle

### 5.1 Modules

| Fichier | Responsabilité |
|---|---|
| `stegocrypt/crypto_aes.py` | scrypt, AES-GCM, format du bloc |
| `stegocrypt/stego_lsb.py` | images, trame, capacité, insertion et extraction |
| `stegocrypt/__init__.py` | chaînes publiques `hide()` et `reveal()` |
| `stegocrypt/__main__.py` | commandes et erreurs utilisateur |
| `stegocrypt/console.py` | configuration UTF-8 des points d'entrée |
| `stegocrypt/analyse.py` | PSNR, plans LSB, différences, χ², entropie |
| `demo/demo_complete.py` | démonstration en sept actes |
| `demo/experiences.py` | régénération de toutes les preuves |
| `tests/` | 27 tests unitaires et d'intégration |

### 5.2 Interface en ligne de commande

Les commandes principales sont :

```bash
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -f document.txt
python -m stegocrypt reveler secret.png -o document_recupere.txt
python -m stegocrypt analyser demo/images/couverture.png secret.png --dossier resultats
```

Le mot de passe est demandé avec `getpass`, donc sans affichage à l'écran. L'option `-f` évite de placer un secret dans l'historique du shell. La sortie est obligatoirement un PNG. Les erreurs attendues — fichier absent, mot de passe vide, trame invalide ou tag faux — produisent un message contrôlé plutôt qu'une trace Python brute.

### 5.3 Correction de portabilité

L'audit initial a révélé qu'un terminal Windows configuré en CP1252 ne pouvait pas afficher `→` ou `χ`. La démonstration et la CLI configurent maintenant explicitement leurs flux en UTF-8. Un test lance un processus avec `PYTHONIOENCODING=cp1252` et vérifie que l'analyse se termine sans `UnicodeEncodeError`.

### 5.4 Cas limites

Outre les fonctions principales, la version finale traite les messages vides, les fichiers binaires, les images RGB/RGBA, les niveaux de gris, les images palette et les images trop petites. La longueur annoncée par la trame est vérifiée avant extraction. Les tests comparent également le contenu binaire récupéré à l'original.

## 6. Protocole de validation

### 6.1 Environnement

Les mesures archivées ont été réalisées sous Windows avec Python 3.11.9. Les versions exactes de `cryptography`, Pillow, NumPy, SciPy, Matplotlib et pytest sont enregistrées dans `rapport/resultats/versions.txt`.

L'image utilisée est `demo/images/couverture.png`, 600 × 400 pixels, issue de la collection d'exemples scikit-image [8]. **Il s'agit de l'image publique fournie, et non d'une photo personnelle.** Son SHA-256 est :

```text
da1c4e1ef0482a7056592f6981cf503b2b460dca9c8c141e6181577b43cd9c6b
```

### 6.2 Reproductibilité

Une seule commande régénère les démonstrations, les figures et les mesures :

```bash
python demo/experiences.py
```

Le script exécute les sept actes à 50 % puis à 5 %, conserve 100 points par courbe χ², mesure quatre tailles de message, chronomètre scrypt et relance les tests. Les sels et nonces aléatoires peuvent modifier légèrement les derniers chiffres sans changer l'interprétation.

### 6.3 Tests

La suite finale donne :

```text
27 passed
```

Elle comprend les tests cryptographiques, LSB, les formats d'image, les cas limites et la CLI en sous-processus. La matrice détaillée en annexe D relie chaque exigence à son implémentation et à sa preuve.

## 7. Résultats fonctionnels et imperceptibilité

### 7.1 Récupération du message

Le message de démonstration contient 122 octets. Le bloc AES-GCM en contient 167 et la trame complète représente 1 384 bits écrits. Le message récupéré est strictement identique à l'original. En mode séquentiel, un mauvais mot de passe conduit à un tag invalide ; en mode dispersé, il conduit généralement à une mauvaise permutation et à l'absence du marqueur.

L'inversion d'un seul bit dans la zone du chiffré provoque le refus du déchiffrement. Ce résultat valide l'intérêt de GCM par rapport à un chiffrement sans authentification.

### 7.2 Mesures PSNR

Le PSNR est calculé à partir de l'erreur quadratique moyenne :

```text
PSNR = 10 log10(255² / EQM)
```

| Message | Bloc chiffré | PSNR mesuré | Octets modifiés |
|---:|---:|---:|---:|
| 100 octets | 145 octets | 78,77 dB | 0,0863 % |
| 1 Kio | 1 069 octets | 70,37 dB | 0,5975 % |
| 10 Kio | 10 285 octets | 60,57 dB | 5,7035 % |
| 44 952 octets | 44 997 octets | 54,15 dB | 24,9903 % |

![Évolution du PSNR](figures/figure-psnr.png)

Le PSNR décroît lorsque davantage de positions sont utilisées. Les valeurs observées sont élevées et les images restent visuellement proches dans cette expérience. Le seuil de 40 dB est seulement un repère empirique : il ne prouve ni l'absence de perception dans tous les contextes, ni l'absence de détection automatisée.

### 7.3 Entropie

Sur un texte répété de 36 600 octets, l'entropie du clair est de 4,88 bits/octet, contre environ 7,995 bits/octet pour le chiffré. Le chiffré se rapproche ainsi d'une suite uniforme d'octets. Cette observation est utile pour comprendre l'insertion LSB, mais une entropie élevée ne constitue pas une preuve cryptographique à elle seule.

## 8. Analyse de sécurité et stéganalyse

### 8.1 Principe de l'attaque du χ²

Dans une image naturelle, les effectifs des valeurs `2k` et `2k+1` peuvent différer. Le remplacement des LSB par des bits pseudo-aléatoires tend à égaliser ces **paires de valeurs**. Le test de Westfeld et Pfitzmann mesure cette égalisation [4].

Le programme analyse des portions croissantes de l'image et calcule une probabilité `p`. Une valeur proche de 1 indique une régularité compatible avec une insertion, mais ne constitue pas une preuve certaine.

### 8.2 Remplissage de 50 %

| Part lue | Originale | Séquentiel | Dispersé |
|---:|---:|---:|---:|
| 5 % | 0,014 | ≈ 1,000 | 0,996 |
| 10 % | 0,000 | ≈ 1,000 | 0,107 |
| 20 % | 0,000 | ≈ 1,000 | ≈ 0,000 |
| 50 % | 0,000 | 1,000 | 0,000 |
| 60 % | 0,000 | 0,0035 | 0,000 |

![Attaque du χ² à 50 %](figures/figure_chi2-50.png)

Le mode séquentiel est clairement détecté sur la zone contenant le message. La probabilité chute lorsque les portions englobent suffisamment de positions vierges. La dispersion affaiblit le test global, mais le premier échantillon reste très élevé : elle ne rend pas un message volumineux indétectable.

### 8.3 Remplissage de 5 %

| Part lue | Originale | Séquentiel | Dispersé |
|---:|---:|---:|---:|
| 1 % | 0,639 | ≈ 1,000 | 0,833 |
| 3 % | 0,366 | ≈ 1,000 | 0,522 |
| 5 % | 0,014 | ≈ 1,000 | 0,057 |
| 6 % | ≈ 0,000 | 0,913 | ≈ 0,000 |
| 7 % | 0,000 | 0,0046 | 0,000 |

![Attaque du χ² à 5 %](figures/figure_chi2-05.png)

Le mode séquentiel reste localisé autour de la zone écrite. L'image originale produit néanmoins `p = 0,639` sur le premier petit échantillon : le test peut générer des faux positifs lorsque les effectifs sont faibles. L'interprétation doit donc considérer la taille de l'échantillon et l'allure complète des courbes.

### 8.4 Intégrité et portée exacte

GCM protège le bloc chiffré et l'octet de version. Une altération des données effectivement extraites est détectée. En revanche, un attaquant peut modifier des pixels inutilisés sans changer le message. Il serait donc incorrect d'affirmer que toute modification de l'image entière est nécessairement détectée.

### 8.5 Robustesse mesurée

| Transformation | Résultat observé |
|---|---|
| JPEG qualité 95 | extraction impossible |
| JPEG qualité 75 | extraction impossible |
| redimensionnement aller-retour | extraction impossible |

Ces résultats confirment que le LSB spatial est fragile. Ils ne constituent pas un test d'une messagerie particulière : une expérimentation réelle « photo contre document » reste nécessaire si ce scénario est présenté à l'oral.

### 8.6 Modèle de menace

| Attaquant | Capacité | Résultat |
|---|---|---|
| observateur visuel | compare les images | différence généralement imperceptible dans nos mesures |
| analyste connaissant le format | extrait les LSB | obtient un bloc chiffré ou doit retrouver la dispersion |
| attaquant par dictionnaire | teste des mots de passe | scrypt augmente le coût, mais un mot de passe faible reste vulnérable |
| attaquant actif | altère le chiffré | tag GCM invalide |
| stéganalyste | applique des statistiques | détection possible, surtout à fort remplissage |
| plateforme de diffusion | recompresse ou redimensionne | message détruit |

## 9. Limites et améliorations

### 9.1 Limites principales

La solution reste un prototype pédagogique. Elle dépend d'une image sans perte, d'un mot de passe robuste et d'un taux de remplissage raisonnable. La publication simultanée de la couverture et du stégo-objet facilite la comparaison. La dispersion utilise un sel fixe et une permutation complète de toutes les positions, ce qui peut consommer beaucoup de mémoire sur de très grandes images.

Enfin, l'outil ne fournit pas d'anonymat : les métadonnées de communication, l'identité des correspondants et le moment de l'échange peuvent rester visibles même si le contenu est protégé.

### 9.2 Améliorations possibles

- **LSB matching** : remplacer la substitution systématique par une modification ±1 aléatoire afin de réduire l'asymétrie exploitée par certains tests.
- **Insertion adaptative** : privilégier les zones texturées avec des méthodes comme WOW ou S-UNIWARD.
- **Domaine JPEG/DCT** : étudier F5 ou OutGuess lorsque le support impose JPEG.
- **Argon2id** : évaluer cette fonction de dérivation moderne dans une nouvelle version du format [7].
- **Clé publique** : chiffrer une clé de session pour la clé publique du destinataire afin d'éviter le partage d'un mot de passe.
- **Permutation plus économe** : réduire la mémoire nécessaire aux grandes images.
- **Stéganalyse complémentaire** : comparer avec RS analysis et Sample Pair Analysis [5][6].

Ces extensions ne doivent pas masquer la priorité : conserver une démonstration simple, mesurée et correctement expliquée.

## 10. Conclusion

StegoCrypt réalise la chaîne complète demandée : dériver une clé, chiffrer et authentifier un message avec AES-256-GCM, construire une trame, l'insérer dans les LSB d'une image PNG, puis extraire et vérifier le message. L'outil est utilisable en ligne de commande et ses expériences sont reproductibles.

Les résultats montrent une différence visuelle faible pour les charges étudiées et une récupération exacte des données. GCM refuse les mauvais mots de passe et les modifications du chiffré. Les tests à 5 % et 50 % montrent aussi pourquoi il faut éviter les affirmations absolues : la dispersion réduit certains signaux, mais le mode séquentiel est détectable et le LSB ne survit pas aux transformations courantes.

La conclusion correcte n'est donc pas « le message est invisible et infalsifiable », mais : **le contenu caché est chiffré et authentifié ; sa présence est discrète dans les conditions mesurées, sans garantie générale d'indétectabilité ni de robustesse**.

## 11. Références

[1] NIST, *FIPS 197 — Advanced Encryption Standard (AES)*, 2001, mise à jour 2023. https://csrc.nist.gov/pubs/fips/197/final

[2] M. Dworkin, NIST, *SP 800-38D — Galois/Counter Mode (GCM) and GMAC*, 2007. https://csrc.nist.gov/pubs/sp/800/38/d/final

[3] C. Percival, S. Josefsson, *RFC 7914 — The scrypt Password-Based Key Derivation Function*, 2016. https://www.rfc-editor.org/rfc/rfc7914

[4] A. Westfeld, A. Pfitzmann, *Attacks on Steganographic Systems*, Information Hiding 1999, LNCS 1768.

[5] J. Fridrich, M. Goljan, R. Du, *Reliable Detection of LSB Steganography in Color and Grayscale Images*, ACM Workshop on Multimedia and Security, 2001.

[6] S. Dumitrescu, X. Wu, Z. Wang, *Detection of LSB Steganography via Sample Pair Analysis*, IEEE Transactions on Signal Processing, 2003.

[7] IETF, *RFC 9106 — Argon2 Memory-Hard Function*, 2021. https://www.rfc-editor.org/rfc/rfc9106

[8] scikit-image, collection d'images générales, image `coffee`. https://scikit-image.org/docs/stable/auto_examples/data/plot_general.html

[9] PyCA, documentation `AESGCM`. https://cryptography.io/en/latest/hazmat/primitives/aead/

Les références Web [1], [2], [3], [8] et [9] ont été vérifiées le 18 décembre 2026.

## Annexe A — Exercice LSB

Le détail du calcul de `Z = 01011010₂` est fourni dans `exercice-lsb.md`. Le résultat attendu est :

```text
[200, 117, 54, 33, 251, 90, 129, 64]
```

Chaque variation est bornée par 1 et la lecture des LSB reconstruit exactement l'octet `0x5A`.

## Annexe B — Commandes essentielles

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python -m pytest -q
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -m "Message de démonstration"
python -m stegocrypt reveler secret.png
python demo/demo_complete.py
python demo/experiences.py
```

Sous Windows, activer l'environnement avec `.venv\Scripts\Activate.ps1`. Sous macOS ou Linux, utiliser `source .venv/bin/activate`.

## Annexe C — Structure des preuves

- `rapport/resultats/tests.txt` : sortie des 27 tests ;
- `rapport/resultats/mesures.json` : environnement, PSNR et scrypt ;
- `rapport/resultats/chi2.json` : points bruts des courbes ;
- `rapport/resultats/demo-50.txt` et `demo-05.txt` : journaux complets ;
- `rapport/figures/` : figures générées, non dessinées manuellement ;
- `rapport/matrice-exigences.md` : traçabilité complète.

## Annexe D — Contribution et honnêteté expérimentale

La mention du groupe initial ZALS est conservée. La finalisation technique, les validations, la reproductibilité et les livrables de cette version sont organisés dans le dépôt de Louki (`dirdaymi`). Aucun résultat de messagerie ou de photo personnelle n'est inventé. Les actions qui exigent une manipulation humaine ou un compte externe sont explicitement signalées dans le fichier de suivi du projet.
