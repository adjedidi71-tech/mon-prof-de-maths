# MathiCap — Checklist d'un nouveau chapitre (V2)

Chapitre : ______  Version de référence : ______  Commit de travail : ______

## 1. Cadrage et conception
- [ ] Programme, prérequis, notions et compétences définis ; progression N1–N9 couverte.
- [ ] Matrice des modèles ; V3.1-E descriptif appliqué seulement aux nouveaux problèmes.
- [ ] Solution indépendante avant rédaction ; trois tirages contrastés ; cas limites et unités.
- [ ] N7 4 questions, N8/N9 5 ; une réponse évaluée par question ; Q finale authentique.
- [ ] Nouveau défi obligatoire N9, conditionnel N8, après Q4 ; ≤5 scénarios utiles en optimisation encadrée.
- [ ] R1–Rn détaillées, origine des données, calculs, conclusion ; aucun bloc redondant.

## 2. Implémentation
- [ ] Registre unique : ID stable, niveau réel, notion, fonction ; capacité déduite du registre.
- [ ] Paramètres cohérents ; hasard reproductible ; choix interne indépendant de l'attendu ; rejet borné.
- [ ] Toutes les variantes accessibles par le registre ; enoncés distincts et même niveau/notion.
- [ ] Smoke test 30 tirages/modèle ; oracles écrits ; vérification des cas limites ; code non concerné préservé.

## 3. Audit externe et arbitrage
- [ ] Lot et graines figés ; A anonymisé (aucune correction), B séparé ; correspondance privée.
- [ ] Claude et Gemini : même prompt, mêmes tirages, indépendance A puis B ; couverture complète.
- [ ] Désaccords reproduits par calcul ; gravité justifiée ; corrections regroupées ; refus conservés.
- [ ] Validation utilisateur des changements de sens ; pas de modification non autorisée.

## 4. Audit final et intégration
- [ ] 1 000 tirages par modèle N7–N9 ; aucun échec ; structure et recalculs comptés séparément.
- [ ] Oracles indépendants et tests d'optimum/cas limites ; issues binaires observées et égalités interdites contrôlées.
- [ ] Inventaire de sélection, 30 banques + 30 séries par niveau, aucune répétition évitable.
- [ ] Comparaison avant/après des modèles inchangés ; différences autorisées documentées.
- [ ] Correspondance du registre des variantes ; test de bouton après vérification ; sauvegarde, reprise, score initial.
- [ ] Rapport CSV/JSON, catalogue issu du code, empreinte et commit ; accord avant production.
- [ ] Tests Streamlit ordinateur/smartphone, Supabase et diagnostic : exécutés ou explicitement non testés.
- [ ] Aucune bloquante ou majeure ouverte ; mineures acceptées avec trace ; validation finale utilisateur.

Clôture : ______  Limites de validation : ______  Enseignements nouveaux à reporter dans le guide : ______
