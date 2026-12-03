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
