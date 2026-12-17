# Audit — lot N3 (17 décembre 2026)

Plan proposé le 17/12 et validé par Amor, avec sa modification : à la place de « compter les nombres d'une liste », le chiffre manquant pour être divisible par deux nombres à la fois, avec toujours une seule réponse.

- `banque_n3_euclidienne.py` remplace les 3 modèles N3 de Division euclidienne (dont 2 refaisaient le N2-MLT) par 5 modèles : division par 11 à 40 (dividende à 3 chiffres) ; chiffre manquant pour 2 et 9 ou 4 et 9 ; chiffre manquant pour 5 et 9 ou 3 et 4 (avec 2 et 3, ou 3 et 5, une seule réponse donne toujours 4, ou 5 : écartés) ; plus grand et plus petit multiple de 26 à 50 par la division euclidienne.
- Les autres parties du N3 (Décimaux, Division par un décimal, Priorités, Distributivité) respectaient déjà l'objectif : inchangées.
- Tirage à tour de rôle étendu de N3 à N5 : `banque_n1_n6.generer(partie, niveau, sac)`, sac de l'élève passé par `app.py`.

Contrôles (`test_n3_lot_20261217.py`) : 1 000 tirages par modèle, oracle indépendant, une seule réponse et jamais 0, règles des deux critères citées, division euclidienne affichée pour les multiples ; rotation vérifiée de N3 à N5 pour les 5 parties. Trois anciens tests adaptés au remplacement validé.

Suite complète : 166 tests, 0 échec.
