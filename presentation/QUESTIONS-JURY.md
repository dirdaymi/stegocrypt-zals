# Questions probables du jury — réponses en solo

## 1. Pourquoi AES-256 plutôt qu'AES-128 ?

AES-128 est déjà sûr pour les besoins courants. AES-256 offre une marge supplémentaire pour un coût faible ici. Le choix ne compense jamais un mauvais mot de passe.

## 2. Pourquoi GCM plutôt que CBC ?

CBC ne fournit pas d'authentification à lui seul ; il faut construire correctement un mécanisme supplémentaire, par exemple Encrypt-then-MAC. GCM fournit directement confidentialité et intégrité avec un tag. Le nonce doit rester unique pour une clé donnée.

## 3. Que se passe-t-il si un nonce est réutilisé avec la même clé ?

La réutilisation en GCM compromet gravement la confidentialité et l'authentification. Le projet tire un nouveau nonce et surtout une nouvelle clé à partir d'un nouveau sel pour chaque message.

## 4. Pourquoi scrypt plutôt que SHA-256 du mot de passe ?

SHA-256 est trop rapide pour servir seul de dérivation de mot de passe. scrypt ajoute un coût temporel et mémoire, ce qui augmente le prix d'une attaque par dictionnaire. Il ne rend pas un mot de passe faible sûr.

## 5. Le sel stocké dans l'image est-il une faille ?

Non. Le sel est public par conception. Il évite la réutilisation de tables précalculées et donne une clé différente à chaque message. Le secret est le mot de passe, pas le sel.

## 6. Comment prouvez-vous qu'AES est correct ?

Le vecteur FIPS 197 vérifie la primitive AES-256 de la bibliothèque sur un bloc connu. Il ne prouve pas toute l'application : les autres tests valident GCM, le format, les erreurs et la chaîne complète.

## 7. Pourquoi le bit de poids faible ?

Le modifier change la valeur d'un octet d'au plus 1 sur 255. La modification est donc faible visuellement. Cela n'empêche pas une détection statistique.

## 8. Pourquoi PNG plutôt que JPEG ?

PNG préserve les valeurs de pixels après décodage. JPEG recompresse avec perte et détruit les LSB. Le programme impose donc une sortie PNG et la démonstration montre la perte après JPEG.

## 9. Peut-on détecter le message ?

Oui. À fort remplissage, le χ² détecte nettement le mode séquentiel et peut encore produire un signal en mode dispersé. Des méthodes plus fortes existent. Un faible remplissage réduit le signal sans garantie absolue.

## 10. Que gagne un attaquant qui extrait les bits ?

En séquentiel, il obtient le bloc AES-GCM. Sans mot de passe, il ne peut pas le déchiffrer normalement ni le modifier sans faire échouer le tag. En dispersé, il doit aussi déterminer l'ordre de lecture.

## 11. À quoi sert la dispersion si AES protège déjà le contenu ?

Elle répartit les modifications et complique l'extraction directe. Elle améliore la discrétion face à certains tests locaux, mais ne constitue pas la protection principale du contenu.

## 12. Pourquoi la dispersion utilise-t-elle un sel fixe ?

Il faut reconstruire l'ordre avant de lire le bloc qui contient le sel AES. Une seconde dérivation utilise donc un sel fixe de format. Cette conception est publique ; la confidentialité repose sur AES-GCM.

## 13. GCM détecte-t-il toute modification de l'image ?

Non. Il détecte les modifications qui changent les données authentifiées effectivement extraites. Modifier des pixels inutilisés ou des bits sans effet sur la trame peut passer inaperçu.

## 14. Quelle est la différence avec un tatouage numérique ?

La stéganographie privilégie la discrétion du message. Le tatouage numérique privilégie généralement la robustesse d'une marque, même si sa présence est connue. Les objectifs et les méthodes diffèrent.

## 15. Qui a réalisé le travail ?

Le projet conserve la mention du groupe initial ZALS. J'ai organisé la finalisation en autonomie dans mon dépôt : corrections, tests supplémentaires, expériences reproductibles, documentation et présentation. Je ne revendique pas de relecture croisée ou de pull requests qui n'ont pas eu lieu, et je conserve les contributions initiales documentées.

## 16. Que feriez-vous avec plus de temps ?

Je comparerais LSB replacement et LSB matching, ajouterais une insertion adaptative, évaluerais Argon2id dans une nouvelle version de format et réduirais la mémoire de la permutation sur les grandes images. Je testerais aussi RS analysis en complément du χ².

## 17. Vos résultats sont-ils reproductibles ?

Oui. `python demo/experiences.py` régénère les journaux, les figures, les mesures PSNR, les courbes χ² et les tests. Les valeurs aléatoires peuvent varier légèrement. L'image et son SHA-256 sont indiqués.

## 18. Avez-vous prouvé que WhatsApp détruit le message ?

Non. Nous avons prouvé que la recompression JPEG et le redimensionnement détruisent ce message LSB. Un test WhatsApp réel « photo contre document » est une expérience distincte à réaliser avant de l'affirmer.
