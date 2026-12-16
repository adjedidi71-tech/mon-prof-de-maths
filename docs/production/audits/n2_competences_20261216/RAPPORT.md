# Audit — N2 par compétence (16 décembre 2026)

## Décision appliquée

Amor, 16/12/2026 : « En N2, une seule opération par exercice, comme en N1, avec plus de difficulté » et « oui » aux 4 questions du document `docs/referentiel/pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md` (PR #16).

## Contenu

- `banque_n2_competences.py` : 11 compétences, 41 modèles (25 nouveaux, 16 repris).
- `banque_n1_n6.generer(partie, 2)` tire une compétence de la partie ; `app.py` : série N2 sans compétence en double, exercice similaire de même compétence.
- Reclassement (écarts E3 et E4) : `N2-PRI-G5` → `N3-PRI-G6` ; `N3-EUC-G2` et `N3-EUC-G4` → compétence N2-DVB.
- Non traité dans ce lot : écart E5 (Distributivité N5), prévu au lot N3-N5.

## Contrôles (test_n2_competences_20261216.py)

- 1 000 tirages par modèle : réponse recalculée depuis le texte affiché (oracle indépendant), réponse positive, au plus 2 décimales, reste jamais nul, nombres de l'énoncé < 1 000, écriture française (virgule, espace des milliers, signe −).
- Opérations : au plus 2, du même type ; Priorités : exactement 2, avec parenthèse ou division.
- Correction : explication en tête et chaîne de calcul qui retombe sur la réponse.
- Pièges présents : longueurs différentes, somme entière, résultat < 1, zéro dans le quotient, multiple strict.
- Exercices : 4 questions d'une seule compétence, étiquetées, sans doublon ; séries sans compétence en double ; les 11 compétences tirées.

## Résultat

Suite complète : 156 tests, 0 échec (`python -m unittest discover -p "test_*.py"`). Deux anciens tests adaptés au reclassement validé (`test_enrichissement_n1n6_20261205.py`, `test_lot2_decimaux_division_20261202.py`).

Reste à faire : test Streamlit d'Amor, puis fusion avec son accord.

## Retour du test Streamlit d'Amor (16/12/2026, soir)

1. « Le plus petit (ou plus grand) multiple de k qui a trois chiffres » : la correction part maintenant de la division euclidienne de 100 (ou de 999), comme pour « plus grand que 651 » (méthode proposée par Amor) : « 100 = 7 × 14 + 2, donc 100 n'est pas un multiple de 7. Le multiple suivant est 7 × 15 = 105. »
2. Tirage déséquilibré : sur des milliers de séries, la répartition était déjà égale, mais à court terme le hasard créait de gros écarts (sur 4 séries de 3, en moyenne 3 compétences sur 11 jamais vues ; sur 10 séries, jusqu'à 9 apparitions d'écart entre deux compétences). Correction : tirage en rotation (`banque_n1_n6.piocher`), gardé dans la session de l'élève (`_mc_sac_tirage` dans app.py), pour N1 et N2 : toutes les compétences sortent avant qu'une revienne, et les modèles d'une compétence sortent à tour de rôle. Après : 0 compétence oubliée sur 4 séries de 3 ; écart de 1 au plus sur 10 séries.

Suite complète : 159 tests, 0 échec.
