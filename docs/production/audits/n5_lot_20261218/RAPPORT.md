# Lot N5 du chapitre 1 — rapport (18/12/2026)

## Ce qui a été fait (plan validé par Amor le 18/12/2026)

| Partie | Exercice N5 | Modèles |
|---|---|---|
| Nombres décimaux | 2 calculs + 1 trou + 1 erreur/comparer | G1, G2, G5 (anciens), G6, G7 (crochets) ; B, C |
| Division par un décimal | idem | G1, G3 (anciens), G6, G7 (crochets) ; B, C |
| Priorités | idem | G6, G7, G8 (crochets), G9 phrase à traduire ; B, C |
| Distributivité | idem | G4 (ancien), G6 développer, G7 factoriser, G8 décomposer ; B, C. G1-G3 retirés (E5) |
| Division euclidienne | 4 modèles, pas de trou | G3 grande division, G4 multiple commun (anciens), G6 diviseur commun, G7 trois nombres liés, G8 reste imposé |

- Trou : 5 opérations, sous 3 formes à tour de rôle (programme, « X pense à un nombre », égalité à trou). Distributivité : « k × … + k × b − c × d = R ».
- Hors trou : 5 ou 6 opérations par calcul. Les questions B et C contiennent des crochets en Décimaux, Division par un décimal et Priorités : chaque exercice en a donc au moins un.
- Nouveaux calculs corrigés une opération à la fois, dans l'ordre des priorités.
- N4 : « divisible à la fois par trois nombres » tire une fois sur deux deux nombres liés (ex. 4 et 10) ; la correction cherche d'abord le multiple commun des deux nombres liés.
- Correctif : la borne « inférieur à N » est au moins le double du multiple commun (sinon la réponse pouvait être 0).

## Vérifications

- 187 tests OK (suite complète), dont `test_n5_lot_20261218.py` : 1 000 tirages par modèle, oracle indépendant qui recalcule la réponse depuis le texte affiché (recherche exhaustive pour les questions de divisibilité), 5 ou 6 opérations, crochets, tour de rôle, une question à trou par exercice de calcul.
- `test_trous_20261217.py` étendu au N5 (programme de 5 étapes, égalité à 5 opérations, formes à tour de rôle).
- Simulation de 30 séries de 5 exercices (fonctions de l'appli, sac persistant) : 600 questions, 6 déjà vues dans les 30 séries et 1 seule dans les 3 séries précédentes ; chaque modèle direct sort 12 à 15 fois par partie, chaque modèle de Division euclidienne 24 fois.

## Points à signaler

- Les anciens modèles N5-DEC-G1, G2 et N5-DIV-G1, G3 (gardés : 5 ou 6 opérations) regroupent parfois deux opérations dans une étape de correction.
- N5-EUC-G4 (ancien « plus petit multiple commun ») reste sur de petits nombres (ex. 8 et 14) ; c'est lui qui se répète le plus. À remplacer si Amor le trouve trop simple.

Aperçu : `APERCU_N5.md`.

## Retour du test d'Amor (18/12/2026, soir)

- « Divisible par trois nombres » sortait dans presque chaque série, avec des triplets proches (6, 8, 5). Désormais, deux nombres liés sortent une fois sur deux (« parfois ») ; 18 triplets liés et 10 sans diviseur commun.
- « Plus petit multiple commun à 15 et 20 » ressemblait au N4 : N5-EUC-G4 remplacé par N5-EUC-G9 (deux nombres liés, le plus grand au-delà de 20, donc jamais une paire du N4 ; ex. 18 et 48 → 144).
- Deux nouveaux modèles : N5-EUC-G10 (plus grand diviseur commun à trois nombres, ex. 48, 80 et 96) et N5-EUC-G11 (nombre d'un intervalle divisible par a, avec un reste imposé par b ; une seule réponse). 7 modèles : chacun sort dans 4 exercices sur 7.
- Simulation de 30 séries : « trois nombres » dans 17 séries sur 30 (au lieu de 24), 13 triplets différents sur 17 tirages ; 187 tests OK.
