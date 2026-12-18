# Journal des versions

## [1.0.0] — 2026-12-18

### Ajouté

- chaîne complète AES-256-GCM, scrypt et insertion LSB ;
- modes séquentiel et dispersé, CLI et analyse χ²/PSNR ;
- démonstration en sept actes et script d'expériences reproductibles ;
- 27 tests unitaires et d'intégration ;
- rapport de 14 pages en Markdown, HTML et PDF ;
- présentation en solo de 14 diapositives en PPTX, HTML et PDF ;
- guide oral, questions du jury et matrice exigences/tests ;
- validateur local du dépôt et modèle de workflow CI pour Windows et Ubuntu.

### Corrigé

- échecs `UnicodeEncodeError` sous Windows CP1252 ;
- erreurs CLI non contrôlées pour les entrées courantes ;
- images trop petites pour contenir la trame ;
- normalisation des fins de ligne des fichiers texte.

### Vérifié

- 27 tests réussis ;
- démonstration complète sous Windows sans `PYTHONUTF8` manuel ;
- 14 diapositives PDF/PPTX avec notes orateur ;
- 14 pages de rapport PDF ;
- mesures PSNR, χ² et scrypt régénérables.

## [0.1.0] — 2026-12-18

- version initiale du groupe ZALS publiée sur GitHub ;
- 16 tests initiaux et documentation de préparation.
