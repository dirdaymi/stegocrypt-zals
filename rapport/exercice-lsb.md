# Exercice LSB réalisé à la main

## Objectif

Cacher la lettre `Z` dans les huit premiers octets de couleur de trois pixels RGB, sans chiffrement, afin de vérifier manuellement l'opération réalisée dans `stegocrypt/stego_lsb.py`.

## Données

Le code ASCII de `Z` est `0x5A`, soit `01011010` en binaire. Les octets de couleur initiaux sont :

| Pixel | R | G | B |
|---|---:|---:|---:|
| P0 | 200 | 117 | 54 |
| P1 | 33 | 250 | 91 |
| P2 | 128 | 64 | 7 |

Les huit bits sont écrits dans l'ordre `R0 G0 B0 R1 G1 B1 R2 G2` :

```text
Z = 0 1 0 1 1 0 1 0
```

## Calcul

Pour chaque octet `x` et chaque bit `b` :

```text
nouvel_octet = (x AND 0xFE) OR b
```

Le masque `0xFE` met le bit de poids faible à zéro. L'opération `OR b` y place ensuite le bit du message.

| Octet | Valeur initiale | LSB initial | Bit à écrire | Valeur finale | Modification |
|---|---:|---:|---:|---:|---|
| R0 | 200 | 0 | 0 | 200 | aucune |
| G0 | 117 | 1 | 1 | 117 | aucune |
| B0 | 54 | 0 | 0 | 54 | aucune |
| R1 | 33 | 1 | 1 | 33 | aucune |
| G1 | 250 | 0 | 1 | 251 | +1 |
| B1 | 91 | 1 | 0 | 90 | −1 |
| R2 | 128 | 0 | 1 | 129 | +1 |
| G2 | 64 | 0 | 0 | 64 | aucune |

Trois octets sur huit changent. La variation absolue ne dépasse jamais 1, ce qui est la propriété vérifiée automatiquement par `test_lsb_ecart_maximal_de_un`.

## Vérification Python

```python
v = [200, 117, 54, 33, 250, 91, 128, 64]
b = [0, 1, 0, 1, 1, 0, 1, 0]
resultat = [(x & 0xFE) | bit for x, bit in zip(v, b)]
assert resultat == [200, 117, 54, 33, 251, 90, 129, 64]
```

## Lecture inverse

Le récepteur calcule `valeur & 1` sur chaque octet modifié. Il retrouve :

```text
0 1 0 1 1 0 1 0 = 0x5A = Z
```

Cet exercice ne démontre que l'encodage. Sans AES, toute personne qui connaît l'ordre de lecture peut reconstruire le message. La discrétion visuelle ne constitue donc pas une confidentialité cryptographique.
