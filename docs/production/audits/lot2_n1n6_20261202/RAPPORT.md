# Lot 2 du référentiel N1-N9 — rapport (2 décembre 2026)

## Ce qui change
- `banque_n1_n6.py` : parties « Addition, soustraction et multiplication de nombres décimaux » (19 gabarits, dont 4 en N2) et « Division par un nombre décimal » (18 gabarits), N1 à N6, 4 questions par exercice.
  - N1 à N3 : calcul pur ; N4 et N5 : calculs composés ; N6 : problèmes simples (kits, courses et monnaie, randonnée ; ruban et bracelets, bouteilles de 0,75 L, prix au kilogramme).
  - Les décimaux sont tirés en centièmes entiers : aucun arrondi flottant dans les calculs.
  - Montants : « 15 € » si entier, sinon deux décimales (« 7,70 € »).
- Priorités N1 : le gabarit a × b + c × d ne tire plus quatre nombres identiques (« 4 × 4 + 4 × 4 »).
- `app.py` : anciens générateurs Décimaux et Division par un décimal retirés. Plus aucun exercice N1-N6 n'utilise la case unique `number_input` : toutes les saisies passent par `mathicap_saisie.py`.
- `mathicap_unites.py` : unité « bracelet / bracelets » ajoutée (avec test).

## Ce qui ne change pas
- Division euclidienne et Distributivité (lot 3), N7 à N9, séries enregistrées.

## Vérifications
- `test_lot2_decimaux_division_20261202.py` : 11 tests (oracle indépendant, 1 000 tirages par gabarit, étapes de correction, sommes partielles positives, montants, unités, saisie commune, raccordement).
- `test_lot4bis_saisie_affichage_20261202.py` : l'exemple d'unité inconnue passe de « bracelets » (désormais au dictionnaire) à « colliers », même vérification.
- `test_lot1_n1_n6_priorites_20261202.py` : un test adapté (il vérifiait que les Décimaux restaient à l'ancien format ; il vérifie maintenant la Division euclidienne).
- Suite complète `test_*.py` : 92 tests réussis.
- `audit_lot2.py` : 55 gabarits (Priorités compris), 1 000 tirages chacun, 0 anomalie (voir `RESULTATS.md`).

## Limites connues
- Quelques gabarits ont peu d'énoncés possibles (Division par 0,25 ou 0,05 en N2 : environ 60 ; entier ÷ 0,5 ou 0,1 en N1 : environ 100). Les répétitions restent rares sur 4 questions.
