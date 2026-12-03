# Lot 3 du référentiel N1-N9 — rapport (3 décembre 2026)

## Références
- Programme de 5e (annexe 2 du cycle 4) : division euclidienne (automatisme), multiples et diviseurs, critères de divisibilité par 2, 5, 10, puis 3 et 9 ; distributivité simple.
- Manuel de 5e choisi par Amor (chapitre 1 « Opérations ») : distributivité avec des nombres seulement ; diviseurs communs et multiples communs posés en « Je m'entraîne ».
- Cours et QCM de l'application, examinés avant le codage.

## Ce qui change
- `banque_n1_n6.py` : parties « Division euclidienne, multiples et diviseurs » (16 gabarits de calcul, dont 4 en N2, et 3 problèmes N6) et « Distributivité simple » (15 gabarits et 3 problèmes N6). 4 questions par exercice.
  - Division euclidienne : une question « Division euclidienne de n par d » a deux cases jumelles (quotient, reste), sur la ligne de son calcul.
  - N1 petites divisions et multiples des tables ; N2 pièges (dividende plus petit que le diviseur, égalité donnée dont le nombre ajouté n'est pas le reste, zéro au quotient, plus grand reste possible) ; N3 divisions par un nombre à deux chiffres, chiffre manquant pour la divisibilité par 9, plus grand multiple ; N4 retrouver le dividende, grandes divisions, plus petit nombre divisible par deux nombres ; N5 plus grand diviseur commun, plus petit multiple commun, seul multiple commun dans un intervalle (petits nombres, sans les mots PGCD et PPCM) ; N6 melons en caisses, équipes d'un tournoi, lots de billes et de cartes.
  - Distributivité, avec des nombres seulement : N1 × 101, × 99, × 19 ou × 21 ; N2 factoriser (a × k + b × k, somme 10, 20 ou 100) ; N3 les mêmes méthodes avec des décimaux ; N4 calculer à l'aide d'un résultat donné (« 28 × 13, sachant que 28 × 12 = 336 ») ; N5 compléter une égalité ; N6 tasses et soucoupes, 19 stylos, sortie au cinéma.
- `mathicap_saisie.py` : `groupes_questions`, `statuts_questions` ; `bilan_champs` compte par question. Deux cases jumelles = une question, juste seulement si les deux sont justes. Une case vide donne « Réponse manquante » ; une saisie illisible bloque la vérification. La correction reste affichée case par case.
- `mathicap_tableau_bilan.py` et `mathicap_adaptatif.py` : le tableau de diagnostic et l'analyse comptent aussi la division comme une seule question.
- `app.py` :
  - Les anciens générateurs N1-N6 de la Division euclidienne et de la Distributivité sont retirés ; les cinq parties du chapitre 1 passent par `banque_n1_n6`.
  - Affichage des cases jumelles (calcul, quotient, reste sur une ligne), dans l'exercice principal et dans l'exercice similaire.
  - Score de l'exercice principal calculé par question.
- `mathicap_unites.py` : unités caisse, melon, bille.
- `mathicap_qcm_banque_plus.py` : 20 questions ajoutées au QCM « Division euclidienne » (10 « Combien de diviseurs a… ? », 10 « … est-il divisible par … ? »), écartées des exercices à réponse numérique.

## Ce qui ne change pas
- N7 à N9, les séries enregistrées (une ancienne division quotient/reste garde son ancien comptage : 2 cases = 2 points), le cours, la pondération du diagnostic.

## Vérifications
- `test_lot3_euclidienne_distributivite_20261203.py` : 23 tests (oracle indépendant pour chaque gabarit, 1 000 tirages ; égalités de correction ; nombres seulement en distributivité ; problèmes N6 recalculés depuis l'énoncé ; cases jumelles : score, case vide, saisie illisible, diagnostic, tableau ; QCM ; raccordement).
- Tests des lots 1 et 2 adaptés : ils vérifiaient que la Division euclidienne et la Distributivité restaient à l'ancien format.
- `audit_lot3.py` : 37 gabarits, 1 000 tirages chacun, 0 anomalie (voir `RESULTATS.md`).

## Point en attente
- N5 de la Division euclidienne (diviseurs et multiples communs) : ces notions ne sont pas expliquées dans le cours de l'application. Amor choisit entre ajouter un court exemple au cours ou retirer ces questions de N5.

## Limites connues
- Quelques gabarits ont peu d'énoncés possibles : plus grand reste possible (N2, 26), multiplier par 99 (N1, 39), plus petit multiple commun (N5, 42). Les répétitions restent rares sur 4 questions.
