# Lot C — Familles de raisonnement dans le tirage (2 décembre 2026)

Validation de l'utilisateur : classement en 8 familles, avec l'ajustement « lots
entiers puis comparaison A/B dans une seule famille ». Règle : au plus 2
exercices d'une même famille dans une série de 5, sans compromettre
l'historique.

## Exercice déplacé

| Modèle | Avant | Après | Raison |
|---|---|---|---|
| P8-M04 Le club de robotique (batteries) | F4 Contenants entiers | F3 Comparaison d'offres | Q5 : boîtes entières arrondies au supérieur pour l'offre A et l'offre B, puis choix de la moins chère |

Les autres exercices de cette démarche (P7-M19, P8-M12, P8-M14, P8-M19, P8-M20,
P8-M23, P8-M25, P9-M07, P9-M10) étaient déjà en F3. F3 est renommée
« Comparaison d'offres » et sa définition inclut les lots et véhicules entiers ;
F4 est réservée aux contenants entiers d'une seule offre.

## Effectifs

| Famille | N7 | N8 | N9 | Total |
|---|---|---|---|---|
| F1 Bilan d'une quantité | 6 | 1 | 1 | 8 |
| F2 Budget et bénéfice | 2 | 1 | 5 | 8 |
| F3 Comparaison d'offres | 2 | 10 | 6 | 18 |
| F4 Contenants entiers | 9 | 5 | 1 | 15 |
| F5 Temps, distances et rythmes | 5 | 4 | 0 | 9 |
| F6 Ressource limitante | 1 | 2 | 1 | 4 |
| F7 Optimisation combinée | 0 | 0 | 11 | 11 |
| F8 Rencontres et séries | 1 | 1 | 1 | 3 |
| Total | 26 | 24 | 26 | 76 |

## Mise en œuvre

- `mathicap_familles.py` : définitions, classement des 76 modèles,
  `choisir_varie` (plafond de 2, historique prioritaire).
- `banque_priorites.py` : le sélecteur trie toujours par ancienneté, puis
  applique `choisir_varie`. Sans historique : ordre aléatoire complet.
  Énoncés, réponses, champs et catégories du diagnostic inchangés ; `app.py` inchangé.
- Guide maître V2 : nouveau § 12 et une case de checklist.

## Simulation (1 000 élèves × 30 séries de 5 par niveau, historique comme `app.py`)

| Niveau | Plus de 2 d'une famille (avant → après) | Au moins 3 familles (avant → après) | Modèle des 3 dernières séries repris | Fréquence par modèle et par série (min–max) |
|---|---|---|---|---|
| N7 | 29,9 % → 0 sur 30 000 | 90,5 % → 100 % | 0 → 0 | 0,191–0,193 → 0,184–0,198 |
| N8 | 39,8 % → 23 sur 30 000 | 85,6 % → 100 % | 0 → 0 | 0,207–0,209 → 0,197–0,221 |
| N9 | 43,6 % → 5 sur 30 000 | 82,0 % → 100 % | 0 → 0 | 0,191–0,193 → 0,179–0,202 |

Écart moyen entre deux apparitions d'un modèle inchangé (5,19 séries en N7 et
N9, 4,79 en N8) ; écart maximal 7 séries au lieu de 6 (6 au lieu de 5 en N8).
Les rares dépassements viennent de la priorité donnée à l'historique : quand
les modèles non récents ne permettent pas de respecter le plafond, on préfère
3 exercices d'une famille à la reprise d'un modèle des trois dernières séries.

## Contrôles

- Tests : `python -m unittest discover -p "test_*.py"` → **67 tests OK** (60 anciens, dont l'historique sans répétition, + 7 du lot C).
- Audit renforcé du kit V2 (300 tirages, 30 séries) : 22 800/22 800 conformes, 0 modèle en erreur.

## Limites

Le comportement dans Streamlit (série générée avec l'historique réel d'un élève) n'a pas été exécuté par Claude : à vérifier lors du test de l'utilisateur.

## Test Streamlit de l'utilisateur (2/12/2026)

- N9 : 5 séries, règle respectée (3 à 4 familles, 2 exercices au plus par famille), 25 modèles différents.
- N8 : 5 séries, règle respectée (3 à 4 familles), 24 modèles couverts ; seul P8-M07 revient, en séries 1 et 5 (25 exercices pour 24 modèles, écart de 4 séries).
- Défaut relevé en N8 et corrigé : valeurs entières écrites « 208,0 L » (P8-M07, objectif du défi) et « 2,0 km », « 16,0 km » (P8-M08, P7-M05). La passe `sans_zeros_inutiles` retire désormais aussi « ,0 » ; l'objectif de P8-M07 passe par `nombre_fr`. Comparaison à graine égale (4 560 exercices) : champs et réponses identiques, seuls ces trois modèles changent de texte. Tests 67/67 ; audit renforcé du kit V2 22 800/22 800.
