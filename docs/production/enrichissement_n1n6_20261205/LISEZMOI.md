# Enrichissement N1-N6 — 47 nouveaux modèles (5 décembre 2026)

**Statut : branché à l'app de test le 5 décembre 2026, à la demande d'Amor. Pas encore fusionné dans main (test Streamlit et accord d'Amor attendus).**

- Code : `banque_n1_n6_enrichissement.py` (racine du dépôt), dictionnaires `NOUVEAUX_CALCULS` et `NOUVEAUX_PROBLEMES`.
- Aperçu : `APERCU.md` (2 exemples corrigés par modèle), régénéré par `generer_apercu.py`.
- Tests : `test_enrichissement_n1n6_20261205.py` — chaque réponse recalculée à partir du texte affiché (1 000 tirages par modèle, 3 000 par problème), au plus 2 décimales, reste jamais nul, aucun point à remplir, pas de sous-question en N6, réponses distinctes dans un problème, et simulation de la fusion (4 questions, tous les modèles tirés, pas de calcul en double).

| Niveau | Avant | Ajoutés | Après |
| --- | --- | --- | --- |
| N1 | 15 | 10 | 25 |
| N2 | 17 | 8 | 25 |
| N3 | 15 | 10 | 25 |
| N4 | 15 | 10 | 25 |
| N5 | 16 | 9 | 25 |
| N6 | 19 | 6 | 25 |

Décisions d'Amor appliquées : pas de points à remplir dans le nouveau lot (les 6 exercices existants restent) ; pas de sous-question en N6 ; N7-N9 non enrichis.

Branchement : à la fin de `banque_n1_n6.py`, `_brancher_enrichissement` ajoute les modèles aux dictionnaires existants (une seule fois, quel que soit le module importé en premier). Les anciens tests ignorent les nouveaux modèles, testés ici ; l'audit du lot 5 les couvre tous (0 anomalie).

Consigne de Distributivité N4 et N5 : « Calcule astucieusement, ou complète : », car les calculs directs sont maintenant mélangés aux égalités à compléter (proposition soumise à Amor).
