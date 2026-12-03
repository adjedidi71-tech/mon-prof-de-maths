# Lot 3 du référentiel N1-N9 — rapport (3 décembre 2026)

## Références
- Programme de 5e (annexe 2 du cycle 4) : division euclidienne (automatisme), multiples et diviseurs, critères de divisibilité par 2, 5, 10, puis 3 et 9 ; distributivité simple.
- Manuel de 5e choisi par Amor (chapitre 1 « Opérations ») : distributivité avec des nombres seulement ; vocabulaire « multiple de », « divisible par », « diviseur de » ; diviseur commun et multiples communs (exercices 72c et 73).
- Cours et QCM de l'application, examinés avant le codage.

## Ce qui change
- `banque_n1_n6.py` : parties « Division euclidienne, multiples et diviseurs » (17 gabarits de calcul, dont 4 en N2 et 4 en N5, et 3 problèmes N6) et « Distributivité simple » (15 gabarits et 3 problèmes N6). 4 questions par exercice.
  - Division euclidienne : une question « Division euclidienne de n par d » a deux cases jumelles (quotient, reste), sur la ligne de son calcul.
  - N1 petites divisions et multiples des tables ; N2 pièges (dividende plus petit que le diviseur, égalité donnée dont le nombre ajouté n'est pas le reste, zéro au quotient, plus grand reste possible) ; N3 divisions par un nombre à deux chiffres, chiffre manquant pour la divisibilité par 9, plus grand multiple ; N4 retrouver le dividende, grandes divisions, plus petit nombre divisible par deux nombres ; N5 plus grand diviseur commun (nombres jusqu'à 150), plus petit multiple commun (nombres de 6 à 20), plus grand multiple plus petit qu'un nombre à 4 chiffres, division d'un nombre à 4 ou 5 chiffres (décision d'Amor du 3/12 : petits nombres au QCM, plus grands en N5) ; N6 melons en caisses, équipes d'un tournoi, lots de billes et de cartes.
  - Distributivité, avec des nombres seulement : N1 × 101, × 99, × 19 ou × 21 ; N2 factoriser (a × k + b × k, somme 10, 20 ou 100) ; N3 les mêmes méthodes avec des décimaux ; N4 calculer à l'aide d'un résultat donné (« 28 × 13, sachant que 28 × 12 = 336 ») ; N5 compléter une égalité ; N6 tasses et soucoupes, 19 stylos, sortie au cinéma.
- `mathicap_saisie.py` : `groupes_questions`, `statuts_questions` ; `bilan_champs` compte par question. Deux cases jumelles = une question, juste seulement si les deux sont justes. Une case vide donne « Réponse manquante » ; une saisie illisible bloque la vérification. La correction reste affichée case par case.
- `mathicap_tableau_bilan.py` et `mathicap_adaptatif.py` : le tableau de diagnostic et l'analyse comptent aussi la division comme une seule question.
- `app.py` :
  - Les anciens générateurs N1-N6 de la Division euclidienne et de la Distributivité sont retirés ; les cinq parties du chapitre 1 passent par `banque_n1_n6`.
  - Affichage des cases jumelles (calcul, quotient, reste sur une ligne), dans l'exercice principal et dans l'exercice similaire.
  - Score de l'exercice principal calculé par question.
- `mathicap_unites.py` : unités caisse, melon, bille.
- `mathicap_cours_qcm.py` : court rappel « diviseurs communs et multiples communs » dans le cours (30 et 42 ; 6 et 9).
- `mathicap_cours_qcm.py`, « À toi de jouer » (demande d'Amor du 3/12) : la case suit la règle commune de saisie (« z » → « Écris seulement un nombre, ou laisse la case vide. », sans vérification) ; une réponse fausse affiche un indice qui guide sans donner le résultat ; l'explication complète n'apparaît qu'après une bonne réponse.
- `mathicap_qcm_banque_plus.py` : 44 questions ajoutées au QCM « Division euclidienne » : 10 « Combien de diviseurs a… ? », 10 « … est-il divisible par … ? » (écartées des exercices à réponse numérique), 12 questions de vocabulaire du manuel (« On sait que 36 = 4 × 9. Quelle phrase est vraie ? ») et 12 questions de diviseur commun et de multiple commun avec de petits nombres.

## Ce qui ne change pas
- N7 à N9, les séries enregistrées (une ancienne division quotient/reste garde son ancien comptage : 2 cases = 2 points), la pondération du diagnostic.

## Vérifications
- `test_lot3_euclidienne_distributivite_20261203.py` : 26 tests (oracle indépendant pour chaque gabarit, 1 000 tirages ; égalités de correction ; nombres seulement en distributivité ; problèmes N6 recalculés depuis l'énoncé ; cases jumelles : score, case vide, saisie illisible, diagnostic, tableau ; QCM ; raccordement).
- Tests des lots 1 et 2 adaptés : ils vérifiaient que la Division euclidienne et la Distributivité restaient à l'ancien format.
- `audit_lot3.py` : 38 gabarits, 1 000 tirages chacun, 0 anomalie (voir `RESULTATS.md`).

## Limites connues
- Quelques gabarits ont peu d'énoncés possibles : plus grand reste possible (N2, 26), multiplier par 99 (N1, 39), plus grand multiple d’un nombre à deux chiffres (N3, 82), plus petit multiple commun (N5, 32). Les répétitions restent rares sur 4 questions.
