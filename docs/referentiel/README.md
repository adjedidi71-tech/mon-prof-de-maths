# MathiCap — Référentiel documentaire central

**Ce dossier est la mémoire officielle de MathiCap.** Il regroupe les documents qui font autorité pour comprendre, construire et faire évoluer l'application. Toute nouvelle évolution commence ici.

| Champ | Valeur |
|---|---|
| Statut | **Proposé** (créé le 3 décembre 2026, en attente de validation par Amor) |
| Version | 1.0 |
| Date | 3 décembre 2026 |

## Par où commencer

1. Lire la [structure pédagogique de référence](pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md) : le parcours de l'élève en 5 modules.
2. Lire la [feuille de route](FEUILLE_DE_ROUTE.md) : où en est le projet et ce qui vient ensuite.
3. Lire les [points ouverts](POINTS_OUVERTS.md) : ce qui n'est pas encore décidé. **Ne rien trancher seul.**
4. Avant de coder, lire les [règles de travail](continuite/REGLES_DE_TRAVAIL.md) et le document qui fait autorité sur le sujet (tableau ci-dessous).

## Ordre d'autorité

1. Une décision explicite et récente d'Amor, notée au [CHANGELOG](CHANGELOG.md).
2. Les documents **validés** de ce dossier (et ceux vers lesquels il renvoie).
3. Les documents **proposés** : ce sont des propositions, pas des règles.
4. Le code : il montre ce qui fonctionne, **pas ce qui est voulu**. Un comportement du code n'est jamais une règle sans validation.

Exemple : le code demande 10 questions avant un diagnostic en N1–N6, la règle validée en demande 20. C'est la règle qui compte ; le code sera corrigé (feuille de route, étape 2).

## Index des documents

Statuts : **proposé** · **validé** · **en cours de mise en œuvre** · **obsolète** · *constat* (décrit l'existant, sans valeur de règle).

### Pilotage

| Document | Rôle et contenu | Statut | Version · date | Liens |
|---|---|---|---|---|
| [FEUILLE_DE_ROUTE.md](FEUILLE_DE_ROUTE.md) | Situation actuelle module par module ; 10 étapes avec objectif, dépendances, écarts, fichiers, tests et critères de fin | Proposé | 1.0 · 3/12/2026 | Tous les documents ci-dessous |
| [POINTS_OUVERTS.md](POINTS_OUVERTS.md) | Décisions attendues d'Amor (D1 à D17), contradictions entre documents, documents manquants | Document vivant | 1.0 · 3/12/2026 | Feuille de route, CHANGELOG |
| [CHANGELOG.md](CHANGELOG.md) | Historique daté des règles : proposée, validée, mise en œuvre | Document vivant | — · depuis le 3/12/2026 | Tous |

### A. Références pédagogiques

| Document | Rôle et contenu | Statut | Version · date | Liens |
|---|---|---|---|---|
| [Structure pédagogique de référence](pedagogie/STRUCTURE_PEDAGOGIQUE_REFERENCE.md) ([PDF original](sources/MathiCap_Structure_pedagogique_de_reference.pdf)) | Les 5 modules (Cours, QCM, Exercices, Fiche de révision, Évaluation chronométrée), leur ordre, navigation libre, ce qu'il ne faut pas fusionner | Validé · en cours de mise en œuvre | 1.0 · 2/12/2026 | Feuille de route, référentiel N1–N9 |
| [Référentiel N1 à N9 — chapitre 1](pedagogie/REFERENTIEL_N1_N9_CHAPITRE1.md) | Rôle de chaque niveau, nombre de questions, grille de difficulté, gabarits par partie, cases jumelles, lots 1 à 5, niveau 9 rééquilibré (§ 1 bis) | Validé · mis en œuvre | 1.1 · 25/12/2026 | Guide V2 § 13, règles de progression |
| [Règles des pages Cours, QCM, Fiche, Évaluation, Mes séries, Accueil et menu](pedagogie/REGLES_PAGES_ELEVE.md) | Règles validées des pages autres qu’Exercices : QCM variés, bilan replié, date et résultat par série, contenu du cours, « Bientôt », menu en liens, évaluation chronométrée | Validé · mis en œuvre (PR 33 à 36, 38, 40, 42, 44) | 1.4 · 28/12/2026 | Structure de référence, CHANGELOG |
| [Guide « chapitre complet »](pedagogie/GUIDE_CHAPITRE_COMPLET.md) | Étapes, règles communes, choix à refaire à chaque chapitre, préparation du code, contrôles avant essai | Validé | 1.0 · 29/12/2026 | Règles des pages, objectifs N1–N5, guide V2 |
| [Cadrage du chapitre 2](pedagogie/CADRAGE_CHAPITRE2.md) | Notions, limites, exemples par niveau, choix pour les réponses, le niveau et l'évaluation | Validé | 1.0 · 29/12/2026 | Guide « chapitre complet » |
| [Objectifs des niveaux N1 à N5 — chapitre 1](pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) | Pour chaque niveau : objectif, opérations, ce qui le rend plus difficile que le précédent, exemples, par partie ; organisation des exercices et statistiques ; écarts avec le code ; plan de travail | Validé (16/12) · en cours de mise en œuvre (N1 fait, N2 en cours) | 1.1 · 16/12/2026 | Référentiel N1–N9, CHANGELOG |
| [Guide maître V2](../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) § 0–5, 11–13 | Construction, classement et validation des exercices ; rédaction des corrections ; conventions de saisie, d'unités et d'écriture des nombres (§ 11) ; familles de raisonnement (§ 12) ; résumé du N1–N9 (§ 13) | Validé (mis à jour le 2/12/2026) | 2.0 · 1/12/2026 | Kit V2, CHANGELOG |
| [`HANDOFF.md`](../../HANDOFF.md) § 5 | Catalogue des 14 chapitres de 5e, lien avec le programme officiel (BO du 5 mars 2026), exigences N7–N9, référentiel V3.1-E, format des données d'exercice | Validé (daté du 1/12/2026) | 1.0 · 1/12/2026 | Guide V2 |

### B. Progression et diagnostic

| Document | Rôle et contenu | Statut | Version · date | Liens |
|---|---|---|---|---|
| [Règles de progression, diagnostic autonome et conseils](progression/REGLES_PROGRESSION_DIAGNOSTIC.md) | Indicateurs « Exercices travaillés » et « Réussite autonome », seuils (20 questions, 80 %), Défi de passage N1-N5, règles N6-N9 (§ 12), difficultés répétées, entraînement ciblé, suppression de séries, écarts avec le code | Mixte : validé + 2 points à confirmer (D8, D9) · N1-N9 du chapitre 1 mis en œuvre | 1.2 · 25/12/2026 | Feuille de route étape 2, points ouverts D5–D10 |

### C. Références techniques

| Document | Rôle et contenu | Statut | Version · date | Liens |
|---|---|---|---|---|
| [Carte des modules et des données](technique/ARCHITECTURE_MODULES.md) | Quel fichier fait quoi, tables Supabase, tests | *Constat* | 1.0 · 3/12/2026 | `HANDOFF.md` § 3 |
| [`HANDOFF.md`](../../HANDOFF.md) § 3, 4, 7, 10 | Architecture, flux de données, exercices similaires, sauvegarde, sécurité, installation, conventions de code, invariants à ne pas casser | Validé (daté du 1/12/2026) | 1.0 · 1/12/2026 | Carte des modules |
| [Kit de production V2](../production/MathiCap_Kit_V2/LISEZ_MOI.md) et [checklist de livraison](../production/MathiCap_Kit_V2/CHECKLIST_LIVRAISON.md) | Outils d'audit hors ligne, préparation des contre-expertises A/B, checklist d'un nouveau chapitre | Validé | 2.0 · 1/12/2026 | Guide V2 |
| [README du dépôt](../../README.md) | Liste des tests automatiques et commande de lancement | *Constat* (à compléter, chantier T3) | — | Carte des modules |

### D. Continuité

| Document | Rôle et contenu | Statut | Version · date | Liens |
|---|---|---|---|---|
| [Règles de travail, de test et de mise en production](continuite/REGLES_DE_TRAVAIL.md) | Lots validés avant le code, tests et audit, test Streamlit (app de test, compte de test), aucune fusion sans accord | Validé | 1.0 · 3/12/2026 | `HANDOFF.md` § 0 |
| [`HANDOFF.md`](../../HANDOFF.md) | Dossier de passation complet : vision, décisions et raisons (§ 6), dette technique (§ 8), questions ouvertes (§ 11), suivi (§ 14) | Validé (daté du 1/12/2026 ; § 9 remplacé par la feuille de route si D17 est validé) | 1.0 · 1/12/2026 | Tout le référentiel |

### Archives et rapports (hors référentiel, conservés à leur place)

- Rapports d'audit par lot : [`docs/production/audits/`](../production/audits/).
- Rapports d'origine du chapitre 1 (absents) : [`docs/production/audits_chapitre1/LISEZ_MOI.md`](../production/audits_chapitre1/LISEZ_MOI.md).
- Guide V1 et prompt d'origine : [`docs/production/MathiCap_Kit_V2/sources_V1/`](../production/MathiCap_Kit_V2/sources_V1/).
- Anciens tests et outils : [`archives/`](../../archives/).

## Pourquoi certains documents ne sont pas déplacés ici

Le guide maître V2, le kit et `HANDOFF.md` restent à leur place : le kit contient des commandes avec des chemins relatifs, et `README.md`, les rapports et le code y renvoient. Les déplacer casserait ces liens. Ce dossier pointe vers eux : **une seule version de chaque document**, jamais de copie.

Exception : la structure pédagogique de référence, le référentiel N1–N9 et les règles de progression n'existaient pas dans le dépôt ; ils y sont maintenant, et c'est cette version qui sert de référence (pour le N1–N9, décision d'Amor du 3/12/2026).

## Règles de fonctionnement

**Quand un nouveau document fondamental est créé :**

1. Il est ajouté dans ce dossier (sous-dossier `pedagogie/`, `progression/`, `technique/` ou `continuite/`).
2. Son entrée est ajoutée dans l'index ci-dessus.
3. Sa version, sa date et son statut sont indiqués en tête du document.
4. Les liens avec les autres documents sont mis à jour.

**Quand une règle existante est modifiée :**

1. Une décision pédagogique ou une orientation importante est validée par Amor avant toute modification.
2. Le document de référence concerné est mis à jour (version et date).
3. Une entrée datée est ajoutée au [CHANGELOG](CHANGELOG.md) : ancienne et nouvelle formulation, raison, validation, conséquences, statut.
4. Les documents qui en dépendent sont vérifiés et mis à jour.
5. Le code est ensuite mis en conformité, selon le plan validé.
6. Les tests sont exécutés et leur résultat est noté (rapport d'audit du lot, puis CHANGELOG « mise en œuvre »).

**Toujours :**

- Une modification du code ne devient jamais une règle automatiquement.
- Une proposition n'est pas une décision : statut « proposé » jusqu'à l'accord d'Amor.
- On ne supprime ni ne réécrit une ancienne décision : on ajoute une entrée qui la remplace.
- Une contradiction entre deux documents est signalée dans [POINTS_OUVERTS.md](POINTS_OUVERTS.md) et soumise à Amor.
- Le travail sur ce dossier se fait sur une branche dédiée ; fusion dans `main` seulement avec l'accord d'Amor.
