# Référentiel N1 à N9 — Chapitre 1 Opérations

| Champ | Valeur |
|---|---|
| Statut | **Validé** le 2 décembre 2026 (avec ses 5 points) · **en cours de mise en œuvre** (lots 1 et 2 faits, lots 3 à 5 à venir) |
| Version | 1.1 (25/12/2026 : § 1 bis, niveau 9 rééquilibré) |
| Date | 2 décembre 2026 |
| Origine | Document de travail Claude Docs « Référentiel N1 à N9 — Chapitre 1 Opérations » (https://claude.ai/artifact/FMxw9eyRZhUCTMBoizxwBL), copié ici le 3 décembre 2026 sans modification du contenu |
| Rôle | Contenu cible des exercices N1 à N6 du chapitre 1, et rôle de chaque niveau N1 à N9 ; sert de modèle aux chapitres suivants |
| Liens | [Structure pédagogique](STRUCTURE_PEDAGOGIQUE_REFERENCE.md) (module 3) · [Guide maître V2 § 13](../../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) (résumé et avancement) · [Règles de progression](../progression/REGLES_PROGRESSION_DIAGNOSTIC.md) |

> **Note de reprise (3/12/2026).** Le texte ci-dessous reprend le document validé. Les cases « Points à valider » de la section 5 sont restées non cochées dans le document d'origine, mais **les 5 points ont été validés par Amor le 2 décembre 2026** (voir le [CHANGELOG](../CHANGELOG.md)). **Ce fichier fait foi** (décision d'Amor du 3/12/2026) ; le document Claude Docs n'est plus qu'une archive de travail.

---

## 1. Règles communes (validées par Amor le 2 décembre 2026)

Chaque niveau a un seul rôle et un nombre fixe de questions. Ce document décrit le contenu cible. Il ne contient aucun code.

| Niveaux | Catégorie | Rôle | Questions par exercice |
| --- | --- | --- | --- |
| N1 à N3 | Mes automatismes | Calcul pur, sans énoncé rédigé | 4 |
| N4 et N5 | Je m'entraîne | Calculs composés (plusieurs opérations) | 4 |
| N6 | Je m'entraîne | Problèmes simples, pour préparer N7 | 4 |
| N7 | Je résous des problèmes | Problèmes à raisonnement (banque actuelle) | 4 |
| N8 et N9 | Je résous des problèmes | Problèmes à raisonnement (banque actuelle) | 5 |

Règles qui s'appliquent à tous les exercices de N1 à N6 :

- **Une question = une case à remplir.** Pas de sous-question. Exception validée le 2/12 : en division euclidienne, une question = 2 cases jumelles côte à côte (quotient, reste), comptées comme une seule question. Un exercice compte donc 4 divisions.
- **Les 4 questions portent sur la même partie.** La difficulté monte aussi de la question 1 à la question 4.
- **Une série mélange les parties** : chaque exercice porte sur une partie différente, comme aujourd'hui.
- **Au moins 3 gabarits par case** (partie × niveau), chacun avec un identifiant, pour éviter les répétitions d'une série à l'autre.
- **Réponses numériques uniquement**, saisies avec la règle commune `mathicap_saisie.py`.
- **Conventions du guide § 11** : virgule décimale ; « 15 € » mais « 7,70 € » ; espace des milliers (« 1 250 ») ; signe « − » ; accord après « 1 » ; aucun résultat négatif, même intermédiaire.
- **N7 à N9 ne changent pas.** *(Vrai pour les lots 1 à 5. Le N9 a été rééquilibré le 25/12/2026 : § 1 bis.)*

## 1 bis. Niveau 9 rééquilibré (validé par Amor le 25 décembre 2026)

- Le N9 compte 33 modèles. 15 se terminent par un choix ou un mélange d'offres, soit environ 2 problèmes par série de 5 (avant : 23 modèles sur 26, plus de 4 par série).
- Les autres portent sur des durées, des multiples et diviseurs communs, une ressource limitante, une quantité à retrouver, un budget ou un championnat.
- Multiples et diviseurs communs se trouvent par des listes courtes, sans les mots PGCD et PPCM (absents du programme de 5e).
- Au moins 4 modèles par famille, pour que les exercices ciblés gardent le même raisonnement. Exceptions : F8 (1 modèle) et F4 (aucun au N9).
- Le « Nouveau défi » contient toujours la consigne nouvelle ; la question 5 ne contient que la question. Aucune opération n'est dictée.
- Classement des familles : guide maître V2 § 12.

## 2. Grille de difficulté par niveau

La difficulté monte par le nombre d'étapes, puis par la taille et l'écriture des nombres, puis par le contexte.

| Niveau | Opérations par question | Nombres | Contexte | Exemple |
| --- | --- | --- | --- | --- |
| N1 | 1 | Entiers < 100 ; décimaux à 1 chiffre après la virgule | Aucun | 4,5 + 3,2 |
| N2 | 1 | Entiers < 1 000 ; décimaux à 2 chiffres ; cas pièges (retenue, zéro, longueurs différentes) | Aucun | 15,07 − 8,9 |
| N3 | 2, avec une priorité ou une parenthèse | Comme N1 et N2 | Aucun | 6 + 9 × 5 |
| N4 | 2 ou 3, avec parenthèses | Comme N2 | Aucun | 7 × (5,9 + 4,5) − 3,6 |
| N5 | 4 ou 5, avec crochets ou deux parenthèses | Entiers et décimaux mélangés | Aucun | 113 − [5 × (6 + 5) − 20 ÷ 5] |
| N6 | 1 ou 2 par question ; la question suivante peut reprendre le résultat précédent | Comme N2 | Un énoncé court, toutes les données écrites | Prix d'un kit, puis de 7 kits, puis monnaie rendue |
| N7 | Plusieurs, avec une méthode à choisir | Banque actuelle | Familles F1 à F8 | Banque actuelle |
| N8 et N9 | Plusieurs, avec comparaison et étapes cachées | Banque actuelle | Familles F1 à F8 (N9 : aussi F9) | Banque actuelle |

Ce qui distingue N6 de N7 : en N6, chaque question dit quoi calculer. Il n'y a ni choix de méthode, ni comparaison d'offres, ni donnée à retrouver.

## 3. Contenu par partie et par niveau

Chaque case prévoit au moins 3 gabarits. La mention « (existant) » signale un gabarit déjà présent dans l'appli, à reprendre et à corriger.

### A. Décimaux : addition, soustraction, multiplication

| Niveau | Compétence visée | Gabarits prévus | Exemple |
| --- | --- | --- | --- |
| N1 | Calculer avec des décimaux simples | a + b (existant) ; a − b avec a > b (existant, corrigé) ; décimal × entier à 1 chiffre | 7,6 − 2,3 |
| N2 | Gérer les écritures différentes | addition de longueurs différentes ; soustraction avec zéro ; décimal × décimal ; × 10, × 100, × 0,1 | 12,5 + 3,75 |
| N3 | Enchaîner 2 opérations | a + b × k (existant) ; (a + b) × k (existant) ; a × b − c | (14,1 + 15,5) × 5 |
| N4 | Calcul composé court | n × (a + b) − (c + d) (existant) ; (a − b) × n + c ; a × b + c × d | 7 × (5,9 + 4,5) − (2,6 + 2,1) |
| N5 | Calcul composé long | n × (a + b) − m × c + e (existant) ; n × (a + b) − m × (c + d) + e (existant) ; avec crochets | 7 × (5,9 + 4,5) − 3 × 2,6 + 4,2 |
| N6 | Problème simple | kits en euros (existant, montants corrigés) ; courses et monnaie rendue ; longueurs ou masses à additionner | Prix d'un kit, de 7 kits, après réduction, monnaie rendue |

### B. Division euclidienne, multiples et diviseurs

| Niveau | Compétence visée | Gabarits prévus | Exemple |
| --- | --- | --- | --- |
| N1 | Quotient et reste | divisions, diviseur 2 à 9 (existant) ; retrouver le dividende (7 × 8 + 3) ; compléter 56 = 7 × … | 47 divisé par 6 : quotient, reste |
| N2 | Diviseur à 2 chiffres, multiples | divisions, diviseur 11 à 25 ; plus petit multiple de k supérieur à n ; reste d'une division (0 = multiple) | Plus petit multiple de 7 supérieur à 50 |
| N3 | Diviseurs | nombre de diviseurs d'un entier ≤ 60 ; plus grand multiple de k inférieur à n ; reste par 2, 5 ou 10 d'un grand nombre | Combien de diviseurs a 24 ? |
| N4 | Divisions plus longues | dividende à 3 ou 4 chiffres ; retrouver le reste à partir de l'égalité ; nombre de multiples de k entre deux nombres | Combien de multiples de 7 entre 100 et 200 ? |
| N5 | Multiples et diviseurs communs | plus petit multiple commun de deux nombres ≤ 100 ; plus grand diviseur commun ; quotient d'un quotient | Plus petit multiple commun de 6 et 8 |
| N6 | Problème simple | trousses ou lots complets (existant, simplifié) ; nombre de cars à réserver (arrondi au-dessus) ; deux événements qui se répètent | Combien de cars de 50 places pour 183 élèves ? |

Règle des cases jumelles (validée par Amor le 2 décembre 2026) :

- La question est juste seulement si le quotient et le reste sont justes tous les deux.
- La correction indique, case par case, laquelle est fausse.
- Une case vide rend la question non réussie (« Réponse manquante »).
- Une case illisible (« d ») bloque la vérification, comme partout ailleurs.
- Le diagnostic porte sur la division entière, pas sur le quotient ou le reste séparément.

### C. Division par un nombre décimal

| Niveau | Compétence visée | Gabarits prévus | Exemple |
| --- | --- | --- | --- |
| N1 | Prérequis de la division | ÷ 10 et ÷ 100 ; décimal ÷ entier à 1 chiffre ; entier ÷ 0,5 ou ÷ 0,1 | 12,6 ÷ 3 |
| N2 | Diviser par un décimal | décimal ÷ 0,2 à 0,9 (existant, corrigé) ; ÷ 0,25 ou ÷ 0,05 ; division équivalente (4,8 ÷ 0,6 = 48 ÷ …) | 2,4 ÷ 0,6 |
| N3 | Enchaîner 2 opérations | a ÷ d + b (existant) ; (a + b) ÷ d ; a ÷ d × k | 5,2 ÷ 0,4 + 7 |
| N4 | Calcul composé court | deux divisions puis − un entier (existant) ; diviseur supérieur à 1 (1,5 ; 2,4) ; quotient décimal | 7,2 ÷ 1,5 |
| N5 | Calcul composé long | (a + b) ÷ d + k × (c ÷ d') − r (existant) ; mélange × et ÷ avec crochets ; deux diviseurs différents | (16,8 + 9,6) ÷ 0,8 + 4 × (4,8 ÷ 0,4) − 6 |
| N6 | Problème simple | ruban et bracelets (existant) ; bouteilles de 0,75 L ; prix au kilogramme | Combien de bouteilles de 0,75 L avec 12 L ? |

### D. Priorités opératoires

| Niveau | Compétence visée | Gabarits prévus | Exemple |
| --- | --- | --- | --- |
| N1 | La multiplication avant l'addition | a + b × c (existant) ; a − b × c, résultat positif ; a × b + c × d | 6 + 9 × 5 |
| N2 | Parenthèses et division | (a + b) × c (existant) ; a × (b − c) ; a + b ÷ c, division exacte | (6 + 6) × 5 |
| N3 | Mélanger priorité et parenthèse | a − b × (c + d) (existant, sans résultat négatif) ; (a + b) × (c − d) ; a ÷ b + c × d | 50 − 4 × (3 + 2) |
| N4 | Calcul composé court | a − b × (c + d) + c × d (existant) ; avec une division (existant) ; avec des décimaux simples | 96 − 6 × (6 + 5) + 6 × 5 |
| N5 | Crochets | a − [b × (c + d) − e ÷ f] + g × (h + i) (existant) ; deux niveaux de parenthèses ; avec décimaux | 113 − [5 × (6 + 5) − 20 ÷ 5] + 5 × (4 + 4) |
| N6 | Problème simple | sortie scolaire : billets et transport (existant, non utilisé aujourd'hui) ; budget restant ; achat par lots | Billets, transport, dépense totale, argent restant |

### E. Distributivité simple

| Niveau | Compétence visée | Gabarits prévus | Exemple |
| --- | --- | --- | --- |
| N1 | Développer avec des entiers | k × (a + b) (existant) ; (a + b) × k ; k × (a − b) | 5 × (6 + 9) |
| N2 | Calcul astucieux | 99 × k = 100 × k − k ; 102 × k ; 25 × 12 = 25 × 4 × 3 | 99 × 7 |
| N3 | Factoriser pour calculer | 17 × 6 + 17 × 4 ; 23 × 8 − 23 × 3 ; avec un décimal (2,5 × 7 + 2,5 × 3) | 17 × 6 + 17 × 4 |
| N4 | Développer avec des décimaux | k × (a ± b) décimaux (existant) ; 4,8 × 101 ; 3,7 × 99 + 3,7 | 7 × (10,9 − 2,6) |
| N5 | Combiner | k × (a + b) − m × (c − d) ; factorisation à trois termes ; décimaux et calcul astucieux | 6 × (12 + 5) − 4 × (9 − 3) |
| N6 | Problème simple | lots d'objets (existant) ; erreur de Lila (existant) ; remise par article et budget restant (existant, simplifié) | Lila écrit 9 × 3 + 4 : quel résultat ? quel prix correct ? |

Un point pédagogique reste ouvert : seule la réponse finale est vérifiée. En distributivité, l'élève peut donc calculer sans utiliser la méthode. Le calcul astucieux (99 × 7) rend la méthode plus utile que le calcul direct.

## 4. Travaux à prévoir, par lot

Aujourd'hui, N1 à N6 comptent 34 gabarits. Le référentiel en prévoit au moins 90 (5 parties × 6 niveaux × 3). Chaque lot suit la règle habituelle : tests, audit, test Streamlit, puis fusion seulement avec l'accord d'Amor.

1. **Lot 1 — Structure, avec une partie pilote (Priorités).** N1 à N6 passent dans un module à part, comme `banque_priorites.py`, avec un identifiant par gabarit. Chaque exercice a 4 questions (cases jumelles comprises). La saisie passe par `mathicap_saisie.py`. Le score et *Ma progression* sont adaptés ; les anciennes séries ne sont pas recalculées.
2. **Lot 2 — Décimaux et Division par un décimal.** Corrige la virgule et les résultats négatifs, puis ajoute les gabarits manquants.
3. **Lot 3 — Division euclidienne et Distributivité.** Ajoute les multiples et les diviseurs, le calcul astucieux et la factorisation.
4. **Lot 4 — N6 pour les 5 parties.** Regroupe les problèmes déjà présents en N4 et N5, et en ajoute pour arriver à 3 gabarits par partie.
5. **Lot 5 — Audit complet et mise à jour du guide V2.** Au moins 1 000 tirages par gabarit : aucun négatif, aucun point décimal, aucun doublon, progression vérifiée.

Problèmes existants à déplacer vers N6 : les kits (Décimaux N4), les trousses, jetons et caisses (Division euclidienne N4 à N6), le ruban (Division par un décimal N5), les lots et le budget (Distributivité N4 à N6).

## 5. Points à valider

Ma recommandation est indiquée pour chaque point. *(Les 5 points ont été validés par Amor le 2 décembre 2026 — voir la note de reprise en tête.)*

- [ ] **Réponses numériques seulement.** Une question oui/non (« 84 est-il un multiple de 7 ? ») demanderait un nouveau type de réponse. Recommandation : rester en numérique (« Quel est le reste ? »).
- [ ] **Programme de 5e.** Le parcours visé est la 5e (HANDOFF). Je n'ai pas encore vérifié les multiples communs et le plus grand diviseur commun (B, N5) dans le programme 2026-2027. Recommandation : le vérifier avant le lot 3, et retirer ce qui n'y figure pas.
- [ ] **Exemples et gabarits de la partie 3.** Recommandation : les relire et en retirer ou en ajouter avant le lot 1.
- [ ] **Ordre des lots.** Recommandation : commencer par la partie Priorités, car elle contient le défaut le plus fréquent (40 % de résultats négatifs en N3).
- [ ] **Texte de « Je m'entraîne ».** Recommandation : « Calculs composés et problèmes simples — niveaux 4 à 6 ».
