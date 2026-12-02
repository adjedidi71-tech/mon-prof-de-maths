# Lot 1 du référentiel N1-N9 — rapport (2 décembre 2026)

## Ce qui change
- Nouveau module `banque_n1_n6.py` : partie « Priorités opératoires », N1 à N6, 18 gabarits (3 par niveau), 4 questions par exercice.
- `app.py` : `generer_exercice()` appelle d'abord le module pour les parties migrées ; l'ancien générateur Priorités est retiré (il produisait 40 % de résultats négatifs en N3).
- `app.py` : l'affichage « un calcul à côté de sa case » (`_mc_calculs_en_ligne`) sert désormais à la distributivité et aux calculs de la banque N1-N6, pour l'exercice principal et l'exercice similaire.
- `app.py` : texte de « Je m'entraîne » → « Calculs composés et problèmes simples — niveaux 4 à 6 ».
- Guide V2 : nouveau § 13 (référentiel).

## Ce qui ne change pas
- Les quatre autres parties de N1 à N6 (jusqu'à leur lot) ; N7 à N9 ; les séries déjà enregistrées (relues telles quelles).
- La saisie, le score, *Ma progression* et le diagnostic utilisent les fonctions existantes des champs (`mathicap_saisie.py`), comme pour N7 à N9. Un exercice Priorités vaut désormais 4 réponses au lieu d'une.

## Vérifications
- `test_lot1_n1_n6_priorites_20261202.py` : 11 tests. Oracle indépendant (le texte affiché est recalculé), chaque gabarit tiré 1 000 fois, chaque étape de correction vérifiée, aucune somme partielle négative, virgule, signe « − », saisie commune, raccordement dans app.py.
- `audit_lot1_priorites.py` : 18 000 tirages, 0 anomalie (voir `RESULTATS.md`).
- Suite complète `test_*.py` : 81 tests réussis (dont les 11 nouveaux).

## Limites connues
- Pas encore d'historique anti-répétition entre séries pour N1-N6 (les énoncés varient beaucoup : 450 à 1 000 énoncés différents sur 1 000 tirages par gabarit).
- Pendant la transition, une série peut mélanger un exercice Priorités à 4 questions et des exercices des autres parties à l'ancien format.
