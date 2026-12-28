# MathiCap — Guide « chapitre complet »

| Champ | Valeur |
|---|---|
| Statut | **Proposé** le 28 décembre 2026, à valider par Amor |
| Version | 1.0 |
| Rôle | Construire un nouveau chapitre avec la méthode du chapitre 1, sans refaire les mêmes erreurs |
| Liens | [Structure de référence](STRUCTURE_PEDAGOGIQUE_REFERENCE.md) · [Règles des pages](REGLES_PAGES_ELEVE.md) · [Objectifs N1–N5](OBJECTIFS_N1_N5_CHAPITRE1.md) · [Référentiel N1–N9](REFERENTIEL_N1_N9_CHAPITRE1.md) · [Progression](../progression/REGLES_PROGRESSION_DIAGNOSTIC.md) · [Guide V2, problèmes](../../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) |

Ce guide donne l'ordre du travail et renvoie aux règles détaillées. En cas de différence, le document cité fait foi. Les points nouveaux, pas encore validés, sont marqués **(proposé)**.

## 1. Les étapes, dans l'ordre (proposé)

Chaque étape suit les [règles de travail](../continuite/REGLES_DE_TRAVAIL.md) : plan validé par Amor, code et tests, essai d'Amor sur Streamlit, accord, fusion.

| Étape | Ce qu'on produit | Terminé quand |
|---|---|---|
| 1. Cadrage | Une page : notions du chapitre, ce que dit le programme, ce que dit le manuel, ce qui reste hors chapitre, un exemple par notion et par niveau | Amor a validé la page |
| 2. Cours et QCM | Une leçon par notion, puis les questions du QCM | Le cours couvre tout ce que les exercices vont demander |
| 3. Exercices N1 à N3 | Automatismes | Amor a testé chaque niveau |
| 4. Exercices N4 et N5 | Calculs composés, styles variés | Idem |
| 5. Problèmes N6, puis N7 à N9 | Problèmes simples, puis complexes | Idem, avec l'audit du guide V2 |
| 6. Fiche et évaluation | Cartes mémoire, fiche d'une page, évaluation chronométrée | Durée vérifiée avec de vrais élèves |
| 7. Test général | Parcours complet, comme un élève, sur ordinateur et téléphone | Aucune anomalie bloquante ou importante |

Le cadrage passe avant tout. Au chapitre 1, le cours et la fiche ont dû être corrigés après coup : la formule de la distributivité est dans le manuel, mais elle avait été écartée.

L'élève ne voit le chapitre qu'à la fin. Jusque-là, l'application des élèves affiche « Bientôt » ; seule l'application de test l'ouvre.

## 2. Règles valables pour tous les chapitres

**Contenu**

- Vérifier le programme officiel **et** le manuel avant d'ajouter ou de retirer une notion ou une notation.
- Phrases simples, exemples chiffrés d'abord. Une lettre seulement si le manuel et le programme l'utilisent.
- Les corrections rappellent la règle du cours (« Rappel : … »).
- Nombres, unités et prix : [guide V2, § 11](../../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md).

**Exercices**

| Niveaux | Contenu | Questions par exercice |
|---|---|---|
| N1 | Une seule compétence, petits nombres | 4 |
| N2 | La même compétence, avec un piège | 4 |
| N3 | Deux opérations ou deux idées à enchaîner | 4 |
| N4 | Travail composé, styles variés (trou, erreur à corriger, comparer) | 4 |
| N5 | Plus long, avec plusieurs étapes à organiser | 4 |
| N6 | Problème simple, sans choix de méthode | 4 |
| N7 | Problème complexe | 4 |
| N8 et N9 | Problème complexe, avec un nouveau défi avant la question 5 en N9 | 5 |

- Chaque niveau ajoute une seule difficulté nouvelle.
- Au moins 3 modèles par notion et par niveau. En N1–N5, un exercice mélange 4 notions différentes, si le chapitre en a au moins 4.
- Une question attend une seule réponse. L'énoncé ne dicte pas l'opération et ne donne pas déjà la réponse.
- En N7–N9, au plus 2 problèmes de la même famille dans une série de 5.

**Autres modules**

- QCM : 10 questions, au plus 3 de la même forme, d'abord les questions jamais posées. Repère du chapitre 1 : au moins 50 questions par notion.
- Fiche : mêmes notions et même ordre que le cours, une page A4.
- Évaluation : questions prises dans les exercices validés, sans effet sur le conseil de niveau.
- Progression : règles des § 11 sexies (N1–N5) et § 12 (N6–N9). Chapitres et niveaux ne sont jamais mélangés.

## 3. Ce qui se décide à chaque chapitre

Ces choix du chapitre 1 ne se recopient pas automatiquement :

- la liste des notions et des compétences ;
- les résultats négatifs, interdits au chapitre 1 seulement ;
- la forme des réponses : le chapitre 1 n'accepte que des nombres. Une droite graduée, un repère ou un signe < ou > demande une décision ;
- les règles de progression de N1 à N5 comptées en « nombre d'opérations », qui ne conviennent pas à tous les chapitres ;
- les familles de problèmes ;
- le contenu de l'évaluation, sa durée et la limite d'une par jour (par chapitre ou en tout) ;
- le niveau proposé à l'ouverture. Aujourd'hui, l'élève retrouve le niveau de sa dernière série. Avec deux chapitres, il faudrait le suivre par chapitre, sinon un élève de niveau 5 en « Opérations » commencerait le nouveau chapitre au niveau 5 **(proposé)**.

## 4. Préparer le code avant le chapitre 2 (proposé)

Ajouter un chapitre à `CHAPITRES_DISPONIBLES` (`app.py`) ne suffit pas. Constat sur `main` (cf3fd23) : plusieurs parties sont écrites pour le chapitre 1 seul.

| Partie | Fichiers |
|---|---|
| Création des séries, exercices similaires, historique | `app.py` |
| Exercices mélangés et Défi | `mathicap_melange.py`, `mathicap_defi.py` |
| Conseil, notions, bilan | `mathicap_adaptatif.py`, `mathicap_problemes.py`, `mathicap_tableau_bilan.py`, `mathicap_competences.py` |
| Cours, QCM, fiche, évaluation | `mathicap_cours_qcm.py`, `mathicap_qcm_resultats.py`, `mathicap_fiches.py`, `mathicap_evaluation.py`, `mathicap_evaluation_page.py` |
| Accueil, parcours conseillé | `mathicap_accueil.py` |

Solution : une **fiche d'identité par chapitre** dans le code (notions, banques, cours, QCM, fiche, plan de l'évaluation), lue par toutes les pages. C'est un lot technique séparé, à faire entre le cadrage et le cours. Il est réussi si le chapitre 1 reste identique : mêmes séries à tirage égal, mêmes conseils, mêmes pages. Les anciennes séries ne sont ni modifiées ni recalculées.

## 5. Contrôles avant chaque essai d'Amor

Chaque ligne vient d'un défaut réellement rencontré au chapitre 1.

| À vérifier | Défaut rencontré |
|---|---|
| Recalculer toutes les réponses avec un second calcul indépendant | Une question du QCM donnait un résultat négatif, interdit au chapitre 1 |
| Lire 30 séries tirées comme un élève | Questions trop semblables d'une série à l'autre |
| La réponse n'est pas dans l'énoncé | « Un sac de 4 kg coûte 12,80 € », puis « elle achète 4 kg » |
| Le niveau est plus difficile que le précédent | Modèles de N5 plus faciles que le N3 |
| Le cours couvre tous les exercices | Critère de divisibilité par 4 et crochets absents du cours |
| Une phrase corrigée l'est sur toutes les pages | Deux conseils différents après un Défi raté |
| Taper une réponse puis cliquer tout de suite, avec une base lente | Clic perdu, réponse effacée |
| Actualiser, revenir en arrière, se reconnecter | Page d'accueil affichée à la place de la page ouverte |
| Ordinateur et téléphone | Tableaux plus larges que l'écran |

La suite complète de tests automatiques doit aussi passer.

## 6. Ce qu'il faut d'Amor pour lancer un chapitre

1. Les pages du chapitre dans son manuel (PDF).
2. Sa validation du cadrage : notions, limites, exemples par niveau.
3. Un essai sur Streamlit à chaque lot, puis son accord pour fusionner.
4. Pour l'évaluation : si possible, un essai avec un ou deux élèves.
