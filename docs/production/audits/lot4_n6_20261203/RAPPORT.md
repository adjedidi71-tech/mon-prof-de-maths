# Rapport du lot 4 — Problèmes simples N6 (3 décembre 2026)

## Ce que demande le référentiel
N6 pour les 5 parties : au moins 3 gabarits de problèmes simples par partie, chaque question disant quoi calculer.

## Constat avant le lot
Les lots 1 à 3 avaient déjà créé 3 problèmes N6 par partie. Pour Priorités, Décimaux et Division par un décimal, ils couvrent les thèmes du référentiel. Pour Division euclidienne et Distributivité, il manquait des thèmes cités par le référentiel.

## Ajouts
| Partie | Problème | Thème | Réponses |
| --- | --- | --- | --- |
| Division euclidienne | N6-EUC-P4 | Nombre de cars | cars remplis, élèves sans place, cars à réserver (q + 1), places libres |
| Division euclidienne | N6-EUC-P5 | Deux départs qui se répètent | départs de chacun, premier départ commun, départs communs |
| Distributivité | N6-DIS-P4 | L'erreur de Lila (n × a + b au lieu de n × (a + b)) | résultat de Lila, prix correct, écart, prix des stylos |
| Distributivité | N6-DIS-P5 | Remise par article et budget | prix remisé, prix payé, économie, argent restant |

Aucun changement de N7-N9, de l'historique, de la banque QCM ni du diagnostic.

## Vérifications
- Tests : 118 tests, tous réussis (Python 3.11).
- Audit (`audit_lot4.py`, 1 000 tirages par gabarit) : 0 anomalie. Les réponses sont recalculées à partir du seul texte de l'énoncé.
- Variété : au moins 190 énoncés différents sur 200 par niveau.

## Points d'attention
- N6-EUC-P5 compte les départs après le départ commun de l'heure donnée, jusqu'à la fin incluse (60 minutes ÷ 12 = 5 départs). La correction l'écrit ainsi.

## Correctifs après le test d'Amor (3 décembre 2026)
- Message sous un exercice : la mention « Les réponses rédigées ne sont pas obligatoires » n'apparaît que si l'exercice a une case de texte libre.
- Problèmes N6 de division (melons, équipes, billes, cars) : le quotient et le reste étaient deux questions. Ils forment maintenant UNE question en cases jumelles, juste seulement si les deux cases sont justes. Une question simple est ajoutée pour garder 4 questions (validé par Amor) :
  - melons : prix de vente des caisses complètes ;
  - équipes : ballons pour les équipes complètes ;
  - billes : billes nécessaires en tout pour avoir une bille de plus par lot ;
  - cars : prix des cars réservés.
- Accord au singulier (« 1 melon ») appliqué aux problèmes N6 ; reste au moins égal à 2 quand un verbe suit (« 3 élèves restent »).
- Tests : 120 tests réussis. Audit relancé : 0 anomalie.

## Deuxième retour d'Amor (3 décembre 2026, cases jumelles de N1 à N6)
- Correction d'une division euclidienne : « 141 ÷ 8 : quotient 17, reste 5. Vérification : 141 = 8 × 17 + 5, et 5 < 8. »
- Problèmes : les 2 cases jumelles sur une même ligne, libellé au-dessus de chaque case, sous « Question 1 » (aperçu téléphone : `apercu_telephone_melons.png`).
- Courte note sous le premier couple de cases : « Ces 2 cases comptent pour une seule réponse : la question est juste si les deux sont justes. »
- « Vérifier mes réponses » : une ligne par question. Exemple : « ✗ Question 1 (caisses complètes et melons restants) : Essaie encore. La case « Melons restants » est fausse. » En calcul : « Calcul 2 (quotient et reste) ».
- Reste jamais nul dans aucun tirage de N1 à N6 (N2 : égalité donnée et zéro dans le quotient corrigés).
- Tests : 122 réussis. Audit : 0 anomalie.

## Troisième retour d'Amor (3 décembre 2026)
- Équipes : la question « élèves dans les équipes complètes » venait juste après « élèves manquants pour une équipe de plus », d'où une ambiguïté. Nouvel ordre : 1. équipes complètes et élèves sans équipe ; 2. élèves dans les équipes complètes ; 3. ballons pour les équipes complètes ; 4. élèves manquants pour une équipe de plus.
- Melons, billes, cars vérifiés : chaque question après « une caisse / bille / car de plus » parle bien de cette situation (caisses en tout, billes en tout, prix des cars réservés). Pas de changement.

## Relecture de tous les problèmes N6 (pièges d'enchaînement), 3 décembre 2026
Les 18 problèmes N6 (5 parties) ont été relus. Corrigés :
- N6-EUC-P1 (melons) : « compléter une caisse de plus » puis « caisses complètes » prêtait à confusion. Nouvel ordre : 1. caisses complètes et melons restants ; 2. vente des caisses complètes ; 3. melons manquants pour remplir la dernière caisse ; 4. caisses en tout, avec cette dernière caisse.
- N6-EUC-P5 (départs) : l'énoncé précise « sans compter le départ de 7 h ».
- N6-DEC-P1 (kits) : « le prix de la commande après la réduction ».
- N6-DIS-P2 (stylos) : « Nathan paie ses 39 stylos avec un billet de … ».
Sans ambiguïté, inchangés : PRI-P1 à P3, DEC-P2, DEC-P3, DIV-P1 à P3, DIS-P1, DIS-P3 à P5, EUC-P3, EUC-P4 (les questions qui suivent une hypothèse la nomment explicitement).

## Quatrième retour d'Amor (3 décembre 2026)
- Décimales : toutes les divisions de N6 ont été vérifiées (part de chaque élève, bracelets, bouteilles, prix au kilogramme, cartes par lot, départs). Sur 20 000 tirages par problème, aucune réponse n'a plus de 2 décimales. Un test permanent le vérifie désormais pour tous les problèmes N6 (3 000 tirages chacun).
- Melons : la question « caisses en tout » (toujours quotient + 1) est remplacée. Nouvel ordre : 1. caisses complètes et melons restants ; 2. vente des caisses complètes ; 3. melons dans les caisses complètes ; 4. gain total (caisses complètes + melons restants vendus à l'unité).
