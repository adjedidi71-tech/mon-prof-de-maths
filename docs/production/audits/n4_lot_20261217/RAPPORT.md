# Audit — lot N4 (17 décembre 2026)

Plan validé par Amor le 17/12 : N4 nettement plus difficile que N3 ; rien ne change de N1 à N3.

- `banque_n4.py` remplace le tirage du N4 (les anciens dictionnaires N4 restent dans `banque_n1_n6.py` mais ne sont plus tirés, sauf N4-DIV-G1, N4-DIV-G4, N4-DIS-G1 et N4-DIS-G5, repris).
- Parties de calcul (Décimaux, Division par un décimal, Priorités, Distributivité) : chaque exercice = 2 questions « Calcule » + 2 questions d'un autre style, tirées à tour de rôle :
  - A, calcul à trou : au moins 3 opérations, correction « On remonte le calcul… » avec vérification ;
  - B, erreur à corriger : au moins 3 opérations, erreur typique nommée (gauche à droite, × au lieu de ÷, parenthèse oubliée, distributivité oubliée) ; on demande le bon résultat ;
  - C, comparer : « Écris le plus grand résultat : E1 ou E2 ».
- Division par un décimal : calculs directs à 3 et 4 opérations.
- Distributivité : développer, décomposer (98, 99, 101, 102 avec des décimaux), regrouper, « sachant que » ; un seul modèle à facteur commun visible.
- Division euclidienne : plus de « combien de multiples entre… ». Raisonner à l'envers : retrouver le diviseur, le plus grand reste possible, un nombre ayant un reste imposé, le chiffre manquant pour trois critères, la division d'un nombre à 4 chiffres par 13 à 60.
- Consigne des parties de calcul : « Calcule, complète ou réponds : ».

Contrôles (`test_n4_lot_20261217.py`) : 1 000 tirages par modèle, évaluateur exact en fractions, au plus 2 décimales, aucun résultat négatif, au moins 3 opérations pour les styles A et B, réponse unique, vérification affichée, rotation (aucun modèle oublié). Un ancien test de rotation N3 restreint à N3 et N5.

Suite complète : 172 tests, 0 échec.
