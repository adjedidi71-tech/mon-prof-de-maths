# N1 du chapitre 1 par compétence — rapport (7 décembre 2026)

Demande d'Amor après son test du N1 (7/12/2026) : suivre la maîtrise de chaque opération pour donner des conseils personnalisés.

## Décisions d'Amor appliquées
- En N1, un exercice = une seule compétence (les 4 questions). Cette règle remplace, pour le N1 seulement, le mélange des opérations décidé le 5/12.
- Au plus 2 opérations par question, du même type. Exception : Priorités, 2 opérations différentes au plus (7 + 2 × 5), jamais 3.
- Pas de Distributivité en N1 : elle commence en N2.
- « Décimal ÷ entier » et « rendre le diviseur entier » forment une seule compétence.

## Ce qui change
- Nouveau module `banque_n1_competences.py` : 10 compétences, 34 gabarits.
  - Décimaux : addition, soustraction, multiplication, × et ÷ par 10, 100, 1 000.
  - Division par un décimal : division avec des décimaux.
  - Division euclidienne : division euclidienne, divisibilité (2, 3, 4, 5, 9, 10), multiples, diviseurs.
  - Priorités : × et ÷ avant + et −.
- Chaque question porte son étiquette (`competence` dans chaque champ, `mathicap_competence` dans l'exercice). Elle servira au futur tableau de maîtrise (lot à part).
- Une série N1 tire des compétences toutes différentes. « Exercice similaire » garde la même compétence.
- Chaque correction N1 rappelle brièvement la méthode (aligner les virgules, rendre le diviseur entier, la virgule se déplace de 2 rangs…).
- Cours, leçon Décimaux : encadré « Multiplier ou diviser par 10, 100 ou 1 000 » (entiers et décimaux).
- Petits nombres : entiers < 100 (sauf 10, 100, 1 000), décimaux à 1 chiffre après la virgule, réponses positives à 2 décimales au plus, reste jamais nul, réponse jamais 0.
- Les anciens gabarits N1 de `banque_n1_n6.py` et de l'enrichissement ne sont plus tirés en N1 (code conservé). Leur place sera décidée avec la revue du N2.
- Les anciennes séries ne sont pas modifiées.

## Tests
- `test_n1_competences_20261207.py` : 1 000 tirages par gabarit, oracle indépendant, règles ci-dessus, séries sans doublon, raccordement à app.py.
- Suite complète : tous les tests passent.
- Résultats par gabarit : `RESULTATS.md` (0 écart). Aperçu : `APERCU.md`.

## Limites
- Divisibilité : peu d'énoncés différents pour les chiffres manquants (8 à 18 par gabarit). Les répétitions restent rares, car le 4e gabarit (compter les nombres divisibles) en a beaucoup.
