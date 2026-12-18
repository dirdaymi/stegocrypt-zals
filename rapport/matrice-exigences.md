# Matrice exigences — implémentation — preuves

| Exigence | Implémentation | Test ou expérience | Preuve |
|---|---|---|---|
| AES-256 conforme | `AESGCM` avec clé de 32 octets | `test_vecteur_officiel_fips197_aes256` | `tests/test_stegocrypt.py` |
| Confidentialité du message | `encrypt()` / `decrypt()` | aller-retour AES et chaîne complète | tests automatisés |
| Dérivation coûteuse | scrypt `N=2^15, r=8, p=1` | mesure de cinq dérivations | `resultats/mesures.json` |
| Sel et nonce non réutilisés par le format | `os.urandom()` à chaque appel | `test_aes_sel_et_nonce_differents` | tests automatisés |
| Intégrité du chiffré | tag GCM de 128 bits | `test_aes_detecte_modification`, acte 5 | tests et `demo-50.txt` |
| Refus d'un mauvais mot de passe | permutation et authentification | trois tests dédiés, acte 5 | tests et `demo-50.txt` |
| Insertion LSB bornée à ±1 | masque `0xFE` puis OR | `test_lsb_ecart_maximal_de_un` | tests automatisés |
| Capacité contrôlée | `capacity_bytes()` | dépassement et image trop petite | tests automatisés |
| Format de sortie sans perte | suffixe PNG obligatoire | `test_lsb_refuse_jpeg`, test CLI | tests automatisés |
| Modes séquentiel et dispersé | `_order()` | chaîne complète paramétrée | tests automatisés |
| Conservation de l'alpha | concaténation du canal alpha | `test_canal_alpha_conserve` | tests automatisés |
| Texte Unicode | encodage UTF-8 du message | chaîne complète Unicode | tests automatisés |
| Fichiers binaires | API en octets et CLI `-f/-o` | octets 0 à 255 et aller-retour CLI | `test_cli.py`, `test_cas_limites.py` |
| Message vide | bloc AES sans bourrage | `test_message_vide` | tests automatisés |
| Formats d'image variés | conversion en RGB/RGBA | niveaux de gris, palette, RGBA | tests automatisés |
| Trame corrompue | marqueur et longueur validés | `test_longueur_de_trame_incoherente` | tests automatisés |
| Fragilité JPEG documentée | expérimentation | `test_jpeg_detruit_le_message`, acte 6 | tests et journaux |
| Imperceptibilité mesurée | PSNR et fraction modifiée | quatre tailles de message | `psnr.csv`, `figure-psnr.png` |
| Stéganalyse étudiée | χ² sur portions croissantes | remplissages 50 % et 5 % | `chi2.json`, figures |
| Console Windows fiable | configuration UTF-8 commune | processus initialisé en CP1252 | `test_cli.py` |
| Erreurs CLI compréhensibles | exceptions contrôlées | absence de fichier, JPEG, mot de passe vide | `test_cli.py` |

## Résultat global

```text
27 passed
```

La matrice distingue la conformité de la primitive AES, fournie par la bibliothèque, de la validation du format et de l'intégration propres à StegoCrypt. Les résultats statistiques sont expérimentaux et dépendent de l'image, du message et du remplissage.
