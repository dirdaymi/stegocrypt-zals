# StegoCrypt — support oral en solo

Source : `slides.json`. Les notes sont également intégrées au PowerPoint.

## 1. StegoCrypt (0:20)

**Cacher un message chiffré dans une image**

- LSB + AES-256-GCM + scrypt
- Cryptographie — Sujet 4 — Groupe ZALS
- Louki · 18 décembre 2026

Visuels : `../demo/images/couverture.png`

**Note orateur :** Bonjour. Je vais vous montrer comment cacher un message dans une image sans le laisser en clair, puis comment mesurer ce que cette méthode garantit réellement et ce qu'elle ne garantit pas.

## 2. Confidentialité ≠ discrétion (1:00)

- Ève connaît les algorithmes : seul le mot de passe est secret.

Chiffrement seul — Contenu illisible — Présence visible → LSB seul — Présence discrète — Contenu extractible → LSB + AES — Contenu protégé — Présence discrète

**Note orateur :** Alice veut écrire à Bob tandis qu'Ève observe. Le chiffrement cache le contenu mais pas l'existence d'un secret. La stéganographie cache cette existence dans une photo, mais si le texte est en clair, connaître la méthode suffit à le lire. Les deux techniques sont donc complémentaires.

## 3. Le principe du LSB (1:20)

- 1 bit inséré par octet R, G ou B
- Variation maximale : ±1 sur 255
- Capacité = largeur × hauteur × 3 bits − en-tête

200 — 1100 1000 → Bit à écrire : 1 — (x AND 0xFE) OR bit → 201 — 1100 1001

**Note orateur :** Chaque canal de pixel contient un octet. On remplace seulement son bit de poids faible. Si le bit est déjà correct, rien ne change ; sinon la valeur varie de un. Pour la lettre Z, huit positions suffisent. Sur notre image 600 par 400, la capacité après l'en-tête est 89 994 octets.

## 4. AES-256 en une diapositive (1:10)

- Chiffrement symétrique · blocs de 128 bits
- Clé de 256 bits · 14 tours
- Primitive reconnue : cryptography / OpenSSL
- Vecteur officiel FIPS 197 vérifié

SubBytes — Confusion → ShiftRows — Diffusion → MixColumns — Diffusion → AddRoundKey — Sous-clé

**Note orateur :** AES est un chiffrement par blocs. Nous utilisons la variante à clé de 256 bits, donc 14 tours. Nous ne réécrivons pas la primitive : nous utilisons cryptography. Le test FIPS vérifie un bloc connu ; les autres tests valident notre chaîne et notre format.

## 5. Pourquoi GCM ? (1:00)

- ECB : les motifs restent visibles — ne pas l'utiliser
- CBC ou CTR seuls : confidentialité, pas d'intégrité
- GCM : chiffrement + tag d'authentification de 128 bits
- Nonce de 96 bits jamais réutilisé avec une même clé
- Un bit du chiffré modifié ⇒ déchiffrement refusé

**Note orateur :** Le projet a besoin de plus que la confidentialité. Sans authentification, une image altérée pourrait produire du bruit sans alerte. GCM ajoute un tag. Notre octet de version est aussi authentifié comme donnée associée. Un nouveau sel et un nouveau nonce sont générés pour chaque message.

## 6. Du mot de passe à la clé : scrypt (0:50)

- Sel aléatoire de 16 octets, stocké en clair
- N = 2¹⁵ · r = 8 · p = 1 · environ 32 Mio
- Médiane mesurée : 69,5 ms par dérivation
- 10 millions d'essais ≈ 8,05 jours sur un processus
- Un mot de passe faible reste le maillon faible

**Note orateur :** Un simple SHA-256 du mot de passe serait trop rapide. scrypt coûte du temps et environ 32 Mio de mémoire. Notre mesure donne environ 70 millisecondes. L'extrapolation à dix millions d'essais vaut seulement pour un processus ; elle ne représente pas un attaquant parallèle. Le sel n'est pas secret.

## 7. Notre chaîne : chiffrer PUIS cacher (1:10)

- Surcoût : 45 octets crypto + 6 octets de trame = 51 octets
- Deux dérivations distinctes : clé AES et ordre de dispersion

Message — Octets → scrypt + AES-GCM — 45 octets ajoutés → Trame ZS + longueur — 6 octets → Insertion LSB — Séquentielle ou dispersée → Image PNG — Stégo

**Note orateur :** Nous chiffrons d'abord pour que les bits insérés ressemblent à du bruit et pour protéger le contenu. La trame ajoute le marqueur ZS et la longueur. La clé AES utilise le sel caché dans le bloc ; la dispersion utilise un sel fixe, car il faut connaître l'ordre avant de lire ce bloc.

## 8. Démonstration 1/2 — Cacher et révéler (2:00)

- Capacité : 89 994 octets
- 122 octets → bloc de 167 octets → 1 384 bits écrits
- Message récupéré strictement identique

```bash
python -m stegocrypt capacite demo/images/couverture.png
python -m stegocrypt cacher demo/images/couverture.png secret.png -m "Rendez-vous à 14 h"
python -m stegocrypt reveler secret.png
```

**Note orateur :** Je lance les trois commandes et j'utilise uniquement le mot de passe public de démonstration Mundiapolis-2026!. Je montre que le mot de passe n'apparaît pas pendant la saisie. Si le terminal pose problème, je passe immédiatement au journal demo-50.txt : je ne perds pas de temps à déboguer en public.

## 9. Démonstration 2/2 — Intégrité et fragilité (1:30)

- Mauvais mot de passe : refusé
- Un bit du chiffré inversé : tag GCM invalide
- JPEG 95 / 75 et redimensionnement : message perdu

```bash
python demo/falsifier.py secret_seq.png secret_falsifie.png
python -m stegocrypt reveler secret_falsifie.png --sequentiel
```

**Note orateur :** Le mode séquentiel permet de connaître la position à falsifier. Un seul bit modifié dans le chiffré suffit à faire échouer GCM. Je précise que GCM ne détecte pas nécessairement une modification de pixels inutilisés. Les tests JPEG prouvent la fragilité, mais ne sont pas présentés comme un test WhatsApp réel.

## 10. Imperceptibilité mesurée (0:50)

- 100 octets : 78,77 dB
- 10 Kio : 60,57 dB
- 50 % de la capacité : 54,15 dB
- 40 dB est un repère, pas une preuve d'indétectabilité

Visuels : `../rapport/figures/figure-psnr.png`

**Note orateur :** Le PSNR reste élevé et diminue logiquement lorsque le message grandit. À 50 %, environ un quart des octets de couleur changent. Une image peut rester visuellement proche tout en étant statistiquement détectable : c'est l'objet de la diapositive suivante.

## 11. Peut-on détecter le message ? (1:30)

- χ² : les paires (2k, 2k+1) s'égalisent après insertion
- Séquentiel : signal fort dans la zone remplie
- Dispersé : test affaibli, mais aucune garantie
- Petit échantillon : faux positifs possibles

Visuels : `../rapport/figures/figure_chi2-50.png`, `../rapport/figures/figure_chi2-05.png`

**Note orateur :** À 50 %, le séquentiel est trahi jusqu'à la fin du message. La dispersion répartit les modifications et affaiblit ce test global. À 5 %, on observe encore la zone séquentielle, mais l'image originale produit déjà une valeur élevée à 1 %. Il faut donc regarder toute la courbe et la taille de l'échantillon, jamais un seul chiffre.

## 12. Limites et améliorations (0:50)

- JPEG / redimensionnement → méthodes DCT, F5
- LSB replacement → LSB matching
- Zones lisses et forte charge → insertion adaptative
- Mot de passe → phrase longue et Argon2id
- Très grandes images → permutation moins coûteuse en mémoire

**Note orateur :** Notre prototype est volontairement simple. Il faut transmettre le PNG sans perte et garder une charge raisonnable. Les améliorations possibles portent sur la robustesse, la détectabilité, la dérivation et la mémoire. Elles ne changent pas le fait qu'un mot de passe robuste reste indispensable.

## 13. Conclusion (0:30)

- Contenu confidentiel : AES-256-GCM
- Données cachées authentifiées : tag GCM
- Discrétion mesurée : PSNR et expériences χ²
- Aucune promesse absolue d'indétectabilité ou de robustesse

**Note orateur :** Pour conclure : le contenu est chiffré et authentifié, et sa présence est discrète dans nos conditions expérimentales. Nous ne prétendons pas que toute image est indétectable ou que toute modification est détectée. Les 27 tests et les scripts permettent de vérifier ces affirmations.

## 14. Questions (—)

- NIST FIPS 197 · NIST SP 800-38D
- RFC 7914 scrypt · Westfeld & Pfitzmann 1999
- Code, rapport, mesures et figures : github.com/dirdaymi/stegocrypt-zals
- Démonstrations reproductibles : python demo/experiences.py

**Note orateur :** Je vous remercie. Je peux maintenant répondre sur le LSB, AES-GCM, scrypt, les résultats χ² ou les choix d'implémentation.
