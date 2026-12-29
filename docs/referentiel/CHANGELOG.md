# MathiCap — Historique des règles et des décisions

| Champ | Valeur |
|---|---|
| Statut | **Document vivant** — on ajoute, on ne réécrit jamais le passé |
| Créé le | 3 décembre 2026 |
| Rôle | Trace datée de chaque règle ou décision : qui l'a validée, ce qu'elle change, si elle est appliquée dans le code |
| Liens | [Index](README.md) · [Points ouverts](POINTS_OUVERTS.md) · [Feuille de route](FEUILLE_DE_ROUTE.md) |

## Mode d'emploi

- Ajouter les nouvelles entrées **en haut** de la section « Entrées ».
- Ne jamais supprimer ni modifier une entrée passée. Pour corriger, ajouter une nouvelle entrée qui la remplace et le dire.
- Trois statuts à ne pas confondre :
  - **Proposée** : suggestion, pas encore acceptée par Amor.
  - **Validée** : acceptée par Amor (date et forme de l'accord).
  - **Mise en œuvre** : appliquée dans le code de `main` (PR ou commit cité).
- Les entrées antérieures au 3/12/2026 ont été **reconstituées** à partir de `HANDOFF.md`, du guide maître V2, des rapports d'audit et des décisions notées dans le projet. Leur date est celle de la décision quand elle est connue.

Modèle d'entrée :

```
### AAAA-MM-JJ — Titre court
- Document : …
- Règle ou décision : …
- Ancienne formulation : … (ou « — » si nouvelle)
- Nouvelle formulation : …
- Raison : …
- Validation : Amor, le …, sous la forme … (ou « non validée »)
- Conséquences code et tests : …
- Mise en œuvre : faite (PR/commit) · à faire · partielle · sans objet
```

## Entrées

### 2026-12-29 — Cadrage du chapitre 2 « Nombres relatifs »
- Document : pedagogie/CADRAGE_CHAPITRE2.md (nouveau), FEUILLE_DE_ROUTE (étape 7), README.
- Règle ou décision : quatre notions, dix compétences, limites avec le chapitre 3 ; réponses par un nombre ou un choix dans une liste ; un niveau proposé par chapitre ; une évaluation par jour et par chapitre ; 15 modèles par niveau en N7–N9.
- Ancienne formulation : une évaluation par jour ; niveau de la dernière série. Un seul chapitre existait.
- Nouvelle formulation : voir le cadrage, § 5.
- Raison : programme de 5e et manuel Nathan (p. 34 à 51). Le manuel sert de référence, on ne le recopie pas (Amor, 29/12/2026).
- Validation : Amor, le 29/12/2026 : « Oui, tel quel ».
- Conséquences code et tests : lot technique, puis cours et QCM.
- Mise en œuvre : à faire.

### 2026-12-29 — Guide « chapitre complet »
- Document : pedagogie/GUIDE_CHAPITRE_COMPLET.md (nouveau), technique/ARCHITECTURE_MODULES.md, FEUILLE_DE_ROUTE (étape 6), README.
- Règle ou décision : un nouveau chapitre suit 7 étapes, du cadrage au test général. Un lot technique passe avant le cours du chapitre 2, sans changer le chapitre 1 pour l'élève.
- Ancienne formulation : —
- Nouvelle formulation : voir le guide.
- Raison : réutiliser la méthode du chapitre 1 et éviter ses erreurs.
- Validation : Amor, le 29/12/2026 : « Oui, valider et fusionner ». Les choix du § 3 ne sont pas encore faits.
- Conséquences code et tests : aucune pour l'instant ; le lot technique reste à faire.
- Mise en œuvre : guide fait (PR 46) ; lot technique à faire.

### 2026-12-28 — Test général du chapitre 1 : quatre corrections et niveau de départ
- Document : pedagogie/REGLES_PAGES_ELEVE.md (§ 4, § 7), technique/ARCHITECTURE_MODULES.md, FEUILLE_DE_ROUTE, README.
- Règle ou décision : aucun clic perdu après une réponse ; « Bientôt » pour les chapitres pas encore prêts ; retour du navigateur et actualisation corrects ; niveau proposé à l'ouverture des exercices.
- Ancienne formulation : niveau 2 proposé à tous ; les chapitres 2 à 14 créaient une série vide.
- Nouvelle formulation : « Un nouvel élève commence au niveau 1. Ensuite, il retrouve le niveau de sa dernière série. »
- Raison : deux anomalies importantes, une moyenne et une mineure trouvées pendant le test général demandé par Amor.
- Validation : Amor, le 28/12/2026 : « Oui, les 4 anomalies », « Niveau 1, puis son dernier niveau », puis « ok tu peux fusionner ».
- Conséquences code et tests : `mathicap_clic.py` (nouveau), `app.py`, `mathicap_accueil.py`, `mathicap_evaluation_page.py`, `mathicap_tableau_bilan.py`, `mathicap_historique.py` ; `test_navigation_20261228.py` ; 451 tests réussis. Aucune règle pédagogique ni aucun contenu d'exercice modifié.
- Mise en œuvre : faite, PR 44 fusionnée dans `main` le 28/12/2026 (cf3fd23).

### 2026-12-28 — « À retenir » du cours : exemples chiffrés, lettres pour la distributivité
- Document : pedagogie/REGLES_PAGES_ELEVE.md (§ 3, § 5, § 6), POINTS_OUVERTS (D11, D14), FEUILLE_DE_ROUTE (étapes 3 et 5), README.
- Règle ou décision : « À retenir » donne des exemples chiffrés ; la distributivité est aussi écrite avec k, a et b, dans le cours et la fiche.
- Ancienne formulation : fiche « sans formule avec des lettres » (27/12/2026) ; formules littérales du cours à remplacer (D11).
- Nouvelle formulation : k × (a + b) = k × a + k × b et k × (a − b) = k × a − k × b, après les exemples. Pas de lettres pour les quatre autres notions.
- Raison : Amor a signalé que le manuel Nathan 5e donne cette propriété avec des lettres (p. 20) ; le programme de 5e aussi (« Calcul littéral »).
- Validation : Amor, le 28/12/2026 : « Oui, cours et fiche », puis « tu peux fusionner » après l'essai sur Streamlit.
- Conséquences code et tests : `mathicap_cours_qcm.py`, `mathicap_fiches.py`, `mathicap_evaluation_page.py` (application de test sans limite d'évaluations) ; 439 tests réussis.
- Vérification de l'évaluation : deux élèves de 5e ont mis 23 et 27 minutes ; la durée de 30 minutes est gardée.
- Mise en œuvre : faite, PR 42 fusionnée dans `main` le 28/12/2026 (bb057d7).

### 2026-12-28 — Évaluation chronométrée du chapitre 1 (module 5)
- Document : pedagogie/REGLES_PAGES_ELEVE.md (§ 6), POINTS_OUVERTS (D14), FEUILLE_DE_ROUTE (étape 5), ARCHITECTURE_MODULES, README.
- Règle ou décision : la page « Évaluations » propose une évaluation de 30 minutes et 20 questions, notée sur 20, une fois par jour.
- Ancienne formulation : page « en préparation » ; durée et nombre de questions non fixés.
- Nouvelle formulation : voir REGLES_PAGES_ELEVE.md, § 6.
- Raison : mesurer ses acquis dans les conditions d'un contrôle, sans mélanger cette note avec l'entraînement.
- Validation : Amor, le 27/12/2026 : « 30 min, 20 questions » ; le 28/12/2026 : « 1 par jour », cases oubliées ou illisibles signalées, suppression possible, « il faut entourer juste la case de réponse », puis « oui tu peux fusionner » après l'essai sur Streamlit.
- Conséquences code et tests : `mathicap_evaluation.py`, `mathicap_evaluation_page.py`, `mathicap_accueil.py`, `app.py` ; `test_evaluation_20261227.py` ; 437 tests réussis.
- Mise en œuvre : faite, PR 40 fusionnée dans `main` le 28/12/2026 (23ae7df).

### 2026-12-28 — Problèmes N6 : ne pas demander ce que l'énoncé donne déjà
- Document : cette entrée (modèles N6-DIV-P3 et N6-DIV-P5).
- Règle ou décision : la quantité demandée est toujours différente de celle dont l'énoncé donne déjà le résultat.
- Ancienne formulation : « un sac de 4 kg coûte 12,80 € », puis « Lina achète 4 kg ».
- Nouvelle formulation : la masse achetée n'est jamais celle du sac (N6-DIV-P3) ; la distance demandée n'est jamais celle du trajet donné (N6-DIV-P5).
- Raison : la réponse était écrite dans l'énoncé. Signalé par Amor le 28/12/2026 pour le marché ; même défaut trouvé pour le vélo.
- Validation : Amor, le 28/12/2026, avec l'accord de fusion de la PR 40.
- Conséquences code et tests : `banque_n1_n6.py`, `banque_n1_n6_enrichissement.py` ; deux tests ajoutés. Les séries déjà enregistrées ne changent pas.
- Mise en œuvre : faite, PR 40 (23ae7df).

### 2026-12-27 — Fiche de révision du chapitre 1 (module 4)
- Document : pedagogie/REGLES_PAGES_ELEVE.md (§ 5), POINTS_OUVERTS (D11, D13), FEUILLE_DE_ROUTE (étape 4), ARCHITECTURE_MODULES.
- Règle ou décision : la page « Fiches de révision » propose des cartes mémoire et une fiche imprimable.
- Ancienne formulation : page « en préparation ».
- Nouvelle formulation : 17 cartes à retourner et une fiche de 5 notions, sur une page A4 ; rien n'est compté dans « Ma progression ».
- Raison : chercher une réponse avant de la voir aide davantage à mémoriser que relire.
- Validation : Amor, le 27/12/2026 : « A » (finir le chapitre 1 avant le chapitre 2), « tu peux l'animer avec une carte mémoire », « ok pour la fiche de révision animée », puis « super tu peux fusionner » après l'essai sur Streamlit.
- Conséquences code et tests : `mathicap_fiches.py`, `mathicap_accueil.py`, `app.py` ; `test_fiches_20261227.py` recalcule les égalités de la fiche ; 424 tests réussis.
- Mise en œuvre : faite, PR 38 fusionnée dans `main` le 27/12/2026 (2db7bb9).

### 2026-12-27 — Pages QCM, Mes séries, Cours, Accueil et menu
- Document : pedagogie/REGLES_PAGES_ELEVE.md (nouveau), POINTS_OUVERTS (D12), FEUILLE_DE_ROUTE (étape 3), ARCHITECTURE_MODULES, README.
- Règle ou décision : améliorer les pages autres qu'Exercices, en 4 lots.
- Ancienne formulation : —
- Nouvelle formulation : voir REGLES_PAGES_ELEVE.md, une section par lot.
- Raison : examen des pages comme un professeur et comme un élève : questions de QCM presque identiques, première série après 3 écrans de téléphone, critère de 4 et crochets absents du cours, rubriques vides non annoncées.
- Validation : Amor, le 27/12/2026 : « Oui, commencer par le QCM » (carte sur la liste des 4 lots), puis « ok , tu peux fusionner pr33 », « ok,fusionne pr34 », « test ok, tu peux fusionner » (PR 35), « oui tu peux fusionner » (PR 36). Menu en liens, volet replié à chaque clic, parcours en couleurs et boutons de classe : demandés par Amor pendant le test du lot 4. Arrondi des pourcentages, alignement des blocs et logo : corrigés à l'initiative de Claude.
- Conséquences code et tests : `mathicap_cours_qcm.py`, `mathicap_qcm_banque_plus.py`, `mathicap_qcm_resultats.py`, `mathicap_tableau_bilan.py`, `mathicap_format.py` (`pourcentage`), `mathicap_defilement.py`, `mathicap_accueil.py`, `app.py` ; `test_qcm_lot1_20261227.py`, `test_mes_series_lot2_20261227.py`, `test_cours_lot3_20261227.py`, `test_accueil_lot4_20261227.py` ; 419 tests réussis.
- Mise en œuvre : faite, PR 33, 34, 35 et 36 fusionnées dans `main` le 27/12/2026 (c928aaf).

### 2026-12-25 — Niveau 9 du chapitre 1 : problèmes variés
- Document : pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md (§ 1 bis), progression/REGLES_PROGRESSION_DIAGNOSTIC.md (§ 12, point 5), POINTS_OUVERTS (D15), FEUILLE_DE_ROUTE, ARCHITECTURE_MODULES, README, guide V2 § 12.
- Règle ou décision : le N9 ne se termine plus presque toujours par un choix ou un mélange d'offres.
- Ancienne formulation : 26 modèles, dont 23 avec une question 5 sur des offres (17 seulement si on regardait la famille) ; environ 4,3 problèmes sur 5 par série.
- Nouvelle formulation : 33 modèles, dont 15 sur des offres, environ 2,2 par série de 5 (simulation). 13 nouveaux problèmes (durées, multiples et diviseurs par listes courtes, ressource limitante, quantité à retrouver) ; question 5 de P9-M04 et P9-M05 réécrite ; 6 doublons retirés du tirage mais gardés pour les anciennes séries ; nouvelle famille F9 « Multiples et diviseurs ».
- Relance des exercices ciblés au N9 : même raisonnement, les mêmes problèmes peuvent revenir avec d'autres nombres. En N7-N8, la règle « d'abord des problèmes nouveaux » ne change pas.
- Rédaction : le « Nouveau défi » contient toujours la consigne, et la question 5 seulement la question ; une réponse reprise est citée avec sa valeur (« 340 kg (réponse 1) : 340 ÷ 4 = 85 kg ») ; dans « L'impression du journal », on calcule chaque quantité, puis la différence.
- Raison : une série de N9 répétait le même type de fin ; un élève doit rencontrer plusieurs raisonnements.
- Validation : Amor, le 25/12/2026 : « Oui, tout le plan » (carte), « Mêmes problèmes, autres nombres » (carte sur la relance), puis « oui d'accord pour la fusion » après ses essais sur Streamlit. La présentation du « Nouveau défi », les accords et les renvois aux réponses ont été corrigés à l'initiative de Claude pendant ces essais.
- Conséquences code et tests : `banque_n9_varies.py`, `banque_priorites.py` (`CAPACITES`), `mathicap_familles.py`, `mathicap_competences.py`, `mathicap_unites.py`, `app.py` ; `test_n9_varies_20261225.py` recalcule les réponses des nouveaux modèles à partir de l'énoncé ; 378 tests réussis.
- Mise en œuvre : faite, PR 31 fusionnée dans `main` le 25/12/2026 (9d7a30b).

### 2026-12-25 — Diagnostic N6-N9 allégé et mis en service
- Document : progression/REGLES_PROGRESSION_DIAGNOSTIC.md (§ 12, § 5.4, § 5.5, § 8.1), POINTS_OUVERTS (D5, D6, D7, D10), FEUILLE_DE_ROUTE (2b), ARCHITECTURE_MODULES, README.
- Règle ou décision : remplace la fenêtre de 6 problèmes de l'entrée du 24/12. Le reste de cette entrée est gardé.
- Ancienne formulation : au moins 80 % sur les 6 derniers problèmes ; difficulté répétée à partir de 5 questions et 3 erreurs ; pas de condition sur la dernière question.
- Nouvelle formulation : N6 = 5 problèmes, 16/20, dernière question juste 4 fois sur 5, règle par notion inchangée ; N7 = 4 problèmes, 13/16 ; N8 et N9 = 4 problèmes, 16/20 ; dernière question juste 3 fois sur 4 ; difficulté répétée = au moins 3 questions du même type, 2 erreurs et 50 % d'erreurs. Conseil plus court : ce qui va bien, la priorité, quoi revoir, quoi faire. Passage rapide refusé.
- Raison : 6 problèmes étaient trop longs ; la dernière question évite de passer avec les seules questions simples ; avec 4 problèmes, l'ancien seuil de 3 erreurs ne repérait presque plus rien.
- Validation : Amor, le 25/12/2026, « je suis d'accord » (règles), « oui » (texte du conseil), « oui Retoucher puis fusionner » (fusion).
- Conséquences code et tests : module `mathicap_problemes.py` ; audit N6-N9 (12 anomalies corrigées, règles inchangées) ; 357 tests réussis ; essai d'Amor sur Streamlit avec la vraie base.
- Mise en œuvre : faite, PR 29 fusionnée dans `main` le 25/12/2026 (7584604). Point de recul : `sauvegarde/avant-diagnostic-n6-n9-20261224`.

### 2026-12-24 — Diagnostic N6-N9
- Document : progression/REGLES_PROGRESSION_DIAGNOSTIC.md (§ 12, § 5.4, § 8.1), POINTS_OUVERTS (D5 à D10).
- Règle ou décision : conseil N6-N9 à ≥ 80 % sur les 6 derniers problèmes, difficultés cherchées sur ces 6 ; première réponse vérifiée comptée, problème incomplet « à terminer », case vide non réussie mais pas signalée après une question ratée ; N6 : 5 notions à tour de rôle, notion jugée sur son dernier problème (2/4 signalé, deux fois bloque ; 0-1/4 bloque jusqu'à un 3/4) ; pas de Défi en N6-N9 ; ciblés N7-N9 = 3 problèmes au même raisonnement.
- Ancienne formulation : 80 % sur tout l'historique ; difficultés sur 12 problèmes ; correction ouverte = problème écarté ; N6 : notion à 50 % d'erreurs dès 4 questions bloque.
- Raison : un élève qui baisse doit consolider, un élève qui progresse ne doit pas porter ses erreurs anciennes ; règle simple à expliquer (remplace la pondération).
- Validation : Amor, le 24/12/2026, « oui tu peux coder », avec une copie de la version actuelle comme point de recul (branche sauvegarde/avant-diagnostic-n6-n9-20261224).
- Conséquences code et tests : PR 29 (brouillon), non testée par Amor, non fusionnée.

### 2026-12-24 — Pondération abandonnée en N1-N5
- Document : progression/REGLES_PROGRESSION_DIAGNOSTIC.md (§ 5.4, § 8.1), POINTS_OUVERTS (D5), FEUILLE_DE_ROUTE (2b).
- Règle ou décision : pas de pondération du diagnostic en N1-N5 ; N6-N9 : question ouverte, à trancher avec leur diagnostic (piste : « tes 20 dernières questions »).
- Ancienne formulation : principe validé le 3/12 (20 premières ×1, puis jusqu'à ×2 sur 80 questions), formule non validée.
- Nouvelle formulation : abandonnée en N1-N5 ; le Défi de passage (8/10) permet à un élève qui progresse de passer tout de suite.
- Raison : servirait rarement (5-6 exercices suffisent), corrige trop peu (8/20 puis 18/20 : 65 % → ~70 %, seuil 80 %), difficile à expliquer.
- Validation : Amor, le 24/12/2026, « oui ».
- Conséquences code et tests : aucune (la pondération n'avait jamais été codée).

- 2026-12-24 (soir) — Validé par Amor et mis en œuvre : parenthèses dans « comparer » N5 ; « Rappel » dans les corrections N2 à chiffre caché ; N1 division euclidienne inchangée (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-24 (soir) — Audit N1-N5 demandé par Amor, mis en œuvre : un Défi raté ne contredit plus des séries déjà suffisantes ; « À surveiller » gardé avec une notion ratée à deux Défis (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-24 — Demandé par Amor (test) et mis en œuvre : même suite après un Défi raté sur toutes les pages ; taux des séries cité seulement s'il y a des séries classiques (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-24 — Demandé par Amor (test) et mis en œuvre : entraînement après Défi mélangé, notion réussie à 3/4 de ses questions (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-23 — VALIDÉ (Amor, maquette) et mis en œuvre : Ma progression écrit les unités (« 14 exercices sur 16 », « 45 questions sur 56 »), l'origine des questions (exercices, Défi avec son résultat) et le détail des exercices enregistrés (Défi, entraînement, ciblés, séries) ; liste des séries : « Exercices ciblés » ; corrections des multiples N1 avec « Rappel : les multiples de k sont les nombres de la table de k » (Amor préfère les corrections qui rappellent le cours).

- 2026-12-23 — VALIDÉ (Amor, après son test) et mis en œuvre : en N1-N5, les 3 exercices ciblés sont mélangés sur les notions à retravailler (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-23 — VALIDÉ (Amor) et mis en œuvre : exercices mélangés N1-N5 (4 notions par exercice, à tour de rôle), niveau suivant après 2 questions par notion en N1-N2 et 4 en N3-N5, notion faible N1-N2 (0/2 bloque, 1/2 signalé), « Défi rattrapé » (Défi ≥ 60 % + entraînement réussi = niveau validé), 2e échec de suite = Défi après entraînement réussi sur les notions ratées (REGLES_PROGRESSION_DIAGNOSTIC § 11 sexies).

- 2026-12-23 — Mis en œuvre (audit d'Amor) : explications Défi / séries, présentation du Défi, conseil identique Mon profil / Mes séries, correctif exercice similaire division euclidienne (REGLES_PROGRESSION_DIAGNOSTIC § 11 quinquies).

- 2026-12-22 — VALIDÉ (Amor, 1a 2a 3a) et mis en œuvre : notion ratée à deux Défis réussis = entraînement obligatoire pour valider le passage (REGLES_PROGRESSION_DIAGNOSTIC § 11 quinquies).

- 2026-12-22 — Mis en œuvre (test d'Amor) : entraînement facultatif après un Défi réussi ; message de fin aussi quand un exercice d'entraînement est raté (passage maintenu si le Défi est réussi) (REGLES_PROGRESSION_DIAGNOSTIC § 11 quinquies).

- 2026-12-22 — VALIDÉ (Amor) et mis en œuvre : Défi raté → « retente ta chance demain avec un nouveau Défi » ; liste des séries marque les Défis et les entraînements après Défi (REGLES_PROGRESSION_DIAGNOSTIC § 11 quinquies).

### 2026-12-22 — N1-N5 : règle allégée et Défi de passage
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11 quinquies.
- Règle ou décision : « niveau suivant » si 80 % et chaque notion vue dans au moins un exercice (plus de condition de jours) ; Défi de passage par niveau (1 question par notion, réussi à 80 %, un par jour, correction après vérification), qui sert aussi de test de départ.
- Ancienne formulation : (§ 11 quater, 21/12) 8 questions par notion et 2 jours différents.
- Raison : critique d'Amor (risque d'ennui : environ 120 exercices et 2 jours par niveau) ; notions presque identiques de N1 à N5.
- Validation : Amor, le 22/12/2026 (« Oui, ça me convient », puis « je suis tes recommandations » : 1a, 2a, 3a, 4a et règle allégée).
- Conséquences code et tests : mathicap_defi.py (nouveau), mathicap_adaptatif.py, mathicap_tableau_bilan.py, mathicap_cours_qcm.py, app.py ; test_defi_passage_20261222.py.
- Mise en œuvre : branche de test (PR #26), à fusionner après le test d'Amor.

### 2026-12-21 — Tirage à tour de rôle d'après l'historique (N1-N5) et 0/0 dans le bilan
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11 quater.
- Règle ou décision : les opérations (N1-N2) et les sous-chapitres (N3-N5) sortent à tour de rôle d'après les séries enregistrées de l'élève (le moins tiré d'abord), même après une reconnexion ; dans « Réussite par opération / par notion », les notions pas encore travaillées apparaissent avec 0/0, dans l'ordre du cours, et le tableau s'affiche en entier.
- Ancienne formulation : rotation gardée dans la session seulement (repartait à zéro à chaque reconnexion) ; tableau limité aux notions vues, par ordre alphabétique.
- Raison : test d'Amor du 21/12/2026 (captures N2 : certaines opérations sorties bien plus souvent que d'autres).
- Validation : demande d'Amor, le 21/12/2026.
- Conséquences code et tests : app.py, banque_n1_n6.py, banque_n1_competences.py, banque_n2_competences.py, mathicap_tableau_bilan.py ; test_tirage_tour_de_role_20261221.py, test_notions_0_0_20261221.py.
- Mise en œuvre : branche de test (PR #26), à fusionner après le test d'Amor.

### 2026-12-21 — N1-N5 : couverture du niveau avant « niveau suivant »
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11 quater.
- Règle ou décision : en plus de 80 % sans notion faible bloquante, chaque notion vue sur au moins 8 questions et des exercices sur au moins 2 jours différents ; sinon « niveau à compléter » avec ce qui reste nommé.
- Ancienne formulation : (§ 11) 20 questions, 80 % et aucune notion faible bloquante suffisaient.
- Nouvelle formulation : voir § 11 quater.
- Raison : question d'Amor (8 à 10 exercices suffisent-ils ?) ; la simulation montre un conseil possible dès 5 exercices, avec la moitié des opérations de N1 jamais vues.
- Validation : Amor, le 21/12/2026 (« je suis tes recommandations » : 1a, 2a, 3a).
- Conséquences code et tests : mathicap_adaptatif.py, mathicap_tableau_bilan.py ; test_couverture_n1_n5_20261221.py.
- Mise en œuvre : commit 778dc68 sur la branche de test (PR), à fusionner après le test d'Amor.

### 2026-12-20 — N1-N5 : première réponse de chaque case (après test)
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11 ter.
- Règle ou décision : première réponse de chaque case, vérifiée avant la correction ; symbole ○ pour une case vide ; détail d'un exercice ; sous-titre.
- Ancienne formulation : (§ 11 bis) une case vide à la première vérification reste non réussie.
- Nouvelle formulation : voir § 11 ter.
- Raison : test d'Amor (S2 Ex1 : Q3 et Q4 laissées vides, puis remplies justes avant la correction, comptées fausses).
- Validation : Amor, le 20/12/2026 (« 1 oui je valide », « les trois … je suis d'accord »).
- Conséquences code et tests : app.py, mathicap_tableau_bilan.py ; test_avant_correction_n1_n5_20261220.py.
- Mise en œuvre : commit sur la branche de test (PR #24), à fusionner après le test d'Amor.

### 2026-12-20 — N1-N5 : réponses avant correction, règle intermédiaire, bilan plus clair
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11 bis.
- Règle ou décision : en N1-N5, les réponses écrites avant l'ouverture de la correction et celles d'une première vérification incomplète comptent (case vide = fausse) ; règle intermédiaire pour la notion faible ; présentation du bilan.
- Ancienne formulation : exercice exclu dès la correction ouverte ou la vérification incomplète ; toute notion faible bloquait (règle du 20/12 matin).
- Nouvelle formulation : voir § 11 bis.
- Raison : questions indépendantes en N1-N5 ; éviter qu'un seul exercice à 2/4 retienne un bon élève.
- Validation : Amor, le 20/12/2026 (choix a ; points 1a, 1c, 1d, 1e, 1f, 2 « règle intermédiaire », 4, 5 ; 1b choix A).
- Conséquences code et tests : app.py, mathicap_adaptatif.py, mathicap_tableau_bilan.py ; test_avant_correction_n1_n5_20261220.py.
- Mise en œuvre : commit db6e4ed sur la branche de test, à fusionner après le test d'Amor.

### 2026-12-20 — Diagnostic N1-N6 : seuil, notions faibles, opérations N1-N2
- Document : [règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 11.
- Règle ou décision : conseil seulement à partir de 20 questions autonomes ; notions faibles repérées sur tout l'historique du niveau ; faible = au moins 4 questions et au moins 50 % d'erreurs ; une notion faible empêche le conseil « niveau suivant » ; opérations N1-N2 affichées ; pondération reportée à un lot séparé.
- Ancienne formulation : (code) conseil dès 10 questions ; notion faible = au moins 5 questions et 3 erreurs, sur les 12 derniers exercices.
- Nouvelle formulation : voir § 11.
- Raison : évaluation du 20/12 : une notion réussie 1 fois sur 4 restait cachée et l'appli conseillait de monter (26 cas sur 180) ; texte du conseil contradictoire.
- Validation : Amor, le 20/12/2026, en suivant les recommandations C1 b, C2 b, C3 a, C4 b, C5 c.
- Conséquences code et tests : mathicap_adaptatif.py, mathicap_tableau_bilan.py ; test_diagnostic_n1_n6_20261220.py.
- Mise en œuvre : commit ac1c5dd sur la branche de test, à fusionner après le test d'Amor.

### 2026-12-20 — Tirage N1/N2 : un sac par niveau
- Document : — (correction de bug).
- Règle ou décision : N1 et N2 ont chacun leur propre sac de tirage en rotation.
- Ancienne formulation : clé commune « competences » (KeyError si N1 puis N2 dans la même session).
- Nouvelle formulation : clés « N1 … » et « N2 … » ; un élément étranger au sac est ignoré.
- Raison : bug trouvé le 20/12 et reproduit par Amor.
- Validation : Amor, le 20/12/2026 (« il faut le corriger, vas y », puis « test ok, tu peux fusionner »).
- Conséquences code et tests : banque_n1_n6.py, banque_n1_competences.py, banque_n2_competences.py ; test_sac_n1_n2_20261220.py.
- Mise en œuvre : faite (PR #22, 36f9124).

### 2026-12-18 — Reste imposé difficile au N5
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) § 10, point 6.
- Règle ou décision : la version facile du reste imposé (3 et 5, reste 2) est au N4 ; le N5 reçoit une version difficile : deux diviseurs à 2 chiffres ayant un diviseur commun, nombres plus grands, bornes variées.
- Ancienne formulation : N5-EUC-G8 (petits nombres) au N5.
- Nouvelle formulation : N4-EUC-G14 (facile) au N4, N5-EUC-G12 (difficile) au N5.
- Raison : test d'Amor du 18/12 (« l'exercice de ce type mais plus difficile n'apparaît pas en N5 »).
- Validation : Amor, le 18/12/2026, par message dans le projet.
- Conséquences code et tests : `banque_n5.py` (`euc5_reste_commun_grand`), `test_n5_lot_20261218.py` (PR #20).
- Mise en œuvre : en test (PR #20)

### 2026-12-18 — Plan du N5 et « trois critères » liés au N4
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) § 10.
- Règle ou décision : N5 = 2 calculs + 1 trou à 5 opérations + 1 erreur/comparer ; 5 ou 6 opérations hors trou, crochets ; Distributivité sans N5-DIS-G1 à G3 ; Division euclidienne : diviseur commun, trois nombres dont deux liés, reste imposé ; N4 : trois nombres parfois liés.
- Ancienne formulation : N5 inchangé depuis le lot 5 (anciens modèles).
- Nouvelle formulation : voir § 10.
- Raison : progression N4 → N5 et remarque d'Amor sur les nombres divisibles par trois nombres.
- Validation : Amor, le 18/12/2026 (« prépare le N5 … », « ok, je verrai les exercices de test »).
- Conséquences code et tests : `banque_n5.py`, `banque_trous.py`, `banque_n4.py`, `test_n5_lot_20261218.py` (PR #20).
- Mise en œuvre : en test (PR #20)

### 2026-12-18 — Trou sous 3 formes en N3-N4, nouveaux types au N4
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) § 9.
- Règle ou décision : en N3-N4, le trou prend 3 formes à tour de rôle ; N4 : diviseur commun, multiple commun, frise, quotient donné, « trois critères » à bornes variées ; phrase à traduire et enchaînement d'opérations à juger sur exemples.
- Ancienne formulation : programme de calcul seul en N3-N4 (17/12).
- Nouvelle formulation : voir § 9.
- Raison : test d'Amor du 18/12 (programme trop fréquent, doublons et manque de variété en Division euclidienne N4) et comparaison avec le manuel Nathan.
- Validation : Amor, le 18/12/2026 (« A », « 1, 2, 3 ok », « 4 et 5 … il faut voir les exercices », « ne pas se limiter au plus grand nombre à 3 chiffres »).
- Conséquences code et tests : `banque_trous.py`, `banque_n4.py`, tests trous et N4 (PR #19).
- Mise en œuvre : en test (PR #19)

### 2026-12-17 — Questions à trou de N1 à N4 et nombre d'opérations
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) § 8.
- Règle ou décision : une question à trou par exercice de calcul (1 opération en N1, 2 en N2, programme de calcul de 3 étapes en N3, de 4 étapes en N4) ; hors trou, 3 ou 4 opérations en N4, 5 ou 6 en N5.
- Ancienne formulation : « N1 à N3 inchangés, nouveaux styles en N4 et N5 » (même jour, plus tôt).
- Nouvelle formulation : voir § 8 ; les compétences de N1 à N3 restent, une question à trou s'y ajoute.
- Raison : test du N4 par Amor (trous jugés hors programme sous forme d'égalité, nombre d'opérations de 3 à 6).
- Validation : Amor, le 17/12/2026, par messages dans le projet (« ajoute trou a une opération par exercice dans le n1, 2 opérations en n2… », « Nombre d'opérations ; 3,4 en n4 et 5, 6 et plus en n5 », « je suis ta recommandation », programme de calcul).
- Conséquences code et tests : `banque_trous.py`, `banque_n4.py`, `test_trous_20261217.py` (PR #19).
- Mise en œuvre : en test (PR #19, branche de test), N5 à faire

### 2026-12-16 — Objectifs N2 à N5 validés
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) § 4 et § 7.
- Règle ou décision : N2 à N5 validés tels que proposés plus bas (même jour). Réponse « oui » aux 4 questions : N2 = une seule opération par exercice comme en N1, avec plus de difficulté ; N3 à N5 par partie, questions mélangées ; Priorités avec au moins une opération de plus ; anciens N1 et 3 modèles faciles de Distributivité N5 repris en N2 s'ils ont un piège, sinon retirés.
- Ancienne formulation : entrée « Objectifs des niveaux N1 à N5 » ci-dessous (N2 à N5 proposés).
- Nouvelle formulation : N2 à N5 validés.
- Raison : réponse d'Amor.
- Validation : Amor, le 16/12/2026, par message dans le projet (« En N2, une seule opération par exercice, comme en N1 >> avec + de difficulté. oui pour les 4 questions »).
- Conséquences code et tests : lot N2 (écarts E1 à E4 et E6), puis petit lot N3 à N5 (E5).
- Mise en œuvre : à faire

### 2026-12-16 — Objectifs des niveaux N1 à N5 (N1 validé, N2 à N5 proposés)
- Document : [objectifs N1 à N5](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) (nouveau).
- Règle ou décision : N1 = une compétence par exercice (10 compétences), au plus 2 opérations du même type (Priorités : 2 différentes), entiers < 100 et décimaux à 1 chiffre, pas de Distributivité, une courte méthode dans chaque correction (« chaque chiffre se décale de N rangs », « on divise sans la virgule »). Proposé : N2 = la même compétence avec un piège ; N3 = deux opérations différentes ; N4 = calcul composé court ; N5 = calcul composé long avec crochets ; Priorités toujours au moins une opération de plus ; statistique par compétence en N1 et N2, par partie de N3 à N5.
- Ancienne formulation : référentiel N1 à N9 § 2 (grille) et règle du 5/12 (questions mélangées de N1 à N5).
- Nouvelle formulation : voir le document ; la grille du 2/12 est conservée et précisée, la règle du 5/12 reste valable de N3 à N5.
- Raison : demande d'Amor du 16/12 (fixer les objectifs pour planifier le travail et garder une progression nette entre niveaux).
- Validation : N1 validé par Amor les 7/12 et 16/12/2026 (test Streamlit) ; N2 à N5 **non validés**.
- Conséquences code et tests : écarts E1 à E6 listés dans le document ; lot N2 puis petit lot N3 à N5, après validation.
- Mise en œuvre : N1 faite (PR #13, `main` 6a40ef1) · N2 à N5 à faire

### 2026-12-03 — Pondération : principe confirmé, formule à proposer
- Document : [règles de progression](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) § 5.4 ; [points ouverts](POINTS_OUVERTS.md) D5.
- Règle ou décision : le principe (×1 sur les 20 premières questions, coefficient croissant jusqu'à ×2 dans une fenêtre de 80, fenêtre glissante, historique conservé) est confirmé ; la formule exacte n'est pas validée.
- Ancienne formulation : —
- Nouvelle formulation : inchangée ; constat ajouté : non appliquée dans le code (taux non pondéré dans `mathicap_adaptatif.py`).
- Raison : rappel transmis par Amor (réponse de ChatGPT) le 3/12/2026.
- Validation : principe validé ; **formule non validée**. Consigne d'Amor : développer et faire valider la formule plus tard, après la fin de N1–N6.
- Conséquences code et tests : aucune pour l'instant.
- Mise en œuvre : à faire (étape 2).

### 2026-12-03 — Chapitre 1 complet d'abord ; le dépôt fait foi pour le N1–N9
- Document : [feuille de route](FEUILLE_DE_ROUTE.md) § 1 ; [référentiel N1–N9](pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md).
- Règle ou décision : (D1) les 5 modules du chapitre 1 sont terminés avant le chapitre 2 ; (D2) le fichier du dépôt fait foi pour le référentiel N1–N9, le document Claude Docs devient une archive.
- Ancienne formulation : D1 et D2 « proposés ».
- Nouvelle formulation : validés.
- Raison : réponse d'Amor aux deux premières décisions.
- Validation : Amor, 3/12/2026, en conversation (« oui »). Priorité fixée : terminer N1–N6 avant de reprendre les modules.
- Conséquences code et tests : aucune. Renvoi du guide V2 § 13 vers le dépôt à faire au lot 5.
- Mise en œuvre : sans objet.

### 2026-12-03 — Création du référentiel documentaire central
- Document : `docs/referentiel/` (README, CHANGELOG, feuille de route, points ouverts, structure de référence, référentiel N1–N9, règles de progression, carte des modules, règles de travail).
- Règle ou décision : un dossier unique fait autorité ; la règle validée guide le code.
- Ancienne formulation : règles réparties entre `HANDOFF.md`, le guide V2, un document Claude Docs et les conversations.
- Nouvelle formulation : voir le [README](README.md).
- Raison : demande d'Amor du 3/12/2026 (mémoire officielle et durable du projet).
- Validation : **proposée** — en attente de la relecture d'Amor et de son accord pour fusionner la branche documentaire.
- Conséquences code et tests : aucune. Aucun fichier de l'application ni de la banque modifié.
- Mise en œuvre : sans objet.

### 2026-12-03 — Règles de progression, diagnostic autonome et conseils pédagogiques
- Document : [progression/REGLES_PROGRESSION_DIAGNOSTIC.md](progression/REGLES_PROGRESSION_DIAGNOSTIC.md).
- Règle ou décision : document de référence d'Amor regroupant les règles **validées avant le 3/12** (dates exactes non retrouvées) : deux indicateurs séparés (« Exercices travaillés », « Réussite autonome ») ; diagnostic par chapitre **et** niveau ; minimum de 20 questions autonomes ; seuil de 80 % ; pondération sur une fenêtre glissante de 80 questions (×1 puis jusqu'à ×2) ; conseil seulement, jamais de montée automatique ; N9 sans N10 ; problèmes N7–N9 traités en bloc ; bouton d'entraînement ciblé seulement si difficulté répétée (option C) ; suppression d'une série = disparition de ses statistiques.
- Ancienne formulation : critère « trois séries » pour le passage de niveau.
- Nouvelle formulation : nombre de questions autonomes évaluées (minimum 20).
- Raison : le nombre de séries n'est pas un critère fiable.
- Validation : Amor, document transmis le 3/12/2026 (« prends note, ne change rien »). Six points restent **à confirmer** (D5 à D10 des [points ouverts](POINTS_OUVERTS.md)).
- Conséquences code et tests : 7 écarts constatés (§ 8.1 du document), dont la pondération absente et le seuil de 10 questions en N1–N6.
- Mise en œuvre : **partielle** (étape 2 de la feuille de route).

### 2026-12-02 — « Voir la correction » reste accessible avant la vérification
- Document : règles de progression (§ 4.3) ; comportement de l'application.
- Règle ou décision : le bouton reste disponible avant toute vérification ; l'exercice consulté est exclu de la réussite autonome.
- Ancienne formulation : — (question posée par Claude).
- Nouvelle formulation : pas de changement.
- Raison : choix d'Amor.
- Validation : Amor, 2/12/2026, en conversation.
- Conséquences code et tests : aucune. Idée liée en attente (D16) : enregistrer les réponses justes données avant la consultation.
- Mise en œuvre : sans objet.

### 2026-12-02 — Lot 2 N1–N6 : Décimaux et Division par un décimal
- Document : [référentiel N1–N9](pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md) § 4 ; guide V2 § 13.3.
- Règle ou décision : 37 gabarits ; décimaux tirés en centièmes entiers ; Priorités N1 sans quatre nombres identiques ; plus aucune case `number_input` en N1–N6.
- Ancienne formulation : point décimal et résultats négatifs possibles.
- Nouvelle formulation : conforme au référentiel.
- Raison : référentiel N1–N9 validé.
- Validation : Amor, après test Streamlit, 2/12/2026.
- Conséquences code et tests : `banque_n1_n6.py`, `test_lot2_decimaux_division_20261202.py`, audit `docs/production/audits/lot2_n1n6_20261202/`.
- Mise en œuvre : faite (PR #7, commit `5135752`).

### 2026-12-02 — Lot 1 N1–N6 : Priorités opératoires
- Document : référentiel N1–N9 § 4 ; guide V2 § 13.3.
- Règle ou décision : module `banque_n1_n6.py`, 18 gabarits, 4 questions par exercice, saisie par `mathicap_saisie.py`.
- Ancienne formulation : gabarits dans `app.py`, une case par exercice, résultats négatifs en N3 (40 %).
- Nouvelle formulation : conforme au référentiel.
- Raison : référentiel N1–N9 validé.
- Validation : Amor, après test Streamlit (N1 à N6, « Ma progression »), 2/12/2026.
- Conséquences code et tests : `test_lot1_n1_n6_priorites_20261202.py`, audit `docs/production/audits/lot1_n1n6_20261202/`.
- Mise en œuvre : faite (PR #6, commit `d1291ef`).

### 2026-12-02 — Cases jumelles pour la division euclidienne
- Document : référentiel N1–N9 § 3 B ; guide V2 § 13.2.
- Règle ou décision : quotient + reste = une seule question, juste seulement si les deux sont justes ; correction case par case ; case vide = « Réponse manquante » ; saisie illisible = blocage ; diagnostic sur la division entière.
- Ancienne formulation : — (nouvelle règle).
- Nouvelle formulation : ci-dessus.
- Raison : garder « une question = une case » tout en permettant la division euclidienne.
- Validation : Amor, 2/12/2026.
- Conséquences code et tests : lot 3 (affichage, notation, regroupement par métadonnée `question`).
- Mise en œuvre : **à faire** (lot 3).

### 2026-12-02 — Référentiel N1 à N9 du chapitre 1 et ses 5 points
- Document : [pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md](pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md).
- Règle ou décision : N1–N3 calcul pur ; N4–N5 calculs composés ; N6 problèmes simples sans mélange ; 4 questions (cases) de N1 à N7, 5 en N8–N9 ; difficulté croissante aussi de Q1 à Q4 ; au moins 3 gabarits par case ; réponses numériques seulement ; vérifier le programme de 5e avant le lot 3 ; Priorités en premier ; texte « Je m'entraîne » = « Calculs composés et problèmes simples — niveaux 4 à 6 » ; anciennes séries non recalculées.
- Ancienne formulation : N1–N6 sans rôle précis par niveau, nombre de cases variable (inventaire du 2/12).
- Nouvelle formulation : ci-dessus.
- Raison : progression plate et défauts relevés par l'inventaire N1–N6.
- Validation : Amor, 2/12/2026 (découpage, puis les 5 points).
- Conséquences code et tests : lots 1 à 5.
- Mise en œuvre : **partielle** (lots 1 et 2 faits).

### 2026-12-02 — Structure pédagogique de référence (5 modules)
- Document : [pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md](pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md).
- Règle ou décision : Cours, QCM, Exercices, Fiche de révision, Évaluation chronométrée, dans cet ordre ; navigation libre ; modules non fusionnés ; durée et nombre de questions de l'évaluation non fixés.
- Ancienne formulation : — (formalisation).
- Nouvelle formulation : voir le document.
- Raison : fixer le parcours de l'élève avant toute réorganisation.
- Validation : Amor, document fourni le 2/12/2026 (PDF).
- Conséquences code et tests : écarts listés dans la [feuille de route](FEUILLE_DE_ROUTE.md) § 2.
- Mise en œuvre : **partielle** (fiche et évaluation absentes).

### 2026-12-02 — Notification courte pour une saisie illisible
- Document : guide V2 § 11.1.
- Règle ou décision : message « Écris seulement un nombre, ou laisse la case vide. », identique pour l'exercice principal et l'exercice similaire.
- Ancienne formulation : message plus long.
- Validation : Amor, 2/12/2026.
- Conséquences code et tests : `test_notification_saisie_20261202.py`.
- Mise en œuvre : faite (PR #4).

### 2026-12-02 — Familles de raisonnement (lot C)
- Document : guide V2 § 12.
- Règle ou décision : 8 familles (F1 à F8) ; au plus 2 exercices d'une même famille dans une série de 5 ; l'historique de l'élève reste prioritaire. Ajustement : « lots entiers + comparaison A/B » = F3 (P8-M04 passe de F4 à F3).
- Ancienne formulation : aucune règle de variété du raisonnement.
- Validation : Amor, 2/12/2026, après test N7, N8, N9.
- Conséquences code et tests : `mathicap_familles.py`, sélecteur dans `app.py`, `test_lotC_familles_20261202.py`.
- Mise en œuvre : faite (PR #3).

### 2026-12-02 — Écriture des nombres, euros, unités et accords
- Document : guide V2 § 11.2 et § 11.3.
- Règle ou décision : montant entier sans « ,00 » (15 €), même à côté de centimes ; montant décimal à 2 décimales (0,60 €) ; espace des milliers (19 600) ; « 1.000 » refusé comme ambigu ; dictionnaire des unités ; accord au singulier après « 1 ».
- Ancienne formulation : « 15,00 € », « 19600 », « 1 fanions ».
- Validation : Amor, 2/12/2026, après test Streamlit.
- Conséquences code et tests : `mathicap_format.py`, `mathicap_unites.py`, `mathicap_accord.py` ; tests lot 4 bis et 4 ter.
- Mise en œuvre : faite (PR #2).

### 2026-12-02 — Pas de résultat négatif au chapitre 1
- Document : guide V2 § 11.4.
- Règle ou décision : aucune réponse attendue négative ; dans les corrections, comparer puis soustraire le plus petit du plus grand. P9-M12 : tirages à bénéfice négatif régénérés (0 € admis).
- Validation : Amor, 2/12/2026.
- Mise en œuvre : faite (PR #2).

### 2026-12-02 — Lecture unique des saisies et saisie illisible
- Document : guide V2 § 11.1 ; règles de progression § 3.3 et § 4.3.
- Règle ou décision : `mathicap_saisie.py` est la seule règle de lecture des nombres. Une saisie illisible (« d ») bloque la vérification et **rien n'est compté** (score, diagnostic, réussite autonome, Supabase). Dans l'activité (« Exercices travaillés »), la case compte comme remplie. Une case vide donne « Réponse manquante » et compte comme non réussie.
- Ancienne formulation : plusieurs conversions dispersées ; saisie non numérique comptée fausse.
- Raison : cohérence entre exercice principal, exercice similaire et diagnostic.
- Validation : Amor, 2/12/2026 (le comptage dans l'activité est son choix : ne pas changer).
- Mise en œuvre : faite (PR #2, PR #4).

### 2026-12-01 — Arbitrages pédagogiques du lot 3 (problèmes N7–N9)
- Document : `HANDOFF.md` § 14.
- Règle ou décision : P8-M24 Q5 « Combien de minutes resteront… ou manqueront… » (réponse positive) ; P7-M09 Q4 « Combien de pièces lui manque-t-il… » ; aucune forme « signé(e) » dans les questions ; annotations P8-M03 Q1–Q3 en R, P8-M15 Q5 en B.
- Validation : Amor, 1/12/2026.
- Mise en œuvre : faite (PR #2).

### 2026-12-01 — Clôture du chapitre 1 (N7–N9) et capitalisation V2
- Document : `HANDOFF.md` § 12 ; guide maître V2.
- Règle ou décision : banque de 76 modèles (26/24/26) validée ; exercices similaires pour les 76 modèles ; guide V2 et kit de production pour les chapitres suivants ; pas de reclassement rétroactif des modèles validés.
- Validation : Amor, 1/12/2026 (« test ok »).
- Mise en œuvre : faite (commits `54ec7f8`, `9f6d812`).

### 2026-11-20 — Référentiel de difficulté V3.1-E (nouveaux modèles uniquement)
- Document : `HANDOFF.md` § 5.4 ; guide V2 § 1.
- Règle ou décision : 5 dimensions descriptives (P, S, C, D, E), marqueurs B, G, X ; aucune pondération numérique ; pas de reclassement des modèles existants.
- Validation : Amor, 20/11/2026.
- Mise en œuvre : sans objet (référentiel de conception).
