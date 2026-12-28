# MathiCap — Carte des modules et des données

| Champ | Valeur |
|---|---|
| Statut | **Constat** (décrit le code, ne crée aucune règle) |
| Version | 1.0 |
| Date | 3 décembre 2026, sur `main` au commit `5135752` |
| Rôle | Savoir quel fichier fait quoi avant de modifier l'application |
| Liens | [HANDOFF.md § 3](../../../HANDOFF.md) (flux de données, stockage, sécurité) · [README du dépôt](../../../README.md) (tests) · [Règles de travail](../continuite/REGLES_DE_TRAVAIL.md) |

> Ce document complète `HANDOFF.md` § 3.2, écrit le 1/12/2026, avec les modules ajoutés depuis. Les explications détaillées du flux de données (§ 3.3), des exercices similaires (§ 3.4) et du stockage Supabase (§ 3.5) restent dans `HANDOFF.md` : elles sont toujours valables et ne sont pas recopiées ici.
>
> Rappel : **le code n'est pas une règle.** Un comportement décrit ici n'est approuvé que s'il figure dans un document validé.

## 1. Vue d'ensemble

MathiCap est une application **Streamlit** (Python) hébergée sur Streamlit Community Cloud. Les comptes, les séries et les résultats sont enregistrés dans **Supabase** (base PostgreSQL, authentification, stockage des avatars). Les secrets sont lus par `st.secrets` et ne sont jamais dans Git.

Exemple de parcours technique : l'élève choisit « 1. Opérations », niveau 4. `app.py` appelle `banque_n1_n6.py` pour fabriquer 5 exercices, les enregistre dans Supabase (table `series_exercices`), puis lit chaque réponse avec `mathicap_saisie.py`. À la première vérification, `mathicap_diagnostic.py` enregistre un événement qui ne change plus. « Ma progression » et « Mes séries » relisent ces événements avec `mathicap_tableau_bilan.py` et `mathicap_adaptatif.py`.

## 2. Modules par rôle

| Domaine | Fichier | Rôle |
|---|---|---|
| Point d'entrée | `app.py` (~8 600 lignes) | Connexion, profil, catalogue des chapitres, création et reprise des séries, affichage et notation des exercices, exercices similaires, « Ma progression », « Mes séries » |
| Navigation | `mathicap_accueil.py` | Accueil, menu latéral (`afficher_menu`), parcours conseillé, pages « Bientôt », styles communs |
| Navigation | `mathicap_defilement.py` | Position de la page (retour à la carte, haut de page) et repli du volet gauche |
| Connexion | `auth_persistante.py` | Session persistante (jeton haché côté serveur) |
| Module 1 et 2 | `mathicap_cours_qcm.py` | Cours et QCM du chapitre 1 |
| Module 2 | `mathicap_qcm_banque_plus.py` | Questions QCM complémentaires |
| Module 2 | `mathicap_qcm_resultats.py` | Sauvegarde et reprise des QCM, progression QCM |
| Module 4 | `mathicap_fiches.py` | Cartes mémoire et fiche imprimable ; contenu dans `NOTIONS_FICHE` ; aucune donnée enregistrée |
| Module 5 | `mathicap_evaluation.py` | Tirage des 20 questions, temps, notation, limite d'une par jour (sans Streamlit) |
| Module 5 | `mathicap_evaluation_page.py` | Page « Évaluations », minuteur, enregistrement des réponses, résultat, suppression, tableau de « Ma progression » |
| Module 3, N1–N6 | `banque_n1_n6.py` | Gabarits N1 à N6 du chapitre 1 (référentiel N1–N9). Parties migrées : Priorités, Décimaux, Division par un décimal |
| Module 3, N7–N9 | `banque_priorites.py` (~12 500 lignes) | Modèles de problèmes du chapitre 1 ; 83 tirés (26/24/33, constante `CAPACITES`), 6 anciens N9 gardés pour les anciennes séries. Banque validée : ne pas modifier sans accord |
| Module 3, N9 | `banque_n9_varies.py` | 13 modèles P9-M26 à P9-M38 (25/12/2026) |
| Module 3 | `mathicap_familles.py` | 9 familles de raisonnement ; au plus 2 par série de 5 ; modèles retirés du tirage |
| Module 3 | `mathicap_historique.py` | Rattache chaque modèle à son niveau réel (5 modèles reclassés) |
| Saisie | `mathicap_saisie.py` | **Seule** règle de lecture des réponses numériques (exercice, similaire, diagnostic) |
| Saisie | `mathicap_unites.py` | Dictionnaire des unités admises |
| Écriture | `mathicap_format.py` | Écriture française des nombres (« 19 600 », « 12,90 € », « 15 € ») ; `pourcentage` : seul arrondi à utiliser pour un pourcentage affiché |
| Écriture | `mathicap_accord.py` | Accord au singulier après « 1 » |
| Diagnostic | `mathicap_diagnostic.py` | Premier événement pédagogique immuable par exercice |
| Diagnostic | `mathicap_competences.py` | Annotations de compétences des modèles N7–N9 |
| Diagnostic | `mathicap_tableau_bilan.py` | Tableau « Mon bilan de compétences » (lecture seule) |
| Diagnostic | `mathicap_problemes.py` | Règles et conseil des niveaux 6 à 9 : derniers problèmes, dernière question, notions N6, exercices ciblés |
| Diagnostic | `mathicap_adaptatif.py` | Regroupement des champs en questions, difficultés répétées, conseil de passage |

Pages présentes mais **sans contenu** : « Mon Prof IA » (message « en préparation »).

## 3. Données enregistrées (Supabase)

| Ressource | Contenu |
|---|---|
| Authentification | Comptes élèves (e-mail, mot de passe géré par Supabase, pseudo, classe) |
| `series_exercices` | Une ligne par série : exercices (copie figée), réponses (JSON), progression, code de reprise. Aussi une ligne par évaluation, reconnue par `mathicap_evaluation_v1` dans les réponses |
| `mathicap_diagnostic_premiers` | Premier événement par exercice (vérification complète, partielle ou correction consultée) |
| `mathicap_qcm_resultats` | Parties de QCM en cours et terminées |
| `sessions_persistantes` | Jetons de session hachés |
| Stockage `mathicap-avatars` | Images de profil |

Règles qui protègent les données (HANDOFF § 10.1) : une série enregistrée garde ses énoncés d'origine ; les anciennes séries ne sont jamais recalculées ; le premier résultat autonome n'est jamais remplacé ; aucune suppression ni migration de données réelles sans décision d'Amor.

**Clics (`mathicap_clic.py`)** : sur les pages Exercices, Mes séries et Évaluations, un bouton placé hors du fragment des réponses passe par `mathicap_clic.bouton`. Sinon, le premier clic après une réponse tapée peut être perdu.

**Ouvrir un chapitre** : `CHAPITRES_DISPONIBLES` (`app.py`) l'affiche comme disponible ; les autres affichent « Bientôt ». Cela ne suffit pas : plusieurs modules sont encore écrits pour le chapitre 1 seul, voir le [guide « chapitre complet »](../pedagogie/GUIDE_CHAPITRE_COMPLET.md) § 4.

**Évaluations dans `series_exercices`** : toute nouvelle lecture ou suppression de séries doit les exclure avec `.is_(SANS_EVALUATION, "null")` (`mathicap_evaluation.py`). Un test le vérifie dans `app.py`.

Non documenté à ce jour : le schéma SQL complet, les règles d'accès (RLS) et les scripts d'installation des tables. Voir [POINTS_OUVERTS.md](../POINTS_OUVERTS.md), documents manquants.

## 4. Tests et contrôles

- Suite automatique : `python -m unittest discover -p "test_*.py" -v` (fichiers `test_*.py` à la racine). Elle est lancée par GitHub à chaque envoi (`.github/workflows/test-banque.yml`).
- Audits par lot : scripts et rapports dans `docs/production/audits/<lot>/`.
- Kit d'audit des problèmes N7–N9 : `docs/production/MathiCap_Kit_V2/` (voir son `LISEZ_MOI.md`).
- Anciens tests et outils : `archives/` (documentaires, ne pas lancer comme contrôle actuel).
