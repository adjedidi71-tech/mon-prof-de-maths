# Rapport du lot 5 — Audit complet N1 à N6 (4 décembre 2026)

## Ce que demande la feuille de route
Audit complet (1 000 tirages par gabarit) et mise à jour du guide V2 § 13. Terminé quand : 5 parties × 6 niveaux × 3 gabarits au minimum, audit sans échec, test Streamlit et accord d'Amor, guide à jour.

## Ce qui a été vérifié
1. **Par gabarit** : les audits des lots 1, 2 et 4 sont relancés sur main. Chaque réponse est recalculée à partir du seul texte affiché à l'élève. 0 anomalie.
2. **Par exercice complet** : 1 000 exercices pour chacune des 30 cases (5 parties × 6 niveaux). Pour chaque exercice :
   - 4 questions, numérotées de 1 à 4, sans case unique ancienne ;
   - réponses numériques, positives, avec au plus 2 décimales ;
   - unités connues de la saisie ;
   - cases jumelles bien formées (quotient puis reste), reste jamais nul ;
   - écriture française : virgule décimale, signe −, espace des milliers, montants sans « ,00 » ;
   - pas deux fois le même calcul dans un exercice (N1 à N5) ;
   - correction N6 en 4 blocs ;
   - chaque exercice N1 à N5 contient tous les types d'opérations de son niveau (répartition entre les opérations, règle d'Amor du 5/12/2026) ;
   - tous les modèles de la case sont bien tirés.
   Résultat : 0 anomalie. Le script a été vérifié sur un exercice volontairement faux (il signale bien reste nul, point décimal, tiret, 3 décimales).
3. **Tests** : suite complète réussie.

## Résultat
- 97 modèles, au moins 3 par case : objectif atteint.
- 0 anomalie à l'audit.
- Guide V2 § 13.2 et § 13.3 mis à jour (règles des cases jumelles et des problèmes N6 décidées le 3/12, tableau des modèles).

## Ce qui n'est pas vérifiable automatiquement
- La montée de difficulté d'un niveau à l'autre : elle repose sur la conception des gabarits et sur le test d'Amor. (Il n'y a pas de montée exigée de la question 1 à la question 4 : précision d'Amor du 5/12/2026.)
- L'affichage réel dans l'appli : test Streamlit d'Amor.
