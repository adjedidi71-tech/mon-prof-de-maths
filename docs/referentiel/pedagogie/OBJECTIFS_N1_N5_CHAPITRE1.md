# Objectifs des niveaux N1 à N5 — Chapitre 1 Opérations

| Champ | Valeur |
|---|---|
| Statut | **Validé** : N1 par Amor les 7 et 16 décembre 2026 ; N2 à N5 et les 4 questions de la section 7 par Amor le 16 décembre 2026 · **en cours de mise en œuvre** (N1 fait ; lot N2 en cours) |
| Version | 1.3 |
| Date | 18 décembre 2026 (§ 9 ajouté) |
| Rôle | Fixe, pour chaque niveau de N1 à N5, l'objectif, les opérations, ce qui le rend plus difficile que le niveau précédent, et des exemples. Sert de cahier des charges aux prochains lots d'exercices. Ne contient aucun code. |
| Liens | [Référentiel N1 à N9](REFERENTIEL_N1_N9_CHAPITRE1.md) (règles communes, N6 à N9) · [Guide maître V2 § 11 à 13](../../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) · [CHANGELOG](../CHANGELOG.md) |

Ce document **précise** le référentiel N1 à N9 pour les niveaux 1 à 5. Il ne change ni N6, ni N7 à N9, ni les règles communes (4 questions par exercice, une question = une case, cases jumelles en division euclidienne, réponses numériques, conventions du § 11, aucun résultat négatif, pas de PGCD ni de PPCM nommés).

---

## 1. La règle de progression

Chaque niveau ajoute **une seule** difficulté nouvelle au niveau précédent. L'élève sait ainsi ce qu'il apprend à chaque marche.

| Niveau | Ce qui change par rapport au niveau précédent |
|---|---|
| N1 | Point de départ : une seule compétence, petits nombres, une étape. |
| N2 | **La même compétence, avec un piège** : plus grands nombres, zéros, longueurs différentes, cas inhabituels. |
| N3 | **Deux opérations différentes** à enchaîner, avec une priorité ou une parenthèse. |
| N4 | **Un calcul composé** : trois opérations avec des parenthèses, ou deux opérations avec des nombres nouveaux (diviseur décimal supérieur à 1, quotient décimal, dividende à 4 chiffres). |
| N5 | **Quatre ou cinq opérations**, avec des crochets ou deux paires de parenthèses. |

Cas particulier des **Priorités opératoires** : la priorité est la compétence elle-même, il faut donc au moins 2 opérations dès N1. Cette partie a **au moins une opération de plus** que les autres à chaque niveau : 2 en N1 et N2 (une parenthèse en N2), 3 en N3, 4 à 6 en N4 (deux groupes de calcul, ou 3 opérations avec des décimaux), 4 à 8 en N5 (crochets).

Cas particulier de la **Division euclidienne, multiples et diviseurs** : le nombre d'opérations ne veut rien dire. La difficulté monte par la taille des nombres (diviseur à 1 chiffre, puis à 2 chiffres, dividende à 3 puis 4 chiffres), puis par les notions (deux critères à la fois, puis diviseur commun et multiple commun).

## 2. Tableau d'ensemble N1 → N5

| Niveau | Objectif | Opérations par question | Nombres | Plus difficile que le niveau précédent parce que… | Exemples |
|---|---|---|---|---|---|
| **N1** *(validé)* | Maîtriser chaque opération seule | 1, ou 2 du même type (4,5 + 3,2 + 1,1). Priorités : 2 différentes | Entiers < 100 ; décimaux à 1 chiffre après la virgule ; un quotient peut en avoir 2 | — (point de départ) | 7,6 − 2,3 · 12,1 × 100 · 9,3 ÷ 3 · 25 par 3 : quotient, reste · 7 + 9 × 9 |
| **N2** *(validé)* | Réussir la même opération dans les cas pièges | Comme N1. Distributivité : calcul astucieux | Entiers < 1 000 ; décimaux à 2 chiffres ; dividende euclidien à 3 chiffres, diviseur jusqu'à 25 | Écritures différentes (12,5 + 3,75), zéros (15 − 6,58 ; 710 ÷ 7 = 101), résultat entier à écrire sans virgule (10,61 + 3,39 = 14), décimal × décimal, division par 0,25 | 15 − 6,58 · 5,1 × 1,5 · 2,4 × 0,1 · 3,2 ÷ 0,8 = 32 ÷ … · 710 par 7 · (3 + 2) × 3 · 99 × 7 |
| **N3** | Enchaîner deux opérations différentes | 2 différentes, avec priorité ou parenthèse. Priorités : 3 | Comme N2 | Il faut choisir **l'ordre** des calculs, et pas seulement savoir calculer | 11,8 + 8,1 × 5 · 6,4 ÷ 0,8 + 3 · 47 − 4 × (5 + 4) · 991 par 20 · 29,5 × 1,1 + 29,5 × 8,9 |
| **N4** | Mener un calcul composé court | 2 ou 3, avec parenthèses (grille validée le 2/12). Priorités : 4 à 6 | Décimaux à 2 chiffres ; diviseur décimal supérieur à 1 ; quotient décimal ; dividende à 4 chiffres | Une étape de plus, **ou** des nombres nouveaux (diviseur 1,2 ; quotient décimal) à garder sans erreur dans les calculs intermédiaires | 7 × (5,3 + 3,9) − (1,1 + 1,8) · (3,4 + 7,28) ÷ 1,2 · 3 685 par 15 · « Sachant que 46 × 23 = 1 058, alors 46 × 33 = 1 058 + … » |
| **N5** | Mener un calcul composé long | 4 ou 5, avec crochets ou deux paires de parenthèses. Priorités : 4 à 8 | Entiers et décimaux mélangés ; diviseur euclidien de 46 à 99 | Deux niveaux d'imbrication à organiser ; notions de diviseur commun et de multiple commun | 4 × [8,6 − (3,2 + 3,3)] + 8,4 · 5 × [7,5 ÷ 0,5 − 6] + 6 · plus petit multiple commun à 15 et 20 · 6 × (12 + 5) − 4 × (9 − 3) |

## 3. Objectifs par partie et par niveau

Chaque case doit avoir au moins 3 modèles. « (existe) » : un modèle de `main` y répond déjà.

### A. Addition, soustraction et multiplication de décimaux

| Niveau | Objectif | Exemples |
|---|---|---|
| N1 | Addition, soustraction, multiplication, × et ÷ par 10, 100, 1 000 : une compétence par exercice (existe) | 32,9 + 14,1 · 44,1 − 2,5 · 2,5 × 7 · 26 ÷ 100 |
| N2 | Mêmes compétences avec pièges : longueurs différentes, soustraction avec zéros, somme entière, décimal × décimal, × 0,1 et × 0,5 (existe en partie) | 4,1 + 7,07 · 15 − 6,58 · 5,1 × 1,5 · 0,7 ÷ 10 |
| N3 | Deux opérations différentes avec priorité ou parenthèse (existe) | (6,1 + 9,2) × 3 · 32,5 − 4,4 × 5 |
| N4 | Calcul composé : 3 ou 4 opérations avec parenthèses (existe) | (10,6 − 5,7) × 5 + 6,5 |
| N5 | Quatre ou cinq opérations, crochets (existe) | (5,1 + 4,7) × 4 − [6,9 − 1,4 × 2] |

### B. Division par un nombre décimal

| Niveau | Objectif | Exemples |
|---|---|---|
| N1 | Décimal ÷ entier, entier ÷ 2 ou 5, ÷ 0,1 et ÷ 0,5, quotients des tables (existe) | 9,3 ÷ 3 · 10 ÷ 0,1 |
| N2 | Diviser par un décimal dans les cas pièges : ÷ 0,25 ou ÷ 0,05, division équivalente à compléter, quotient plus grand que le nombre divisé (existe) | 0,25 ÷ 0,05 · 3,2 ÷ 0,8 = 32 ÷ … |
| N3 | Une division par un décimal suivie ou précédée d'une autre opération (existe) | (2,5 − 1,1) ÷ 0,2 |
| N4 | Diviseur supérieur à 1 ou quotient décimal, avec parenthèses ; ou deux divisions dans le même calcul (existe) | 37,5 ÷ (4,4 − 1,9) · 2,2 ÷ 0,2 + 2,8 ÷ 0,2 − 7 |
| N5 | Crochets, deux diviseurs différents (existe) | [1,2 ÷ 0,4 + 8] × 3 |

### C. Division euclidienne, multiples et diviseurs

| Niveau | Objectif | Exemples |
|---|---|---|
| N1 | Quatre compétences séparées : division euclidienne (diviseur 2 à 10), divisibilité (2, 3, 4, 5, 9, 10), multiples, diviseurs, avec des nombres < 100 (existe) | 58 par 8 · 66 = 3 × … · plus grand multiple de 5 plus petit que 58 |
| N2 | Les mêmes quatre compétences, avec pièges et nombres < 1 000 : zéro dans le quotient, quotient 0, diviseur 11 à 25 ; chiffre manquant dans un nombre à 3 chiffres ; multiples de 12, 15, 25 ; diviseurs d'un nombre à 3 chiffres (**à compléter** : seule la division existe en N2) | 710 par 7 · le chiffre ■ pour que 35■ soit divisible par 9 · plus petit multiple de 15 plus grand que 200 |
| N3 | Diviseur à 2 chiffres ; plus grand ou plus petit multiple d'un nombre à 2 chiffres (division puis multiplication) ; divisible par deux nombres à la fois (existe en partie) | 991 par 20 · plus grand multiple de 23 plus petit que 1 000 |
| N4 | Dividende à 4 chiffres ; retrouver le dividende ; plus petit nombre divisible par deux nombres à la fois au-dessus d'un seuil (existe) | 3 685 par 15 · dividende de diviseur 17, quotient 33, reste 5 |
| N5 | Diviseur de 46 à 99 ; plus grand diviseur commun, plus petit multiple commun, sans les mots PGCD et PPCM (décision d'Amor du 3/12) (existe) | 3 415 par 74 · plus petit multiple commun à 15 et 20 |

### D. Priorités opératoires

| Niveau | Objectif | Exemples |
|---|---|---|
| N1 | × ou ÷ avant + ou − : 2 opérations différentes, jamais 3 (existe) | 7 + 9 × 9 · 56 ÷ 8 + 14 |
| N2 | 2 opérations avec une parenthèse, ou une division avant une soustraction (piège) (existe, sauf un modèle à 3 opérations) | (3 + 2) × 3 · 19 − 12 ÷ 2 |
| N3 | 3 opérations : parenthèse et priorité ensemble (existe) | 47 − 4 × (5 + 4) · 10 ÷ 2 + 3 × 3 |
| N4 | 4 à 6 opérations, deux groupes de calcul (existe) ; ou 3 opérations avec des décimaux | 18 ÷ (4 + 2) + 2 × (2 + 6) − 5 |
| N5 | Crochets (existe) | 4 × [8 + 2 × (8 − 5)] |

### E. Distributivité simple (numérique seulement)

| Niveau | Objectif | Exemples |
|---|---|---|
| N1 | Pas de distributivité (décision d'Amor du 7/12) | — |
| N2 | Calcul astucieux avec des entiers : 99 ×, 101 ×, 999 ×, facteur commun qui donne 10 ou 100 (existe) | 28 × 99 + 28 · 23 × 15 + 23 × 5 |
| N3 | Même chose avec un décimal (existe) | 10,8 × 101 · 6,9 × 12 − 6,9 × 11 |
| N4 | « Sachant que… » et trois termes (existe) | Sachant que 28 × 11 = 308, alors 28 × 10 = 308 − … |
| N5 | Combiner : développer puis calculer, factoriser trois termes, deux produits à distribuer (**à revoir** : trois modèles actuels sont plus faciles que N3) | 6 × (12 + 5) − 4 × (9 − 3) · 1,4 × 3,1 + 1,4 × 2,2 + 1,4 × 4,7 |

## 4. Organisation des exercices et statistiques de maîtrise

| Niveaux | Un exercice = | Étiquette par question | Statistique possible |
|---|---|---|---|
| N1 *(validé)* | une seule compétence (10 compétences) | `competence` (existe) | maîtrise par compétence |
| N2 *(validé)* | une seule compétence (les 10 du N1 + Distributivité = 11) | `competence` | maîtrise par compétence, comparable N1 → N2 |
| N3 à N5 *(validé)* | une partie, questions mélangées entre ses opérations (règle du 5/12, inchangée) | partie et modèle (existent déjà) | réussite par partie |

Raison : en N1 et N2, une question teste une seule opération, donc une erreur dit quelle opération travailler. À partir de N3, une erreur sur 6 + 9 × 5 peut venir de la priorité ou de la multiplication : une statistique « par opération » serait trompeuse. On compte donc par partie.

## 5. Constat du code (`main`, commit 6a40ef1, 16/12/2026)

Conforme : N1 complet (10 compétences, 34 modèles). N2 à N5 : 25 modèles par niveau, tous tirés en partie mélangée, aucun résultat négatif (audit du lot 5).

Écarts avec les objectifs ci-dessus :

| N° | Écart | Exemple | Correction proposée |
|---|---|---|---|
| E1 | N2 est organisé par partie, pas par compétence | un exercice N2 de Décimaux mélange +, −, × et × 0,1 | Lot N2 : un exercice = une compétence |
| E2 | Divisibilité, multiples et diviseurs n'ont aucun modèle en N2 | N2 Division euclidienne = 5 modèles de division seulement | Ajouter 3 modèles par compétence |
| E3 | Un modèle de Priorités N2 a 3 opérations | 6 + 3 × 5 − 17 (`N2-PRI-G5`) | Le passer en N3 |
| E4 | Deux modèles de N3 refont le N1 avec un chiffre de plus | chiffre manquant pour 3 ou 9 (`N3-EUC-G2`, `G4`) | Les passer en N2 (divisibilité) |
| E5 | Trois modèles de Distributivité N5 sont plus faciles que N3 | 4,2 × (3,8 + 7,9) = 4,2 × … + 4,2 × 7,9 : il suffit de recopier 3,8 (`N5-DIS-G1` à `G3`) | Les passer en N2 ou les retirer ; ajouter des modèles « combiner » |
| E6 | Les anciens modèles N1 ne sont plus tirés nulle part | ancien N1 de `banque_n1_n6.py` | Reprendre en N2 ceux qui ont un piège, retirer les autres |

## 6. Plan de travail proposé

1. **Validation de ce document** par Amor : faite le 16 décembre 2026.
2. **Lot N2** : 11 compétences, au moins 3 modèles chacune (environ 20 repris de l'existant, environ 13 nouveaux) ; écarts E1 à E4 et E6. Tests, audit, test Streamlit, fusion avec accord.
3. **Lot N3 à N5** (petit) : écart E5 et contrôle de la règle « une difficulté de plus » sur chaque modèle.
4. **Statistique de maîtrise par compétence** (N1 et N2) et conseils : lot séparé, déjà prévu.

Les anciennes séries ne sont pas recalculées.

## 7. Décisions d'Amor du 16 décembre 2026

Les 4 questions posées ont reçu la réponse « oui » :

1. **N2 : une seule opération par exercice, comme en N1, avec plus de difficulté** (précision d'Amor). Un exercice N2 = une compétence, 4 questions de cette compétence.
2. N3 à N5 : exercices par partie, questions mélangées entre ses opérations (règle du 5/12 inchangée).
3. Priorités : toujours au moins une opération de plus que les autres parties.
4. Anciens modèles N1 et les 3 modèles faciles de Distributivité N5 : repris en N2 quand ils ont un piège, sinon retirés.

## 8. Décisions d'Amor du 17 décembre 2026 (test du N4)

1. **N1 à N3 gardent leurs compétences ; les nouveaux styles vont en N4 et N5.** Le N4 doit être nettement plus difficile ; « combien de multiples de 7 entre … et … » est trop facile pour le N4.
2. **Une question à trou par exercice de calcul**, avec un nombre d'opérations qui augmente : 1 en N1 (« … + 3,4 = 7,1 »), 2 en N2 (« … + 4,75 + 12,6 = 30 »), 3 en N3, 4 en N4. En N3 et N4, la question prend la forme d'un **programme de calcul à remonter** (manuel Nathan, ex. 90 p. 26), choix d'Amor. Pas de trou en Division euclidienne (le chiffre manquant y joue ce rôle) ni en Priorités N1.
3. **Nombre d'opérations hors trou** : 3 ou 4 en N4 ; 5 ou 6 en N5 (6 au plus, réserve acceptée). Cette règle ne concerne pas les questions à trou.
4. Programme officiel vérifié : en 5e, les opérations à trou se résolvent par l'opération inverse (une seule opération) ; les trous à plusieurs opérations s'appuient sur le manuel (ex. 71, 84 et 90).

## 9. Décisions d'Amor du 18 décembre 2026 (test N1-N4)

1. **Forme du trou en N3-N4** : trois formes tirées à tour de rôle (programme de calcul, « X pense à un nombre », égalité à trou), pour que le programme de calcul ne revienne pas à chaque exercice (option A).
2. **Nouveaux types au N4, tirés du manuel** : diviseur commun (ex. 72) et multiple commun autre que 0 (ex. 73), sans les mots PGCD et PPCM, qui restent hors programme ; frise et reste (ex. 78-79) ; quotient donné « 612 ÷ 34 = 18, calcule 6,12 ÷ 0,34 » (ex. 35 et 40). Validés (« 1, 2, 3 ok »).
3. **Phrase à traduire et enchaînement d'opérations** (ex. 54, 111, 39, 98) : à juger par Amor sur les exercices (« ont l'air simple »).
4. **« Divisible par 3, 4 et 5 »** : ne pas se limiter au plus grand nombre à trois chiffres (bornes variées).


## 10. Plan du N5 validé par Amor le 18 décembre 2026

1. **Exercice de calcul N5** : 2 calculs + 1 question à trou (5 opérations, 3 formes à tour de rôle comme au N4) + 1 question « erreur à corriger » ou « comparer ».
2. **Hors trou** : 5 ou 6 opérations par calcul, avec des crochets dans au moins une question de chaque exercice (Décimaux, Division par un décimal, Priorités).
3. **Distributivité** : les 3 modèles plus faciles que le N3 sont retirés (écart E5) ; développer deux produits, factoriser, décomposer (9,9 ; 10,1 ; 0,99).
4. **Division euclidienne** : diviseur commun de plus grands nombres (40 à 200), nombre divisible par trois nombres dont deux ont un diviseur commun (ex. 4, 6 et 9), avec des bornes variées (plus petit ou plus grand à N chiffres, supérieur à, inférieur à, compris entre), reste imposé par deux diviseurs, grande division. Toujours sans les mots PGCD et PPCM.
5. **N4** : « divisible à la fois par trois nombres » tire aussi, une fois sur deux, deux nombres liés (demande d'Amor : « fais parfois que x et y soient divisibles »).
6. **Reste imposé par deux diviseurs** (décision d'Amor du 18/12/2026 après test) : la version facile (« Le plus petit nombre plus grand que 2 qui, divisé par 3 et par 5, donne chaque fois un reste de 2 ») passe telle quelle au N4. Le N5 a sa version difficile : deux diviseurs à 2 chiffres qui ont un diviseur commun, nombres plus grands, 4 bornes tirées au hasard (plus petit à trois chiffres, plus grand à trois chiffres, inférieur à …, supérieur à …). Exemples : « Le plus petit nombre à trois chiffres qui, divisé par 12 et par 18, donne chaque fois un reste de 7 » (115) ; « Le plus grand nombre inférieur à 500 qui, divisé par 15 et par 20, donne chaque fois un reste de 4 » (484). Correction : on enlève le reste, on cherche le plus petit multiple commun, on divise la borne, puis « le nombre cherché est 36 × 3 + 7 = 115 », avec vérification.
