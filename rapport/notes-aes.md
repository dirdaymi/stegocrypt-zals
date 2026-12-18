# Notes techniques — AES-256-GCM et scrypt

## 1. Pourquoi une bibliothèque cryptographique

Le projet utilise `cryptography.hazmat.primitives.ciphers.aead.AESGCM`. AES n'est pas réimplémenté : une primitive maison augmenterait le risque d'erreurs algorithmiques, de fuites auxiliaires et de mauvaise gestion du nonce.

Le test `test_vecteur_officiel_fips197_aes256` vérifie le vecteur de l'annexe C.3 de FIPS 197 :

```text
Clé    : 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f
Clair  : 00112233445566778899aabbccddeeff
Chiffré: 8ea2b7ca516745bfeafc49904b496089
```

Ce test valide le bloc AES-256 brut fourni par la bibliothèque. Il ne suffit pas, à lui seul, à valider le format StegoCrypt : les autres tests couvrent le sel, le nonce, le tag, les erreurs et la chaîne complète. ECB est utilisé uniquement pour exprimer ce vecteur d'un bloc ; aucun message utilisateur n'est chiffré en ECB.

## 2. AES et GCM

AES est un chiffrement symétrique par blocs de 128 bits. Avec une clé de 256 bits, il applique 14 tours. GCM transforme ce chiffrement par blocs en mécanisme AEAD :

- confidentialité par le chiffrement en mode compteur ;
- intégrité et authenticité par un tag de 128 bits ;
- authentification de données associées non chiffrées (AAD).

Le nonce fait 12 octets, taille recommandée pour GCM. Il ne doit jamais être réutilisé avec la même clé. Ici, un nouveau sel scrypt produit une nouvelle clé pour chaque appel et un nonce aléatoire est également généré.

L'octet de version est fourni comme AAD. Le tag protège donc le chiffré et cette version. Une modification du sel ou du nonce conduit également à un échec, car la clé ou le calcul GCM change. Le marqueur et la longueur de la trame LSB sont validés séparément ; toute modification du chiffré effectivement extrait est détectée par GCM.

## 3. Format du bloc cryptographique

| Champ | Taille | Rôle |
|---|---:|---|
| version | 1 octet | version du format, aussi utilisée comme AAD |
| sel | 16 octets | dérivation scrypt propre au message |
| nonce | 12 octets | entrée aléatoire de GCM |
| chiffré | taille du message | contenu confidentiel |
| tag | 16 octets | authentification GCM |
| **Surcoût** | **45 octets** | 1 + 16 + 12 + 16 |

La trame LSB ajoute encore 6 octets : marqueur `ZS` sur 2 octets et longueur big-endian sur 4 octets. Le surcoût total est donc de 51 octets.

## 4. Dérivation scrypt

Paramètres retenus :

```text
N = 2^15, r = 8, p = 1, longueur de clé = 32 octets
```

La mémoire approximative de la zone principale est :

```text
128 × N × r = 128 × 32768 × 8 = 33 554 432 octets = 32 Mio
```

Le sel n'est pas secret. Son caractère aléatoire et propre à chaque message empêche la réutilisation directe de tables précalculées et évite de dériver deux fois la même clé à partir du même mot de passe.

## 5. Coût mesuré et attaque par dictionnaire

Le script `demo/experiences.py` a exécuté cinq dérivations avec le même sel de mesure. Sur l'environnement du rapport :

| Mesure | Résultat |
|---|---:|
| médiane | 0,069540 s |
| minimum | 0,067516 s |
| maximum | 0,072526 s |
| estimation pour 10 millions d'essais sur un processus | 8,049 jours |

Calcul :

```text
10 000 000 × 0,069540 / 86 400 = 8,049 jours
```

Cette estimation est volontairement limitée : elle ne modélise ni plusieurs cœurs, ni GPU/ASIC, ni optimisation spécifique, ni la dérivation de dispersion. Elle montre surtout la différence d'échelle avec un simple SHA-256 très rapide. Un mot de passe faible reste malgré tout vulnérable.

## 6. Clé de dispersion distincte

La clé AES ne peut pas utiliser le sel caché dans l'image pour déterminer les positions : il faut connaître les positions avant de pouvoir lire ce sel. Une seconde dérivation utilise donc :

```text
scrypt(mot_de_passe, sel = "stegocrypt-perm-salt-v1", N = 2^14, r = 8, p = 1)
```

Le résultat alimente SHA-256 puis une graine de permutation NumPy. Le sel de dispersion est fixe et public ; la confidentialité du contenu repose sur AES-GCM, non sur le secret de l'algorithme de permutation.

## 7. Erreur volontairement ambiguë

Au déchiffrement, le programme indique « mot de passe incorrect ou image/données modifiées ». GCM ne permet pas de distinguer ces deux causes : dans les deux cas, le tag calculé ne correspond pas. Cette formulation évite de promettre un diagnostic que le mécanisme cryptographique ne fournit pas.

## Références

- NIST, FIPS 197, *Advanced Encryption Standard*, mise à jour 2023 : https://csrc.nist.gov/pubs/fips/197/final
- NIST, SP 800-38D, *Galois/Counter Mode (GCM) and GMAC* : https://csrc.nist.gov/pubs/sp/800/38/d/final
- C. Percival et S. Josefsson, RFC 7914, *The scrypt Password-Based Key Derivation Function* : https://www.rfc-editor.org/rfc/rfc7914
- PyCA, documentation `AESGCM` : https://cryptography.io/en/latest/hazmat/primitives/aead/

Liens vérifiés le 18 décembre 2026.
