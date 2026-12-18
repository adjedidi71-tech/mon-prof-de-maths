# Audit — questions à trou N1-N4 et N4 corrigé (17 décembre 2026)

Suite au test du N4 par Amor (17/12) et à ses décisions du même jour.

## Vérification du programme
- Programme de 5e (académie de Bordeaux, 2026) : les « opérations à trou » se résolvent par l'opération inverse, avec une seule opération (ax = c, x + b = c).
- Manuel Nathan 5e, chapitre 1 : ex. 71 p. 25 (tableau dividende, diviseur, quotient, reste à compléter) ; ex. 90 p. 26 (programme de calcul de 3 étapes à remonter) ; casse-tête p. 26 (÷ 0,25 puis × 1,6) ; ex. 84 p. 27 (34 × 603 sachant 34 × 3 et 34 × 6).

## Décisions d'Amor (17/12/2026)
- Une question à trou par exercice : 1 opération en N1, 2 en N2, 3 en N3, 4 en N4 ; en N3 et N4, sous la forme d'un programme de calcul, comme dans le manuel.
- Nombre d'opérations hors trou : 3 ou 4 en N4, 5 ou 6 en N5 (lot N5). Cette règle ne concerne pas les trous.

## Ce qui change
- `banque_trous.py` : 5 trous N1 (+, −, ×, ×÷10/100/1 000, ÷), 7 trous N2 (avec Priorités et Distributivité), programmes de calcul N3 et N4 (Décimaux, Division par un décimal, Priorités) et trous de Distributivité N3 (3 opérations) et N4 (4 opérations).
- Pas de trou en Division euclidienne, divisibilité, multiples et diviseurs (le chiffre manquant y joue déjà ce rôle), ni en Priorités N1 (une question y a déjà 2 opérations). Aucune compétence retirée.
- `_exercice_calcul(..., trou=...)` : la question à trou prend une des 4 places, au hasard ; les 3 autres suivent la rotation habituelle. Consignes : « Calcule, ou complète : » (N1-N2), « Calcule, ou réponds : » (N3).
- N4 : 2 calculs + 1 programme de calcul + 1 question « erreur » ou « comparer ». L'ancien calcul à trou (égalité) est retiré. Remplacés pour avoir 3 ou 4 opérations : N4-PRI-G1 (5) et G2 (6) → G6, G7 ; « erreur » Priorités (5 → 4) ; facteur commun (5 → 4, G9) ; comparaison en Distributivité (2 → 3). « 0,5 × 96 × 20 » (pas de la distributivité) et « 8,28 × 102 − 50 » (trop simple) remplacés par « Sachant que 34 × 3, 34 × 6, 34 × 9…, calcule 34 × 936 » (G11, manuel ex. 84) et « 49 × 9,9 + 24 × 1,01 » (G10). « Sachant que 63 × 11 = … » (N4-DIS-G1) retiré du N4, pour ne pas avoir deux trous.
- Programmes de calcul : jamais deux fois de suite la même opération, au moins la moitié des étapes en × ou ÷, valeurs intermédiaires positives avec au plus 2 décimales, nombres entiers en Priorités.

## Contrôles
- `test_trous_20261217.py` : 1 000 tirages par modèle, réponse recalculée depuis la phrase affichée (égalité vérifiée, programme rejoué), nombre d'opérations par niveau, un trou par exercice de calcul et aucun ailleurs, N5 inchangé.
- `test_n4_lot_20261217.py` : 3 ou 4 opérations hors trou (sauf « Sachant que… calcule 34 × 936 »).
- Anciens tests N1, N2, N3 adaptés (3 questions sur 4 viennent des modèles quand il y a un trou).
- Suite complète : 177 tests, 0 échec.

## Ajouts du 18 décembre 2026 (test d'Amor)
- Correction N1 « 3,9 × … = 390 » : « Pour passer de 3,9 à 390, chaque chiffre s'est décalé de 2 rangs vers la gauche, donc 3,9 a été multiplié par 100. »
- Simulation de 30 séries par niveau (mêmes fonctions de tirage que l'appli, sac de rotation) : tirage équilibré ; en N4, Division euclidienne trop pauvre (5 modèles), « trois critères » limité à 12 versions ; programme de calcul = 15 % des questions en N3-N4.
- Choix d'Amor (A) : le trou de N3-N4 (Décimaux, Division par un décimal, Priorités) prend 3 formes tirées à tour de rôle : programme de calcul (T1), « X pense à un nombre » (T2), égalité à trou (T3). Programmes : plus d'étape annulée par la suivante (« × 4 » puis « ÷ 4 »).
- Nouveaux modèles N4 tirés du manuel Nathan : diviseur commun (G11, ex. 72) et multiple commun autre que 0 (G12, ex. 73), sans les mots PGCD et PPCM ; frise et reste (G13, ex. 78-79) ; quotient donné « 612 ÷ 34 = 18, calcule 6,12 ÷ 0,34 » (DIV-G9, ex. 35 et 40) ; phrase à traduire, 3 opérations avec un décimal (PRI-G8, ex. 54 et 111) ; enchaînement de 4 opérations à l'endroit (DEC-G6, ex. 39 et 98). « Trois critères » : 9 triplets et 4 bornes (plus petit à 4 chiffres, plus grand à 3 chiffres, supérieur ou inférieur à un nombre).
- Après ajouts (30 séries) : N4, 2 questions répétées au lieu de 17 ; programme de calcul 5 % des questions au lieu de 15 % ; Division euclidienne N4 : 8 modèles, 15 fois chacun en 30 exercices.
- Suite complète : 178 tests, 0 échec.
