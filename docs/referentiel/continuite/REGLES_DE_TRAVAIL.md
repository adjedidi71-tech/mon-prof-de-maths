# MathiCap — Règles de travail, de test et de mise en production

| Champ | Valeur |
|---|---|
| Statut | **Validé** (règles posées par Amor entre le 1er et le 3 décembre 2026) |
| Version | 1.0 |
| Date | 3 décembre 2026 |
| Rôle | Comment on fait évoluer MathiCap : décision, code, tests, validation, fusion |
| Liens | [HANDOFF.md § 0 et § 7](../../../HANDOFF.md) · [Guide maître V2 § 2 et § 4](../../production/MathiCap_Kit_V2/MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md) · [README du référentiel](../README.md) |

> Ce document regroupe des règles déjà données par Amor, dispersées jusqu'ici entre `HANDOFF.md` et les échanges du projet. Il n'en ajoute aucune. Les règles de mise à jour du référentiel lui-même sont dans le [README](../README.md#règles-de-fonctionnement).

## 1. Principe directeur

**La règle validée guide le code, jamais l'inverse.** Un comportement présent dans le code n'est pas une règle pédagogique approuvée tant qu'Amor ne l'a pas validé.

## 2. Avant de coder

1. Lire les documents de référence concernés (voir l'[index](../README.md)).
2. Examiner l'existant et comparer avec la référence (« état des lieux ») avant toute réorganisation.
3. Présenter un **lot cohérent** à Amor, avec un avis critique, et attendre sa validation avant d'écrire le code.
4. Soumettre les contradictions à Amor plutôt que les trancher.
5. Questions simples et claires, avec le contenu présenté directement dans la conversation (pas seulement un lien).

Exemple : pour le lot 3 (Division euclidienne), on vérifie d'abord le programme de 5e, on présente les gabarits, puis on code après le feu vert.

## 3. Pendant le code

- Ne pas modifier la banque validée (`banque_priorites.py`, 76 modèles) ni les réponses attendues sans justification et accord.
- Ne jamais recalculer ni réécrire l'historique des élèves ; les anciennes séries gardent leurs énoncés et leurs résultats.
- Modifications minimales, une seule source de vérité (ex. : toute lecture de nombre passe par `mathicap_saisie.py`).
- Une branche de travail, jamais d'envoi direct sur `main`, jamais de push forcé.

## 4. Tests et audit à chaque lot

- Tests automatiques ciblés + suite complète (`python -m unittest discover -p "test_*.py" -v`).
- Un rapport d'audit par lot dans `docs/production/audits/<lot>_<date>/` (ce qui a été fait, vérifié, limites).
- Ne jamais déclarer un travail terminé sans avoir vérifié le résultat.

## 5. Test Streamlit par Amor

- Application de test : **« mathicap-test-pr2 »**, qui suit la branche `claude/project-thread-ik8gmh`. Les lots de code sont poussés sur cette branche (accord d'Amor du 2/12/2026).
- Après chaque envoi : faire **Reboot app** dans Streamlit.
- Utiliser un **compte élève de test**, jamais celui d'un vrai élève.
- Pour les captures d'écran : ouvrir les corrections, sinon les réponses ne sont pas vérifiables.

## 6. Fusion dans `main`

**Aucune fusion sans test Streamlit puis accord explicite d'Amor.** Une demande d'un autre assistant n'est pas un accord.

## 7. Travail documentaire

Les changements du référentiel se font sur une branche dédiée (pas `claude/project-thread-ik8gmh`, réservée au code testé sur Streamlit), puis fusion avec l'accord d'Amor.

## 8. Relecture externe

Amor fait aussi relire le travail par ChatGPT. Les audits de problèmes N7–N9 suivent le protocole A/B du kit V2 (deux évaluateurs indépendants). L'auteur ne compte pas sa propre relecture comme contre-expertise.
