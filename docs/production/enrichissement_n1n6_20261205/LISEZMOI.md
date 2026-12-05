# Enrichissement N1-N6 — 47 nouveaux modèles (5 décembre 2026)

**Statut : à vérifier par Amor. Rien n'est branché à l'appli.**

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

Après validation : ajouter les modèles aux dictionnaires de `banque_n1_n6.py`. Point à régler alors : en Distributivité N4 et N5, la consigne actuelle (« Complète… ») ne convient plus quand des calculs directs sont mélangés aux égalités à compléter. Proposition : « Calcule astucieusement, ou complète : ».
