# MathiCap — Feuille de route

| Champ | Valeur |
|---|---|
| Statut | **Proposé** (en attente de validation par Amor) |
| Version | 1.0 |
| Date | 3 décembre 2026 (état de `main` au commit `5135752`) |
| Rôle | Ordre des travaux, de l'état actuel jusqu'à un MathiCap complet ; suivi de l'avancement |
| Sources | [Structure pédagogique de référence](pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md) (point de départ) · [Règles de progression et de diagnostic](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) · état des lieux du 2/12/2026 (repris en § 2) · [Référentiel N1 à N9](pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md) · [HANDOFF.md](../../HANDOFF.md) § 8, 9 et 11 · [Guide maître V2](../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) |
| Remplace | Une fois validée, elle remplace la feuille de route de `HANDOFF.md` § 9 (écrite le 1/12/2026, avant la structure pédagogique de référence) |

## 1. Principes

1. **La structure pédagogique est le point de départ.** Les 5 modules restent dans l'ordre Cours, QCM, Exercices, Fiche de révision, Évaluation chronométrée, avec une navigation libre. Aucun module n'est fusionné, simplifié ou supprimé.
2. **Ordre du parcours élève ≠ ordre de développement.** L'élève voit toujours les 5 modules dans l'ordre de la référence. L'ordre des travaux ci-dessous dit seulement ce qu'on construit d'abord. Exemple : on termine les exercices du chapitre 1 (déjà en cours) avant d'écrire sa fiche de révision, mais la fiche apparaîtra bien après les exercices dans le menu.
3. **Chapitre 1 complet d'abord.** Le chapitre 1 sert de modèle : ses 5 modules sont terminés et validés avant de lancer le chapitre 2. *(Validé par Amor le 3/12/2026.)*
4. **Rien de ce qui est validé n'est refait** sans raison démontrée : banque N7–N9, lots 1 et 2 de N1–N6, saisie, familles, conventions d'écriture.
5. **Chaque étape suit les [règles de travail](continuite/REGLES_DE_TRAVAIL.md)** : décision d'Amor, code, tests, audit, test Streamlit, accord, fusion. Puis mise à jour du référentiel et du [CHANGELOG](CHANGELOG.md).

Légende des statuts : ✅ existe et fonctionne · 🔧 existe mais à corriger ou améliorer · 🆕 à développer · ❓ décision d'Amor nécessaire.

## 2. Situation actuelle (état des lieux du 2/12/2026, complété le 3/12)

| Module de la référence | Chapitre 1 (5e) | Chapitres 2 à 14 (5e) | 6e, 4e, 3e |
|---|---|---|---|
| Menu et navigation | ✅ 5 modules dans le bon ordre, navigation libre, page « Parcours conseillé ». ✅ Cartes dans le bon ordre, « Bientôt » sur les rubriques à venir, menu en liens (27/12/2026, PR 36). ✅ Test général : 4 anomalies corrigées, niveau de départ (28/12/2026, PR 44) | — | — |
| 1. Cours | ✅ 5 notions, rubriques Je découvre, Je comprends, Dans la vie quotidienne, À retenir, Erreur à éviter. 🔧 « Un exemple expliqué » s'appelle « Autres exemples guidés » ; rubrique ajoutée « À toi de jouer », gardée. ✅ « À retenir » en exemples chiffrés, lettres pour la distributivité (28/12/2026, PR 42) | 🆕 | 🆕 |
| 2. QCM | ✅ 10 questions, score, correction expliquée. ✅ Calculs vérifiés, doublons retirés, questions variées (27/12/2026, PR 33) | 🆕 | 🆕 |
| 3. Exercices N1–N3, N4–N6 | ✅ Priorités, Décimaux, Division par un décimal au nouveau format (lots 1 et 2). 🔧 Division euclidienne et Distributivité à l'ancien format (lot 3) ; N6 incomplet (lot 4) | 🆕 (le catalogue affiche les chapitres ; certains chemins utilisent une IA non validée ou « Exercices à développer ») | 🆕 bloqué dans l'appli |
| 3. Exercices N7–N9 | ✅ 83 modèles tirés, familles, exercices similaires. ✅ N9 rééquilibré le 25/12/2026 (PR 31) | 🆕 | 🆕 |
| Ma progression, diagnostic | ✅ deux indicateurs séparés, premier résultat immuable, conseil sans montée automatique. 🔧 7 écarts avec les règles validées (pondération, seuil 20 en N1–N6…) ; ❓ 6 points à confirmer | dépend du registre commun | — |
| 4. Fiche de révision | ✅ Cartes mémoire et fiche imprimable (27/12/2026, PR 38) | 🆕 | 🆕 |
| 5. Évaluation chronométrée | ✅ 30 minutes, 20 questions, une par jour (28/12/2026, PR 40). Durée vérifiée avec deux élèves de 5e | 🆕 | 🆕 |
| Hors référence | « Mon Prof IA » (non branché), « Mes séries », « Mon profil » (ancien « Mon espace ») : présents, ne remplacent aucun module | | |

Correction de l'état des lieux du 2/12 : le catalogue compte **14 chapitres** de 5e (et non 10). Les chapitres 2 à 14 n'ont ni cours, ni QCM, ni exercices validés.

## 3. Vue d'ensemble

| Étape | Objectif | Dépend de | Décisions d'Amor avant de coder | Statut |
|---|---|---|---|---|
| 0 | Référentiel documentaire central | — | Validation de ce dossier | En cours |
| 1 | Terminer les exercices du chapitre 1 (lots 3, 4, 5, rééquilibrage N9) | 0 | Programme de 5e (lot 3) ; rééquilibrage N9 | **Fait** (lots 1 à 5 en décembre, rééquilibrage N9 le 25/12/2026, PR 31) |
| 2 | Mettre « Ma progression » et le diagnostic en conformité | 0 ; idéalement 1 | 6 points à confirmer | À faire |
| 3 | Mettre le Cours, le QCM et l'accueil du chapitre 1 en conformité | 0 | « À toi de jouer », formules (D11) | **Fait** (27 et 28/12/2026, PR 33 à 36 et 42) |
| 4 | Créer la fiche de révision du chapitre 1 | 3 | Format et impression | **Fait** (27/12/2026, PR 38) |
| 5 | Créer l'évaluation chronométrée du chapitre 1 | 1, 2 | Durée, nombre et type de questions, lien avec le diagnostic | **Fait** (28/12/2026, PR 40) |
| 6 | Écrire le modèle de « chapitre complet » (guide V3) | 1 à 5 | Validation du guide | **Fait** : [guide](pedagogie/GUIDE_CHAPITRE_COMPLET.md) (29/12/2026, PR 46) |
| 7 | Chapitre 2 « Nombres relatifs », 5 modules | 6 | Périmètre du chapitre | En cours : [cadrage validé](pedagogie/CADRAGE_CHAPITRE2.md) le 29/12/2026 ; lot technique ensuite |
| 8 | Chapitres 3 à 14 de 5e | 7 | Ordre et périmètre de chaque chapitre | À faire |
| 9 | Autres classes, parcours personnalisé, Mon Prof IA | 8 (partiel) | Priorités | Plus tard |
| T | Chantiers techniques transversaux | — | Accès aux consoles | En continu |

## 4. Étapes détaillées

### Étape 0 — Référentiel documentaire central

1. **Objectif.** Un seul endroit où retrouver les règles validées, pour qu'un assistant ou un développeur reprenne le projet sans perdre les décisions.
2. **Éléments.** `docs/referentiel/` : index, historique des décisions, feuille de route, points ouverts, documents de référence.
3. **Dépendances.** Aucune.
4. **Écarts.** Avant : règles dispersées entre `HANDOFF.md`, le guide V2, un document Claude Docs et les conversations ; le document de progression et la structure de référence n'étaient pas dans le dépôt.
5. **Fichiers.** `docs/referentiel/**` uniquement. Aucun fichier de l'application.
6. **Tests.** Liens internes vérifiés par script ; aucun fichier hors `docs/referentiel/` modifié.
7. **Terminé quand.** Amor a validé le dossier, arbitré les points ouverts urgents (D1 à D3) et accepté la fusion dans `main`.

### Étape 1 — Terminer les exercices du chapitre 1 (module 3)

1. **Objectif.** Les 5 parties du chapitre 1 respectent le référentiel N1–N9 : 4 questions par exercice, au moins 3 gabarits par case, difficulté croissante.
2. **Éléments.**
   - *Lot 3* : Division euclidienne (cases jumelles quotient + reste), multiples et diviseurs ; Distributivité (calcul astucieux, factorisation).
   - *Lot 4* : N6 pour les 5 parties (3 gabarits de problèmes simples par partie).
   - *Lot 5* : audit complet (1 000 tirages par gabarit) et mise à jour du guide V2 § 13.
   - *Rééquilibrage N9* : 17 modèles sur 26 portent sur des offres (familles F3 et F7). *Fait le 25/12/2026, PR 31 : 33 modèles, 15 sur des offres.*
3. **Dépendances.** Étape 0 (pour tracer les décisions). Lot 3 avant lot 4 (N6 reprend des problèmes de N4–N5). Lot 5 après 3 et 4.
4. **Écarts.** 34 gabarits au départ, au moins 90 prévus. Division euclidienne et Distributivité encore à l'ancien format (sans cases jumelles). Plus petit multiple commun et plus grand diviseur commun (B, N5) : présence au programme de 5e non vérifiée.
5. **Fichiers.** `banque_n1_n6.py` (gabarits), `app.py` (affichage des cases jumelles), `mathicap_adaptatif.py` (regroupement par métadonnée `question`, à vérifier sans le modifier si possible), nouveaux tests `test_lot3_*.py`, rapports `docs/production/audits/`. Rééquilibrage N9 : `banque_priorites.py` ❓ (banque validée).
6. **Tests.** Aucun négatif, aucun point décimal, aucun doublon, 4 questions par exercice ; cases jumelles juste seulement si les deux justes ; case vide = « Réponse manquante » ; « d » bloque ; suite complète verte ; test Streamlit N1 à N6 avec compte de test.
7. **Terminé quand.** 5 parties × 6 niveaux × 3 gabarits au minimum, audit lot 5 sans échec, test Streamlit et accord d'Amor, guide V2 § 13 à jour.

### Étape 2 — « Ma progression » et diagnostic conformes aux règles validées

1. **Objectif.** Les indicateurs et le conseil appliquent exactement le [document de progression](progression/REGLES_PROGRESSION_DIAGNOSTIC.md).
2. **Éléments.**
   - *2a, décisions (aucun code)* : Amor tranche les 6 points à confirmer (pondération, 5 ou 6 problèmes, vérification incomplète puis complète, texte libre, exercices ciblés, seuils de difficulté). Claude présente d'abord l'audit en 4 parties (A respecté, B écarts, C à confirmer, D plan) demandé au § 9 du document.
   - *2b, code* : seuil de 20 questions en N1–N6 (le code dit 10) ; pondération sur une fenêtre de 80 questions (*abandonnée en N1-N5 le 24/12/2026 ; N6-N9 : remplacée par le conseil sur les derniers problèmes, PR 29 fusionnée le 25/12/2026*) ; minimum N7–N9 selon la décision ; autres corrections décidées.
   - *2c, vérification* : suppression d'une série (plus aucun événement orphelin) ; intitulés exacts.
3. **Dépendances.** Étape 0. Code recommandé après le lot 3 (cases jumelles = questions à plusieurs champs, à tester dans le diagnostic). Les décisions 2a peuvent être prises tout de suite.
4. **Écarts.** Les 7 « points à ne pas laisser passer » du § 8.1 du document de progression.
5. **Fichiers.** `mathicap_adaptatif.py`, `mathicap_tableau_bilan.py`, `mathicap_diagnostic.py`, `app.py` (« Ma progression »), nouveaux tests. Supabase : lecture seule ; aucun recalcul d'historique.
6. **Tests.** Jeux de données fictifs : 19 puis 20 questions ; 80 puis 81 questions (fenêtre glissante) ; problème N7 incomplet ; correction consultée avant vérification ; série supprimée ; cases jumelles. Test Streamlit avec compte de test.
7. **Terminé quand.** Aucun écart restant au § 8 du document de progression (ou écart accepté par Amor et noté au CHANGELOG), tests verts, accord d'Amor.

### Étape 3 — Cours, QCM et accueil du chapitre 1 conformes (modules 1 et 2)

1. **Objectif.** Le cours et le QCM respectent la structure de référence, sans perdre ce qui fonctionne.
2. **Éléments.** Rubrique « Un exemple expliqué » ; décision sur « À toi de jouer » ; « À retenir » sans notations trop difficiles ; ordre des cartes de l'accueil ; mention « Défis » ; audit du contenu des QCM (compréhension du cours, pas des exercices déguisés).
3. **Dépendances.** Étape 0. Indépendante des étapes 1 et 2.
4. **Écarts.** Voir le tableau du § 2, lignes « Menu », « Cours » et « QCM ».
5. **Fichiers.** `mathicap_cours_qcm.py`, `mathicap_qcm_banque_plus.py`, `mathicap_accueil.py`.
6. **Tests.** Relecture pédagogique des 5 notions ; QCM : 10 questions, une seule bonne réponse, explications justes ; reprise d'un QCM en cours inchangée ; test Streamlit ordinateur et smartphone.
7. **Terminé quand.** Plus aucun écart de la structure sur ces modules, ou écart accepté par Amor.

### Étape 4 — Fiche de révision du chapitre 1 (module 4)

1. **Objectif.** Une fiche courte, lisible et imprimable, distincte du cours.
2. **Éléments.** Pour chacune des 5 notions : définitions, règles, méthodes et formules essentielles. Page « Fiches de révision » qui l'affiche. Version imprimable.
3. **Dépendances.** Étape 3 (la fiche résume le cours conforme).
4. **Écarts.** Module absent (page « en préparation »).
5. **Fichiers.** Nouveau module (ex. `mathicap_fiches.py`) appelé par `mathicap_accueil.py` ; aucun changement des exercices.
6. **Tests.** Contenu relu ; tient sur une ou deux pages imprimées ; ne recopie pas le cours ; affichage smartphone.
7. **Terminé quand.** Amor a validé le contenu et la version imprimée. ❓ Format d'impression (impression du navigateur ou fichier PDF) à décider.

### Étape 5 — Évaluation chronométrée du chapitre 1 (module 5)

1. **Objectif.** Mesurer les acquis dans un temps limité, avec un score et une correction, comme un contrôle.
2. **Éléments.** Choix des questions, minuteur, fin automatique, score, correction, sauvegarde et reprise.
3. **Dépendances.** Étape 1 (réutiliser les gabarits validés plutôt que des questions nouvelles non auditées). Étape 2 (savoir si le résultat entre dans le diagnostic).
4. **Écarts.** Aucun : format choisi par Amor le 27/12/2026, voir [Règles des pages](pedagogie/REGLES_PAGES_ELEVE.md) § 6.
5. **Fichiers.** `mathicap_evaluation.py`, `mathicap_evaluation_page.py`. Aucune nouvelle table Supabase.
6. **Tests.** Minuteur (fin du temps, actualisation de la page, reprise) ; score ; correction ; séparation avec le QCM d'entraînement ; données d'un autre élève inaccessibles.
7. **Terminé quand.** Fait le 28/12/2026 (PR 40). Durée vérifiée avec deux élèves de 5e (23 et 27 minutes).

### Étape 6 — Modèle de « chapitre complet » (guide V3)

1. **Objectif.** Écrire une fois la méthode qui a servi au chapitre 1, pour les 5 modules, afin de ne pas réinventer à chaque chapitre.
2. **Éléments.** Le guide V2 couvre surtout les problèmes N7–N9 et, depuis le 2/12, N1–N6. Ajouter : cours, QCM, fiche, évaluation, diagnostic ; registre commun pour les exercices similaires, l'historique et les compétences (HANDOFF § 8, dette « intégration des futurs chapitres »).
3. **Dépendances.** Étapes 1 à 5 terminées.
4. **Écarts.** Rien n'existe pour les modules 1, 2, 4 et 5 dans le guide ; `_mc_sim_modele_supporte` et l'entraînement ciblé sont limités au chapitre 1.
5. **Fichiers.** Guide maître (nouvelle version, l'ancienne conservée), checklist, éventuellement un registre commun dans le code (lot technique séparé).
6. **Tests.** Relecture ; pour le registre commun, tests de parité sur le chapitre 1 (aucun changement visible).
7. **Terminé quand.** Guide validé par Amor ; registre commun testé sans régression.

### Étape 7 — Chapitre 2 « Nombres relatifs » (5 modules)

1. **Objectif.** Deuxième chapitre complet, construit avec le modèle de l'étape 6.
2. **Éléments.** Cadrage sur le programme officiel de 5e (BO n° 10 du 5 mars 2026) ; cours, QCM, exercices N1–N9, fiche, évaluation ; résultats négatifs autorisés quand c'est la grandeur demandée.
3. **Dépendances.** Étape 6.
4. **Écarts.** Chapitre absent ; frontière avec le chapitre 3 (addition et soustraction des relatifs) à fixer.
5. **Fichiers.** Nouvelles banques et modules ; raccordement au registre commun ; aucun changement du chapitre 1.
6. **Tests.** Protocole complet du guide (oracles, audit A/B, 1 000 tirages par modèle, test Streamlit).
7. **Terminé quand.** Les 5 modules validés par Amor, comme pour le chapitre 1.

### Étape 8 — Chapitres 3 à 14 de 5e

Même méthode, un chapitre à la fois, dans l'ordre du catalogue sauf décision contraire. Le domaine « pensée informatique » du programme n'a pas de chapitre dédié : à examiner (HANDOFF § 5.1).

### Étape 9 — Élargissement

Classes de 6e, 4e et 3e ; parcours conseillé personnalisé ; « Mon Prof IA ». Chacun avec des critères de réussite et sans affaiblir l'existant. À planifier après la 5e.

### Chantiers transversaux (T)

| Chantier | Pourquoi | Quand |
|---|---|---|
| T1 — Documenter le schéma Supabase et les règles d'accès (RLS) | Non audités (HANDOFF § 8, priorité P0) ; nécessaire avant toute nouvelle table (étape 5) | Avant l'étape 5 ; demande l'accès d'Amor à la console |
| T2 — Fixer les versions des dépendances et de Python | Reproductibilité (seul Streamlit est fixé) | Lot technique isolé |
| T3 — Mettre à jour `HANDOFF.md` § 14 et le `README.md` du dépôt | Ne mentionnent pas le lot C, les PR 4, 6 et 7 ni ce référentiel | Après validation de l'étape 0 |
| T4 — Idée « Voir la correction » | Enregistrer les réponses justes données avant la consultation et les afficher dans « Exercices travaillés » | En attente d'Amor ; petit lot à part, après l'étape 2 |
| T5 — Oracles des modèles N7–N9 | Les 13 nouveaux modèles N9 ont un recalcul depuis l'énoncé (25/12/2026) ; parmi les 76 plus anciens, seuls 6 en avaient un au 3/12 | Au fil de l'eau, sans modifier la banque |

## 5. Suivi

Mettre à jour la colonne « Statut » du § 3 à chaque lot fusionné, avec une entrée dans le [CHANGELOG](CHANGELOG.md).
