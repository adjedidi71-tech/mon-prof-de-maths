# MathiCap – Règles de progression, diagnostic autonome et conseils pédagogiques

| Champ | Valeur |
|---|---|
| Statut | **Mixte** : contient des règles **validées**, des règles **à confirmer** et des **constats de code**. Chaque règle porte son statut dans le texte (« Règle validée », « Point à confirmer », « Le code actuel… »). |
| Version | 1.2 (25/12/2026 : § 12, règles N6-N9 en vigueur ; relance des ciblés au N9) |
| Date | 3 décembre 2026 (« État des décisions et du code examiné au 3 décembre 2026 ») |
| Origine | Document d'Amor, transmis dans le projet le 3 décembre 2026 avec la consigne « prends note, ne change rien ». Copié ici **sans modification du texte**. |
| Rôle | Fait autorité pour : « Ma progression », « Exercices travaillés », « Réussite autonome », diagnostic, conseil de passage, difficultés répétées, entraînement ciblé, suppression de séries |
| Liens | [Structure pédagogique](../pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md) (module 3) · [Référentiel N1 à N9](../pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md) · [Points ouverts](../POINTS_OUVERTS.md) · [Feuille de route, étape 3](../FEUILLE_DE_ROUTE.md) |

> **Lecture.** Un comportement décrit comme « constaté dans le code » n'est **pas** une règle validée. Les écarts de la section 8 restent à corriger selon le plan validé par Amor ; aucun code n'a été modifié lors de l'intégration de ce document.

---

**Document de référence à transmettre à Claude**
**État des décisions et du code examiné au 3 décembre 2026**

## 1. Terminologie exacte

Les intitulés utilisés dans MathiCap sont :

- **Ma progression** : rubrique du profil.
- **Exercices travaillés** : premier indicateur.
- **Réussite autonome** : deuxième indicateur.
- **Mon conseil pour progresser** : conseil personnalisé.
- **Mon bilan de compétences** : tableau détaillé présent dans « Mes séries ».

Il ne faut donc pas employer « Mes exercices travaillés » ou « Ma réussite autonome ». Les intitulés exacts sont « Exercices travaillés » et « Réussite autonome ».

## 2. Principe fondamental : deux indicateurs différents

Les deux indicateurs doivent rester séparés.

- **Exercices travaillés** mesure l'activité : l'élève a commencé à répondre à un exercice.
- **Réussite autonome** mesure une réussite vérifiée : l'élève a répondu correctement lors de sa première vérification complète, sans avoir consulté la correction auparavant.

Un exercice peut donc être compté dans « Exercices travaillés » sans être compté dans « Réussite autonome ».

Les deux indicateurs utilisent les mêmes filtres :
- chapitre ;
- niveau précis de 1 à 9, ou « Tous les niveaux ».

Le diagnostic et les conseils doivent être établis séparément par chapitre et par niveau. Il ne faut jamais mélanger les résultats de plusieurs niveaux pour décider d'un passage au niveau supérieur.

Le passage reste un **conseil**, jamais une montée automatique de niveau. L'élève reste libre de continuer à s'entraîner au même niveau.

## 3. Indicateur « Exercices travaillés »

### 3.1. Règle de comptabilisation

Un exercice est considéré comme travaillé dès qu'au moins une réponse a été saisie et enregistrée.

Il n'est pas nécessaire :
- d'avoir rempli toutes les cases ;
- d'avoir terminé toutes les questions ;
- d'avoir donné une réponse correcte ;
- d'avoir cliqué sur « Vérifier ».

### 3.2. Calcul

**Numérateur :** nombre d'exercices enregistrés dans lesquels au moins une réponse non vide a été saisie.

**Dénominateur :** nombre total d'exercices présents dans les séries enregistrées de l'élève, pour le chapitre et le niveau sélectionnés.

Le pourcentage affiché est :

`Exercices avec au moins une réponse / Exercices présents dans les séries enregistrées × 100`

Le dénominateur ne représente donc pas le nombre de modèles disponibles dans toute la banque MathiCap. Il correspond aux exercices présents dans les séries enregistrées de l'élève.

Chaque occurrence d'un exercice dans une série est comptée. Le code actuel ne déduplique pas les exercices identiques provenant de plusieurs séries.

### 3.3. Cas particuliers

- Exercice comportant plusieurs champs : une seule case renseignée suffit.
- Réponse partielle : elle compte.
- Réponse fausse : elle compte.
- Texte non vide mais invalide dans une case numérique : il compte comme activité.
- Choix A ou B dans une case de type choix : il compte comme réponse saisie.
- Case vide ou choix par défaut « Choisir... » : ne compte pas.

**Exemple :** un problème comporte cinq cases. L'élève n'en remplit qu'une seule. L'exercice compte déjà comme travaillé. Cela ne signifie pas que le problème est terminé ou réussi.

Cet indicateur ne doit jamais être présenté comme un taux de réussite ou de maîtrise.

La suppression d'une série doit faire disparaître les exercices de cette série des statistiques d'activité.

## 4. Indicateur « Réussite autonome »

### 4.1. Définition

La réussite autonome mesure les réponses correctes obtenues lors de la **première vérification complète, sans consultation préalable de la correction**.

Ce n'est pas le nombre d'exercices ouverts, ni le nombre de séries terminées, ni le meilleur résultat obtenu après plusieurs essais.

### 4.2. Conditions pour compter une réussite autonome

Il faut :
1. que l'élève n'ait pas consulté la correction avant sa première vérification ;
2. que les champs automatiquement évaluables soient renseignés ;
3. que les saisies soient valides ;
4. que la vérification soit complète et enregistrée.

Les premières réponses évaluées doivent être conservées. Une réponse donnée plus tard ne doit pas remplacer rétroactivement le premier résultat.

### 4.3. Éléments exclus

Ne contribuent pas au score autonome :
- un exercice dont la correction a été consultée avant la vérification ;
- une vérification incomplète ;
- une réponse manquante ;
- une saisie invalide dans un champ qui attend un nombre ;
- une réponse rédigée librement, car elle n'est pas corrigée automatiquement.

Une lettre dans une case numérique est donc une saisie non vide pour « Exercices travaillés », mais une réponse invalide pour la vérification autonome.

À l'inverse, une lettre A ou B dans une case de choix est une réponse normale, qui peut être évaluée.

### 4.4. Première action et immuabilité : point à vérifier

Le code actuel enregistre un premier événement pédagogique immuable par exercice.

- Si l'élève consulte d'abord la correction, l'exercice est exclu du score autonome.
- Une vérification partielle est enregistrée, mais n'entre pas dans le score autonome.
- Une réponse ultérieure ne remplace pas le premier événement.

**Point à confirmer :** la règle pédagogique formulée était celle de la première vérification complète sans correction préalable. Le code actuel verrouille le premier événement. Si l'élève fait d'abord une vérification incomplète, puis complète toutes les cases et vérifie à nouveau, le premier événement incomplet ne sera pas remplacé.

Claude doit vérifier si ce comportement correspond bien à la règle voulue. Il ne doit pas le modifier sans décision.

### 4.5. Questions composées de plusieurs champs

Plusieurs champs de réponse peuvent appartenir à une même question pédagogique.

Dans ce cas, la question est considérée comme réussie uniquement si **tous ses champs évaluables sont corrects**.

Exemple : une question demande deux résultats dans deux cases. Si le premier est juste et le second faux, la question entière est comptée comme incorrecte dans l'analyse pédagogique.

Le regroupement doit s'appuyer sur les métadonnées explicites du champ (`question`). Il ne faut pas inventer une correspondance à partir du seul ordre ou du libellé des cases.

### 4.6. Réponses rédigées

Les réponses de type `texte_libre` ne sont pas notées automatiquement et ne doivent pas entrer dans le numérateur ou le dénominateur de la réussite autonome.

Elles peuvent toutefois être nécessaires pour apprécier la qualité du raisonnement ou de la rédaction d'un problème.

Le score automatique ne doit donc pas être présenté comme une preuve absolue de maîtrise lorsque des réponses rédigées restent à examiner.

Le code actuel peut afficher un passage envisageable « sous réserve » de vérifier ces réponses rédigées. Il faut préserver cette distinction entre résultat automatiquement mesuré et maîtrise complète.

### 4.7. Calcul affiché

L'indicateur affiche le nombre de questions pédagogiques réussies sur le nombre de questions pédagogiques automatiquement évaluables, puis le pourcentage correspondant.

Il faut compter les **questions évaluées**, pas les séries.

Les anciennes tentatives qui ne disposent pas d'un événement fiable de première vérification ne doivent pas être reconstituées à partir des réponses actuellement sauvegardées. Une réponse actuelle ne permet pas de savoir si l'élève avait consulté la correction auparavant.

## 5. Règles validées pour le diagnostic et la progression

### 5.1. Analyse séparée par chapitre et par niveau

Le diagnostic est établi séparément pour chaque chapitre et chaque niveau.

Il ne faut pas mélanger, par exemple, les résultats du niveau 6 avec ceux du niveau 7 pour calculer un conseil de passage.

Le nombre de séries n'est pas un critère fiable. La décision validée a remplacé l'ancien critère « trois séries » par le nombre de questions autonomes évaluées.

### 5.2. Volume minimal de données

**Règle validée :**
- moins de 20 questions autonomes évaluées : échantillon insuffisant, pas de conclusion sur le niveau ;
- à partir de 20 questions autonomes : le diagnostic peut commencer.

Le seuil de 20 questions est un minimum pour pouvoir analyser les résultats, pas une garantie automatique de passage.

### 5.3. Seuil de réussite

**Règle validée :** le seuil de réussite retenu pour envisager le niveau supérieur est de **80 %**.

Atteindre 80 % ne déclenche pas une montée automatique de niveau. L'application formule un conseil ; l'élève reste libre de continuer à s'entraîner au même niveau.

### 5.4. Pondération et prise en compte des résultats récents

**Règle validée :**
- fenêtre de calcul limitée à 80 questions au maximum ;
- les 20 premières questions ont un coefficient de 1 ;
- le coefficient augmente progressivement jusqu'à 2 au fil des questions de la fenêtre ;
- au-delà de 80 questions, le calcul utilise une fenêtre glissante de 80 questions ;
- l'historique complet doit être conservé : seule la fenêtre utilisée pour le calcul évolue.

Le but est de ne pas laisser les toutes premières difficultés pénaliser indéfiniment l'élève, tout en conservant la trace de son parcours.

**Formule exacte à confirmer :** une progression linéaire du coefficient a été évoquée, mais la formule mathématique précise n'a pas été explicitement validée. Claude ne doit pas choisir seul une formule définitive. Il doit comparer la règle validée avec le stockage actuel et présenter la formule qu'il propose.

**Décision du 24/12/2026 (Amor) : pondération abandonnée en N1-N5.** Le Défi de passage répond mieux au même besoin : un élève qui progresse passe avec 8/10 au Défi, sans attendre que ses erreurs anciennes pèsent moins. La pondération aurait peu servi (5 à 6 exercices suffisent déjà pour le niveau suivant par les séries) et corrigé trop peu (ex. 8/20 puis 18/20 : 65 % sans pondération, environ 70 % avec, seuil 80 %). Elle est aussi difficile à expliquer à un élève. Aucun code n'est changé. Si le taux de *Ma progression* gêne un jour, une règle simple sera préférée (ex. « tes 20 dernières questions : 90 % »). **N6-N9 : question ouverte**, à trancher avec leur diagnostic (pas de Défi à ces niveaux), de préférence avec la même règle simple plutôt que des coefficients. *Tranché le 24/12/2026 (nuit) : conseil sur les derniers problèmes, sans coefficients ; 5 en N6 et 4 en N7-N9 depuis le 25/12/2026 (§ 12).*

### 5.5. Niveaux 7 à 9 : les problèmes doivent être traités comme des blocs

Les niveaux 7 à 9 sont des problèmes composés de plusieurs questions.

Les décisions et préférences exprimées :
- un problème partiellement répondu ne doit pas être assimilé à un problème entièrement traité ;
- l'utilisateur a indiqué préférer que toutes les questions d'un problème soient traitées, plutôt qu'un seuil partiel de 50 % ;
- le seuil de réussite de 80 % doit être calculé sur la somme des questions des problèmes retenus.

**Nombre minimal de problèmes : point non définitivement tranché.** Un minimum de cinq problèmes, voire davantage, a été évoqué. Six problèmes ont été proposés ensuite et sont utilisés dans le code actuel, mais la validation finale explicite du chiffre six n'a pas été retrouvée. Ne pas présenter six comme une décision définitivement validée.

Repères de structure de la banque actuellement validés :
- niveau 7 : 4 questions par problème ;
- niveaux 8 et 9 : 5 questions par problème.

À titre de conséquence, six problèmes complets représentent 24 questions au niveau 7 et 30 questions aux niveaux 8 et 9. Ce calcul ne transforme pas le seuil de six problèmes en décision validée.

**Tranché le 25/12/2026 (Amor) :** 5 problèmes en N6, 4 en N7, N8 et N9 (§ 12).

### 5.6. Pas de passage automatique

Le conseil doit rester une aide à la décision :
- résultats insuffisants ou échantillon trop faible : poursuivre au niveau actuel ;
- résultats permettant d'envisager la suite : proposer le niveau supérieur, sans imposer le changement ;
- niveau 9 : ne jamais proposer un niveau 10 ; indiquer que l'élève a atteint le dernier niveau prévu et peut continuer à consolider.

Les seuils détaillés « moins de 60 % » et « de 60 à 79 % » ont été évoqués dans des propositions, mais leur validation explicite n'est pas établie ici. Ne pas inventer deux règles de décision distinctes. Le seuil validé est 80 % pour envisager le niveau supérieur.

## 6. Analyse des difficultés et entraînement ciblé

### 6.1. Tableau de bilan

**Règles validées :**
- le tableau de bilan est affiché automatiquement dans « Mes séries » ;
- il concerne les niveaux 1 à 9 ;
- il repose sur les premières réponses évaluées sans consultation préalable de la correction ;
- il permet de repérer les erreurs et les difficultés, sans confondre une erreur isolée avec une difficulté durable.

Le tableau visuel utilise les symboles :
- ✓ : réponse correcte ;
- × : réponse incorrecte ;
- — : champ absent ou non affichable.

Les colonnes C1, C2, etc. représentent les champs de réponse et pas nécessairement des questions pédagogiques distinctes. La pagination du tableau est uniquement visuelle : elle ne doit pas modifier le calcul du diagnostic.

### 6.2. Analyse adaptée au niveau

Le code actuel distingue :

- **Niveaux 1 à 6 :** analyse des compétences et des notions lorsque les métadonnées sont disponibles.
- **Niveaux 7 à 9 :** analyse des étapes du problème : début, étapes intermédiaires et résolution finale.

La résolution finale est une étape importante. Elle doit pouvoir être examinée séparément des étapes précédentes.

Cette analyse doit s'appuyer sur les numéros de questions et les compétences explicitement renseignés dans les données. Si ces métadonnées manquent ou ne sont pas fiables, il faut signaler que l'analyse détaillée est incomplète plutôt que deviner.

### 6.3. Difficulté répétée et bouton d'entraînement ciblé

**Règle validée :** le bouton d'entraînement ciblé ne doit apparaître que lorsqu'une difficulté répétée est réellement détectée. S'il n'y a pas de difficulté répétée, l'absence du bouton est normale.

L'utilisateur a validé l'option C : un entraînement ciblé suivi d'une nouvelle évaluation, avec un tableau des erreurs dans « Mes séries ».

### 6.4. Fonctionnement actuellement codé

Le code actuel :
- examine au maximum les 12 exercices les plus récents pour repérer les difficultés ;
- ne retient une difficulté que si elle repose sur au moins 5 observations, avec au moins 3 erreurs et un taux d'erreur d'au moins 50 % ;
- recherche des difficultés par compétence ou notion aux niveaux 1 à 6 ;
- recherche des difficultés par compétence et par étape aux niveaux 7 à 9 ;
- peut afficher un signal de vigilance spécifique sur la résolution finale.

Ces seuils précis (12, 5, 3 et 50 %) sont constatés dans le code. Leur validation individuelle par l'utilisateur n'est pas établie dans les échanges retrouvés. Claude doit donc les classer comme règles d'implémentation à confirmer, et non comme décisions utilisateur certaines.

### 6.5. Exercices ciblés actuellement disponibles

Le code actuel peut générer trois exercices distincts, du même modèle et du même niveau que l'exercice où la difficulté a été détectée. Ils sont enregistrés dans une nouvelle série et identifiés comme entraînement ciblé.

La génération automatique est actuellement limitée au chapitre « 1. Opérations » et aux modèles compatibles. Pour les autres cas, l'application indique qu'un entraînement automatique n'est pas encore disponible et invite l'élève à créer une série au même niveau.

Principes à préserver :
- ne pas proposer un exercice plus difficile pour corriger une difficulté ;
- conserver le même niveau ;
- ne pas écraser les résultats antérieurs ;
- enregistrer les nouvelles vérifications pour pouvoir mesurer les progrès.

Le nombre exact de trois exercices et les modalités de comparaison avant/après sont présents dans le code actuel ; ils ne doivent pas être présentés comme une validation utilisateur indépendante sans vérification complémentaire.

## 7. Conservation des données, séries et historique

### 7.1. Suppression d'une série

**Règle validée :** lorsqu'une série est supprimée, ses résultats de diagnostic et ses statistiques doivent également disparaître du bilan de l'élève.

Aucun événement orphelin associé à une série supprimée ne doit continuer à influencer les indicateurs ou les conseils.

Le code actuel filtre les événements diagnostiques en les reliant aux séries encore enregistrées. Claude doit vérifier que le comportement de suppression et le stockage en base correspondent bien à la règle validée.

### 7.2. Séries anciennes

Les anciennes séries doivent être conservées. Il ne faut pas reconstruire artificiellement un diagnostic autonome à partir de réponses actuelles lorsque l'on ne sait pas si une correction avait été consultée avant la réponse.

Les données historiques disponibles doivent rester conservées, mais une tentative ancienne sans événement fiable de première vérification ne doit pas être transformée rétroactivement en réussite autonome.

### 7.3. Exercices similaires et variantes

Les variantes similaires (par exemple 2a, 2b) ne doivent pas gonfler artificiellement le nombre d'exercices ou le score du bilan. Elles servent à s'entraîner et restent au même niveau ; elles ne constituent pas une autorisation de proposer directement un niveau plus difficile.

## 8. Écarts entre les règles validées et le code actuel

Les points suivants ressortent de la comparaison avec la branche `main` examinée le 3 décembre 2026.

| Sujet | Règle ou décision retrouvée | Code actuellement constaté |
|---|---|---|
| Indicateur d'activité | Une réponse non vide suffit ; ce n'est pas une mesure de maîtrise. | Conforme : au moins un champ renseigné compte l'exercice. |
| Réussite autonome | Première vérification complète sans correction préalable. | Premier événement immuable ; les corrections et vérifications incomplètes sont exclues. Vérifier le cas d'une première vérification incomplète suivie d'une vérification complète. |
| Unité statistique | Compter les questions évaluées, pas les séries. | Le tableau regroupe les champs en questions pédagogiques lorsque les métadonnées le permettent. |
| Minimum de données | Moins de 20 questions : pas de conclusion ; à partir de 20 : diagnostic possible. | Niveaux 7–9 : au moins 20 questions et 6 problèmes entièrement renseignés. Niveaux 1–6 : seuil de 10 questions. |
| Seuil de passage | 80 % pour envisager le niveau supérieur. | 80 % non pondéré dans l'analyse actuelle. |
| Pondération | 20 premières questions ×1, coefficient croissant jusqu'à ×2 sur 80 questions ; fenêtre glissante ensuite ; historique conservé. | Cette pondération n'apparaît pas dans `mathicap_adaptatif.py` : le taux est calculé sur l'ensemble des questions retenues, sans fenêtre glissante de 80. |
| Niveaux 7–9 | Problème traité comme un bloc ; problème partiel à ne pas considérer comme complet. Minimum exact à confirmer. | Le code exige 6 problèmes entièrement renseignés et 20 questions. Le chiffre 6 n'est pas confirmé comme validation finale. |
| Difficultés répétées | Le bouton ciblé apparaît seulement si une difficulté répétée est détectée. | Détection sur 12 exercices récents, minimum 5 observations, 3 erreurs et au moins 50 % d'erreurs. |
| Résolution finale | Étape importante à analyser. | Alerte de vigilance si au moins 6 résolutions finales sont disponibles et si le taux est inférieur à 75 % ; ce signal ne bloque pas à lui seul le passage. |
| Réponses rédigées | Non évaluées automatiquement. | Exclues du score automatique ; elles peuvent placer le conseil sous réserve de vérification. |

### 8.1. Points à ne pas laisser passer

1. **Pondération absente :** le calcul actuellement codé ne respecte pas encore la règle validée de pondération sur 80 questions. *24/12/2026 : écart levé en N1-N5, la pondération y est abandonnée (§ 5.4) ; en N6-N9, remplacée par le calcul sur les derniers problèmes (§ 12, PR 29 fusionnée le 25/12/2026).*
2. **Seuil de 20 questions :** le code applique actuellement 10 questions aux niveaux 1 à 6, alors que le seuil retrouvé comme validé est de 20 questions pour établir un diagnostic.
3. **Six problèmes :** le code exige six problèmes complets aux niveaux 7 à 9, mais le choix final entre cinq et six n'est pas établi. *25/12/2026 : tranché, 4 problèmes en N7-N9 et 5 en N6 (§ 12).*
4. **Première vérification incomplète :** vérifier si le verrouillage du premier événement est trop strict par rapport à la règle de première vérification complète.
5. **Difficulté répétée :** distinguer la règle validée (ne pas proposer d'entraînement ciblé sans difficulté répétée) des seuils numériques actuellement présents dans le code.
6. **Réponses rédigées :** ne pas les noter automatiquement ; clarifier leur rôle exact dans le décompte d'un problème complet.
7. **Entraînement ciblé :** vérifier si les trois exercices générés doivent entrer dans le score général de progression ou être analysés séparément. Le code les identifie et calcule des résultats avant/après, mais le score général actuel inclut les exercices enregistrés.

## 9. Consignes précises à Claude

Avant toute modification, effectuer un audit comparatif et remettre un rapport structuré avec quatre parties.

### A. Règles validées et respectées
Lister les règles ci-dessus que le code applique correctement, avec les fichiers et fonctions concernés.

### B. Écarts entre les décisions et le code
Pour chaque écart :
- expliquer la règle attendue ;
- indiquer le comportement réel du code ;
- donner un exemple concret ;
- préciser le risque pédagogique ;
- proposer une correction, sans l'appliquer.

### C. Points encore à confirmer
Ne pas trancher seul les sujets signalés comme non définitifs, notamment :
- formule mathématique exacte de pondération ;
- nombre minimal de problèmes complets aux niveaux 7 à 9 ;
- traitement d'une première vérification incomplète suivie d'une vérification complète ;
- rôle des réponses rédigées dans le décompte d'un problème complet ;
- inclusion ou séparation des exercices ciblés dans le score global ;
- critères numériques précis de difficulté répétée et de vigilance sur la résolution finale.

### D. Plan de correction proposé
Présenter un plan cohérent, les fichiers concernés, les risques de régression et les tests nécessaires.

**Ne modifier aucun code avant validation des écarts et des décisions qui restent ouvertes.** Ne pas recalculer ni réécrire l'historique des élèves. Ne pas modifier la banque d'exercices dans le cadre de cet audit.

## 10. Fichiers du dépôt à examiner

Les fichiers suivants ont été consultés sur la branche `main` le 3 décembre 2026 :

- [app.py](https://github.com/adjedidi71-tech/mon-prof-de-maths/blob/main/app.py) — affichage de « Ma progression », calcul de « Exercices travaillés », filtres et affichage du conseil.
- [mathicap_diagnostic.py](https://github.com/adjedidi71-tech/mon-prof-de-maths/blob/main/mathicap_diagnostic.py) — premier événement, première vérification, exclusions et enregistrement du diagnostic.
- [mathicap_saisie.py](https://github.com/adjedidi71-tech/mon-prof-de-maths/blob/main/mathicap_saisie.py) — distinction entre saisie vide, valide et invalide ; calcul des bilans de champs.
- [mathicap_tableau_bilan.py](https://github.com/adjedidi71-tech/mon-prof-de-maths/blob/main/mathicap_tableau_bilan.py) — tableau de bilan, filtrage des événements, résultats par exercice et présentation du diagnostic.
- [mathicap_adaptatif.py](https://github.com/adjedidi71-tech/mon-prof-de-maths/blob/main/mathicap_adaptatif.py) — regroupement des questions, analyse des difficultés et conseils de progression.

**Conclusion :** la séparation entre activité et réussite autonome, le comptage par questions, le seuil de 20 questions, le seuil de 80 % et la pondération de la récence sont des éléments essentiels à préserver. Le code actuel comporte déjà une partie du dispositif adaptatif, mais plusieurs écarts et décisions non tranchées doivent être clarifiés avant toute évolution.

## 11. Décisions du 20 décembre 2026 — diagnostic N1 à N6

Ajout après l'évaluation du diagnostic (3 séries de 3 exercices par niveau, correction consultée dans une série sur trois, simulation de 30 élèves). Les sections précédentes restent inchangées. Validé par Amor le 20/12/2026 (« je suis tes recommandations » : C1 b, C2 b, C3 a, C4 b, C5 c).

- **Seuil** : aucun conseil de progression N1-N6 avant 20 questions autonomes (application de la règle du 3/12 ; le code en demandait 10).
- **C1 b** : les notions faibles se repèrent sur **tout l'historique du niveau**, et non sur les 12 derniers exercices.
- **C2 b** : une notion (N3-N6) ou une opération (N1-N2) est **faible** dès **4 questions** (un exercice) avec **au moins 50 % d'erreurs**. Exemple : 2 justes sur 4 → faible ; 3 sur 4 → non.
- **C3 a** : une notion faible **empêche** le conseil « niveau suivant », même si le taux global atteint 80 % ; le conseil nomme la ou les notions (3 au plus).
- **C4 b** : la pondération (réponses récentes plus fortes) fera l'objet d'un **lot séparé** ; la formule reste à valider.
- **C5 c** : en N1-N2, la réussite **par opération** (addition, diviseurs, etc.) apparaît dans « Mon conseil pour progresser » (opérations faibles) et dans « Mon bilan de compétences » (toutes les opérations).
- Textes : plus de « problèmes » ni de « difficultés observées » quand il n'y en a pas. Sans notion faible et sous 80 % : « Ton taux de réussite est de 62 %. Il faut 80 % pour envisager le niveau suivant. Continue au niveau 2 : refais des séries pour consolider. »
- N7-N9 : inchangés.

### 11 bis. Décisions complémentaires du 20 décembre 2026 (N1 à N5)

Validées par Amor le 20/12/2026. N6 à N9 inchangés.

- **Réponses avant correction (choix a)** : en N1-N5 du chapitre 1, ce que l'élève avait écrit au moment d'ouvrir la correction compte dans le diagnostic. Les cases sont figées au premier clic ; une réponse modifiée ensuite est ignorée. Une case vide à ce moment-là compte **fausse** ; une case illisible (« d ») n'est pas comptée. Les anciennes séries ne sont pas recalculées.
- **Première vérification incomplète** : en N1-N5, elle compte ; une case vide reste non réussie.
- **Règle intermédiaire** (remplace C2/C3 pour N1-N5) : une notion faible (≥ 4 questions, ≥ 50 % d'erreurs) **bloque** le niveau suivant si l'échec est net (≥ 75 % d'erreurs, ex. 1/4) ou s'il se confirme sur au moins 8 questions ; sinon (ex. 2/4 sur un seul exercice) elle est **signalée** (« À surveiller »). En N6, toute notion faible bloque.
- **Mon bilan de compétences (N1-N5)** : « Questions réussies », « Exercices évalués sur … travaillés », « Correction consultée » ; colonnes Q1-Q4 ; 📖 sur un exercice dont la correction a été ouverte ; case coupée en diagonale pour une division euclidienne à moitié juste (question comptée fausse) ; « Comment sont calculés mes résultats ? » en 3 lignes au plus ; tableau des notions masqué en N1-N2 (le tableau des opérations suffit) ; « Lot 1 (12/11) » retiré. Choix A d'Amor : un seul tableau, pas de deux boutons.

### 11 ter. Après le test d'Amor du 20 décembre 2026 (N1 à N5)

Validé par Amor le 20/12/2026. Remplace le point « première vérification incomplète » du § 11 bis.

- **Première réponse de chaque case** : on compte, case par case, la première réponse écrite, à condition qu'elle ait été vérifiée avant l'ouverture de la correction. Une réponse fausse reste fausse même si elle est corrigée ensuite. Une case vide à la vérification, puis remplie et vérifiée avant l'ouverture de la correction, compte avec sa réponse (la vérification n'a dit que « Réponse manquante »). Une case encore vide à l'ouverture de la correction compte fausse. Division euclidienne : même règle pour le quotient et pour le reste ; la question est juste si les deux premières réponses sont justes.
- **Répartition** : ✓ vert juste · × rouge fausse · ○ orange vide, comptée fausse · gris illisible, non comptée · case coupée pour une division euclidienne à moitié juste · 📖 réponse modifiée après l'ouverture de la correction (affiché seulement dans ce cas, précision d'Amor du 20/12 soir).
- **Détail d'un exercice** : réponse comptée, réponse actuelle et réponse attendue, question par question.
- Sous-titre du bilan : « Tes premières réponses, avant vérification ou consultation de la correction ».


### 11 quater. Couverture du niveau avant le conseil « niveau suivant » (21 décembre 2026, N1 à N5)
Validé par Amor le 21/12/2026 (choix 1a, 2a, 3a). Chapitre 1 seulement ; N6 à N9 inchangés.
- Le conseil « niveau suivant » demande **trois conditions** : au moins 80 % de réussite autonome et aucune notion faible bloquante (inchangé) ; **chaque notion du niveau vue sur au moins 8 questions** (2 exercices) ; des exercices du niveau faits sur **au moins 2 jours différents** (heure française).
- Notion = **opération ou compétence en N1-N2** (10 en N1, 11 en N2), **sous-chapitre en N3-N5** (5 parties).
- Sinon, statut « Bon taux, niveau à compléter » et conseil qui nomme ce qui reste, des notions les moins vues aux plus vues, 4 au plus puis « et N autres » ; exemple : « Tu as réussi 92 % des questions, bravo. Avant de passer au niveau 2, travaille encore : « Multiples » (0 question sur 8)… » ; si seul le 2e jour manque : « Reviens un autre jour faire une série du niveau n : si tu réussis encore, tu pourras passer au niveau suivant. »
- Simulation (séries de 5, 2 par jour, bon élève) : conseil possible après 20 exercices en N1, 25 à 30 en N2, 15 en N3-N5 (avant : dès 5 exercices).

### 11 quinquies. Règle allégée et Défi de passage (22 décembre 2026, N1 à N5)
Validé par Amor le 22/12/2026 (« je suis tes recommandations » : alléger la règle ; Défi 1a, 2a, 3a, 4a). Remplace les seuils du § 11 quater. N6 à N9 inchangés.
- Raison : risque d'ennui (environ 120 exercices et 2 jours par niveau). Les notions sont presque les mêmes de N1 à N5 : une notion faible se rattrape au niveau suivant (remarque d'Amor).
- **Règle d'entraînement** : 80 % de réussite autonome, aucune notion faible bloquante, chaque notion travaillée dans **au moins un exercice** (4 questions). Plus de condition de jours. Bon élève, séries de 5 : environ 10 exercices en N1, 15 en N2, 5 en N3-N5.
- **Défi de passage** (bouton « Défi niveau n », page Exercices) : une série courte, **1 question par notion** (N1 : 10 ; N2 : 11 ; N3-N5 : 2 par sous-chapitre, 10), prise dans les modèles existants, valeurs jamais posées à l'élève, sans question à trou en N1-N2.
  - Réussi si **au moins 80 %** des questions sont justes ; conseil « Tu peux passer au niveau n+1 », notions ratées « à surveiller ».
  - Sinon : « Pas encore », notions ratées nommées, bouton « M'entraîner sur ces notions » (une série sur ces notions seulement, 5 exercices au plus).
  - **Un Défi par niveau et par jour** ; **correction visible seulement après « Vérifier mes réponses »**.
  - Le Défi peut être lancé à n'importe quel niveau : il sert aussi de **test de départ** (pas de test séparé ; le QCM mesure la compréhension, pas le calcul).
  - Ses réponses comptent dans le bilan comme les autres premières réponses ; chaque question porte sa notion.
- Après un QCM à 8/10 ou plus : message invitant à essayer le Défi niveau 3.
- Après le test d'Amor (22/12 soir) : bouton « 🎯 Passer le Défi niveau n » avec une phrase d'explication ; en cas d'échec, « Pas encore : 6/10. Pas d'inquiétude : le Défi te montre ce qu'il reste à travailler… puis repasse le Défi demain » (rappel aussi dans le conseil) ; pas d'exercice similaire dans l'entraînement après un Défi ; quand chaque exercice de cet entraînement est réussi (3/4 au moins) : « Ton Défi niveau n est confirmé : tu peux passer au niveau n+1 » (Défi réussi) ou « Repasse le Défi demain » (Défi raté) ; les Défis sont dans un tableau « Mes Défis » séparé (date, niveau, score, résultat, notions ratées), les exercices d'entraînement sont marqués « après Défi ».
- 22/12 (Amor, proposition d'un élève de 5e) : après un Défi raté, la phrase devient « … retente ta chance demain avec un nouveau Défi » (message d'échec, fin d'entraînement et conseil). Liste des séries : « 🎯 Défi de passage » / « Entraînement après Défi ».
- 22/12 (test d'Amor) : après un Défi réussi, l'entraînement est facultatif (bouton « M'entraîner sur ces notions (facultatif) »). Quand tous les exercices de l'entraînement sont vérifiés et qu'au moins un est sous 3/4 : Défi réussi → « Ton Défi niveau n reste réussi : tu peux passer au niveau n+1. « X » demande encore un peu de travail : relis la correction et le cours, puis refais un exercice dessus quand tu veux. » ; Défi raté → « Pas encore sur « X ». Relis la correction et le cours, puis refais un exercice dessus. Retente ta chance demain avec un nouveau Défi niveau n. »
- 22/12 — VALIDÉ par Amor (1a 2a 3a) : notion ratée à deux Défis réussis (niveaux différents) = entraînement obligatoire pour valider le passage. 1a : entre N1 et N2, même opération (N1-MLT = N2-MLT) ; dès qu'un Défi est en N3-N5, même sous-chapitre. 2a : aucun blocage de navigation ; message « Défi réussi : b/t. Attention : « X » est ratée pour la 2e fois. Réussis l'entraînement sur cette notion pour valider ton passage au niveau n+1. », bouton non facultatif, même texte dans le conseil de Mes séries tant qu'aucun entraînement réussi (3/4 au moins) sur la notion n'a suivi le Défi ; entraînement raté → bouton « Refaire un entraînement sur cette notion ». 3a : un entraînement réussi sur la notion entre les deux Défis efface l'échec du premier. Un Défi raté ne compte pas comme premier échec.
- 23/12 (audit demandé par Amor, appli lancée en local) : sous « Générer mes exercices », texte « Deux façons de passer au niveau suivant » (séries : chaque notion travaillée + 80 % ; ou Défi), bouton Défi encadré pleine largeur ; titre « 🎯 Défi niveau n » + rappel « une case vide compte comme une erreur, un essai par jour » ; bandeau et liste des séries marqués Défi / Entraînement après Défi ; questions du Défi renumérotées dans les retours (« Résultat du calcul 1… ») ; conseil « Défi réussi » : À surveiller = notions ratées au Défi + notions faibles des exercices ; même conseil dans Mon profil et Mes séries (règle des deux Défis comprise) ; bouton d'exercices ciblés proposé aussi après un Défi réussi ; « Exercices évalués … dont n Défi(s) ». Correctif : l'exercice similaire n'était jamais proposé pour la division euclidienne (2 cases = 1 question).

### 11 sexies. Exercices mélangés, Défi rattrapé et 2e échec (23 décembre 2026, N1 à N5)
Validé par Amor le 23/12/2026 (« je suis d'accord pour ce lot tel que décrit ici »). Remplace la règle d'entraînement du § 11 quinquies pour N1-N5. N6 à N9 inchangés.
- Raison : alléger le chemin classique (40 questions sur une seule opération par niveau, jugé ennuyeux ; l'élève choisissait toujours le Défi).
- **Exercices mélangés** (« Générer mes exercices », chapitre 1, N1-N5) : chaque exercice = 4 questions de **4 notions différentes** (opérations en N1-N2, sous-chapitres en N3-N5), **à tour de rôle** d'après l'historique de l'élève : une notion revient seulement quand toutes les autres sont passées. Questions prises dans les modèles existants, jamais déjà posées ; chaque case garde sa notion pour le diagnostic.
  - N3-N5 : styles variés comme avant (N3 : 3 « Calcule » + 1 à trou ; N4-N5 : 2 « Calcule » + 1 à trou + 1 erreur à corriger ou comparer ; la division euclidienne reste en « Calcule »).
  - Reste sur une seule notion : l'entraînement après un Défi. **Exercices ciblés** (« Générer 3 exercices pour m'améliorer », demande d'Amor après son test du 23/12) : 3 exercices mélangés dont les 12 questions portent seulement sur les notions repérées (notions faibles puis à surveiller), à tour de rôle ; une notion revient dans le même exercice seulement s'il y a moins de 4 notions. L'exercice similaire d'un exercice mélangé est un nouvel exercice mélangé sur les mêmes 4 notions.
- **Niveau suivant par les séries** : au moins 80 % et chaque notion vue sur **2 questions en N1-N2** (5 exercices en N1, 6 en N2) et **4 questions en N3-N5** (5 exercices). Toujours 20 questions au minimum.
- **Notion faible N1-N2** : 0/2 bloque ; 1/2 est signalé (« à surveiller ») et bloque s'il se confirme sur 4 questions (au moins 50 % d'erreurs). N3-N5 : règle du § 11 bis inchangée (4 et 8 questions).
- **Défi rattrapé** : Défi raté avec **au moins 60 %** (N1 : 6/10 ; N2 : 7/11), puis un exercice d'entraînement réussi (3/4 au moins) sur chaque notion ratée = **niveau validé** : « Bravo, tu as rattrapé « X ». Ton niveau n est validé : tu peux passer au niveau n+1. » Même conseil dans Mes séries et Mon profil. Entraînement en partie raté : « … refais un entraînement dessus : s'il est réussi, ton niveau n sera validé » + bouton « Refaire un entraînement ».
  - Sous 60 %, entraînement réussi : « Bravo pour ces progrès. Pour valider le niveau, réussis un nouveau Défi niveau n, disponible demain. » (« disponible dès maintenant » si aucun Défi de ce niveau n'a été passé aujourd'hui). La phrase « Retente ta chance demain » est retirée (jugée ambiguë par Amor).
- **2e échec de suite au même niveau (choix 3a)** : le Défi suivant n'est proposé qu'après un exercice d'entraînement réussi (3/4) sur **chaque notion ratée au dernier Défi**. Message : « Ce Défi est encore un peu tôt. Ce n'est pas grave : entraîne-toi sur « X », le Défi reviendra dès que tu l'auras réussie. » Le bouton Défi est remplacé par « 🎯 Défi niveau n : réussis d'abord un exercice sur « X » » et un bouton d'entraînement (aussi dans Mes séries). Le conseil rappelle que les séries mènent aussi au niveau suivant. Même règle au 3e échec ; jamais de blocage du travail. Seuls les entraînements de ce niveau comptent. Si le Défi raté est rattrapable (≥ 60 %), le message de rattrapage passe en premier.
- 24/12 (test d'Amor) : **l'entraînement après un Défi est aussi mélangé** : un exercice par notion ratée (5 au plus), dont les 4 questions portent sur les notions ratées à tour de rôle ; toutes les notions ratées sont couvertes. Une notion est **réussie avec au moins 3/4 de ses questions** (remplace « chaque exercice à 3/4 ») pour le Défi confirmé, le Défi rattrapé, la règle du 2e échec et la notion ratée à deux Défis. Après un entraînement en partie raté, bouton « Refaire un entraînement sur ces notions ». Mes séries : un seul bouton d'entraînement après un Défi raté (celui du Défi). Résultat du Défi visible même retours repliés ; confirmation de suppression dans une fenêtre.
- 24/12 (2e test d'Amor) : après un Défi raté, **la page Exercices, Mes séries et Ma progression donnent la même suite** (une seule phrase dans le code) : « Pour valider le niveau, réussis un nouveau Défi niveau n, disponible demain » si le Défi date d'aujourd'hui, sinon « dès maintenant ». Sous 60 %, la raison est dite (« l'entraînement ne suffit pas »). Le conseil parle d'abord du Défi ; le taux de réussite des séries n'est cité que si l'élève a fait des séries classiques à ce niveau. Règles des 60 % et d'un Défi par jour inchangées.
- 24/12 soir (audit « comme un prof » demandé par Amor) : application des deux chemins validés (séries ou Défi) : si les séries classiques suffisent déjà (statut « niveau suivant »), un Défi raté ne demande plus un nouveau Défi : « Tes séries d'exercices suffisent déjà pour passer au niveau n+1 : un nouveau Défi n'est pas nécessaire » (page Exercices et Mes séries). Notion ratée à deux Défis : les autres notions « À surveiller » restent nommées. Aucune règle changée.
- 24/12 soir (réponses d'Amor à l'audit) : N5 « comparer » écrit avec des parenthèses (plus de crochets sans rien d'emboîté ; les crochets restent dans les autres questions N5) ; N2 divisibilité à chiffre caché : correction ouverte par « Rappel : un nombre est divisible par 3 (ou 9) si la somme de ses chiffres est divisible par 3 (ou 9). » ; N1 division euclidienne inchangée.
- 24/12 soir : pondération du diagnostic abandonnée en N1-N5 (Défi de passage à la place), N6-N9 ouverts (§ 5.4).

## 12. Diagnostic des niveaux 6 à 9 (24 et 25 décembre 2026)

**Statut : en vigueur.** Règles validées par Amor le 24/12/2026 (« oui tu peux coder »), allégées le 25/12/2026 (« je suis d'accord »). PR 29 fusionnée dans `main` le 25/12/2026 (7584604), après un audit et l'essai d'Amor sur Streamlit. Point de recul demandé par Amor : la branche `sauvegarde/avant-diagnostic-n6-n9-20261224` (main au commit c4ba5d5) garde la version précédente ; elle ne doit jamais être modifiée.

Règles avant ce lot (constatées dans le code) : N6 = 20 questions, 80 % sur tout l'historique, une notion à 50 % d'erreurs ou plus dès 4 questions bloque ; N7-N9 = 6 problèmes entièrement remplis et 20 questions, 80 % sur tout l'historique, difficulté répétée cherchée dans les 12 derniers problèmes (au moins 3 erreurs et 50 % ou plus, sur 5 questions ou plus). Correction ouverte avant de vérifier : problème non compté.

1. **Conseil sur les derniers problèmes évalués** (25/12/2026 ; remplace la fenêtre de 6 problèmes validée la veille, jugée trop longue). Le taux, la dernière question et les difficultés se calculent sur la même fenêtre. L'historique complet reste conservé et affiché.

   | Niveau | Derniers problèmes | Réussite | Dernière question juste | Ce qui bloque aussi |
   |---|---|---|---|---|
   | N6 | 5 | 16/20 | 4 problèmes sur 5 | une notion pas encore vue, ou non acquise (point 3) |
   | N7 | 4 | 13/16 | 3 problèmes sur 4 | une difficulté répétée |
   | N8 et N9 | 4 | 16/20 | 3 problèmes sur 4 | une difficulté répétée |

   - **Dernière question** : elle empêche de passer en ne réussissant que les questions simples. Une case vide ou illisible n'est pas une dernière question juste. *Exemple :* en N8, 4 questions sur 5 dans chaque problème donnent 16/20, mais si les 4 dernières questions sont ratées, l'élève reste en N8.
   - **Difficulté répétée (N7-N9)** : sur ces 4 problèmes, au moins 3 questions du même type de tâche, au moins 2 erreurs et au moins 50 % d'erreurs. Les types suivent les annotations relues le 1/12/2026 (`mathicap_competences`).
   - Le début ou le milieu des problèmes souvent raté est signalé (« À surveiller ») sans bloquer (choix de codage signalé à Amor le 25/12).
   - Les résultats récents priment, sans coefficients (voir § 5.4).
2. **Réponses comptées.** On compte la première réponse vérifiée de chaque question (comme en N1-N5). Un problème incomplet sans correction ouverte reste « à terminer » et n'entre pas dans le calcul. Quand la correction est ouverte, le problème compte : une case vide compte comme non réussie dans le taux, mais elle n'est pas comptée comme une difficulté si elle suit une question ratée. *Exemple :* Léo rate Q1 et laisse Q2 à Q4 vides : 0/4, mais seule Q1 est signalée. Un élève qui ne fait que les questions faciles ne peut donc pas passer (2 justes + 2 vides = 50 % par problème). L'ancienne règle « correction ouverte = problème écarté » n'est pas gardée.
3. **N6 : notions à tour de rôle.** Les 5 notions passent avant qu'une revienne (au moins un problème par notion). Chaque notion est jugée sur son **dernier problème** : 3/4 ou 4/4 = bon ; 2/4 = signalé, et bloque s'il se répète deux fois de suite ; 0 ou 1/4 = bloque jusqu'à la réussite d'un nouveau problème sur cette notion (3/4), par exemple un exercice ciblé.
4. **Pas de Défi en N6-N9.** Avec 3 problèmes, un bon élève pourrait échouer à cause d'un seul énoncé mal compris.
5. **Exercices ciblés N7-N9** : la dernière question est travaillée d'abord si elle bloque ; 3 problèmes au contexte différent mais au même raisonnement (familles de `mathicap_familles`) ; si la banque n'en a pas assez, le raisonnement le plus proche (cas connu : N9 « rencontres et séries », F8, n'a qu'un modèle). Une relance propose d'abord des problèmes que l'élève n'a pas faits récemment. **Au N9** (choix d'Amor du 25/12/2026), elle garde d'abord le raisonnement : les mêmes problèmes peuvent revenir, avec d'autres nombres, car la plupart des familles y ont 4 modèles.
6. **Anciennes séries** : leurs réponses restent comptées à l'ancienne façon (les nouvelles portent le marqueur `mathicap_premieres_reponses_n6_n9_v1`), mais le conseil suit la nouvelle règle.
7. **Texte du conseil** (accepté par Amor le 25/12/2026) : ce qui va bien, la priorité, ce qu'il faut revoir, quoi faire. *Exemple :* « Tu commences bien : dans tes 4 derniers problèmes, Q1 et Q2 sont toujours justes. Tu as réussi 12 questions sur 16 : il en faut 13. Ta priorité est la dernière question : 1 réussie sur 4, il en faut 3. Revois aussi les questions de lots et de partages. Reste au niveau 7 et fais les 3 exercices ciblés. » Sous le tableau des étapes, une note explique les cases vides non comptées. Le filtre « Avancement » de « Mes séries » ne change ni le bilan ni le conseil.
8. **Non retenu** : un passage rapide (refusé par Amor le 25/12/2026) ; un entraînement supplémentaire près de 80 % (le seuil ne serait plus clair). **Limites connues** : une erreur en Q1 peut rendre Q2 fausse avec une bonne méthode, l'appli ne le voit pas ; un problème terminé plus tard garde la date de sa première vérification et peut donc ne pas entrer dans les derniers problèmes.
9. Inchangé : le passage reste un conseil ; en N9, « Bravo, tu as réussi le niveau 9, le dernier du chapitre » (pas de N10).
