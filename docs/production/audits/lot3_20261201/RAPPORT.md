# MathiCap — Lot pédagogique du 1er décembre 2026 (lot 3)

Décisions de l'utilisateur après contre-expertise (1/12/2026). Branche `claude/project-thread-ik8gmh`, PR #2.

## Modifications

| Élément | Avant | Après |
|---|---|---|
| P8-M24 Q5 (énoncé) | « Quel est l'écart signé entre la durée réservée et la durée du tournoi (positif s'il reste du temps, négatif sinon) ? » | « Combien de minutes resteront après le tournoi ou combien de minutes manqueront pour le terminer ? » |
| P8-M24 Q5 (attendu) | durée réservée − durée du tournoi (signé) | valeur positive de cet écart |
| P8-M24 Q5 (libellé) | Écart de temps | Minutes restantes ou manquantes |
| P8-M24 R5 | `208 − 233 = **-25 min**. Il manque 25 min.` | Rappel des deux durées (réponse 4), calcul dans le bon sens, puis « Il restera … » / « Il manquera … » ; cas d'égalité : « **0 min**. Il ne restera ni ne manquera de temps. » |
| P8-M24 équilibrage | Choix observé sur le signe de R5 | Choix observé en comparant la durée réservée à la réponse 4 (même règle que la correction de P8-M10, HANDOFF §8.1) |
| P7-M09 Q4 (achat impossible) | « Peut-il acheter l'équipement ? Combien de pièces lui manque-t-il ? » | « Combien de pièces lui manque-t-il pour acheter cet équipement ? » (4 questions conservées) |
| Annotations | P8-M03 `Q Q Q C R` ; P8-M15 `L L L R C` ; P8-M24 R5 libellé « Écart de temps » | P8-M03 `R R R C R` ; P8-M15 `L L L R B` ; libellé P8-M24 actualisé |
| Kit V2, `audit_mathicap.py` | détectait « différence / variation / solde signé(e) » | détecte toute forme « signé, signée, signés, signées » dans les questions (dont « écart signé ») ; « signe » seul n'est pas visé |

Les six catégories et le registre historique des annotations sont conservés.

## Tests

| Contrôle | Résultat |
|---|---|
| `unittest` (23 tests, dont 5 nouveaux dans `test_lot_pedagogique_20261201.py`) | 23/23 OK |
| P8-M24 : recalcul indépendant depuis l'énoncé, 300 graines | Q1–Q5 conformes ; 2 sens observés ; aucune valeur négative ni « signé » |
| P8-M24 / P7-M09 : comparaison avec la banque de `main`, 1 000 graines | P8-M24 : mêmes données et mêmes Q1–Q4, R1–R4 ; seuls Q5, son attendu (valeur absolue), son libellé et R5 changent. P7-M09 : seul l'énoncé de Q4 change, dans les 498 tirages « achat impossible » ; attendus et corrections identiques |
| P8-M24 : équilibrage, 1 000 graines | 508 « il reste » / 492 « il manque » ; égalité jamais tirée (déjà le cas avant) |
| Aucune question « signée » sur les 76 modèles (3 × 30 banques complètes) | OK |
| Contrôle du kit : « écart / différence / variation / solde signé » détectés, « signe » seul accepté | OK |
| Audit renforcé V2 (`--draws 1000 --series 30 --app --baseline`, P7-M09 et P8-M24 déclarés modifiés) | 76 000/76 000 conformes ; 354 000 champs structurels ; 2 220 comparaisons exactes sur les 74 modèles inchangés ; 90 banques et 90 séries, 0 répétition évitable ; registre 76/76 ; choix P7-M04 503/497, P7-M19 503/497, P8-M10 492/508 |

Nouvelle empreinte SHA-256 de `banque_priorites.py` : `9888800592bc6ded18eb9fc087a3aa6cec3d3931ff59c29861de42b8c045a321`.

**Portée.** Recalculs indépendants : P8-M24 (nouveau, 300 tirages), P7-M04, P7-M19, P8-M10 (oracles du kit), P7-M08, P9-M02. Les autres modèles restent couverts par des contrôles de structure. Pas de test Streamlit ni Supabase exécuté par Claude.
