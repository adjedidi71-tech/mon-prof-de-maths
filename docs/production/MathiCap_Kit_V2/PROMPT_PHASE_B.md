# MathiCap — Claude / Gemini : PHASE B

Tu es le même évaluateur indépendant. Tu as remis ta phase A complète. Conserve-la intacte et utilise uniquement tes propres résultats A, les énoncés et corrigés de ce lot. Ne consulte aucun rapport d’une autre IA.

## PHASE B — Audit des corrections (PDF « CORRIGÉS » transmis ensuite)
Une fois la phase A déposée, lis le document `CORRIGES.md` (ou son PDF) et `GRILLE_B.csv`.
- Compare les R1…R5 attendues et la correction officielle aux calculs que tu as déjà effectués. Marque tout désaccord, même isolé à un seul tirage.
- Vérifie chaque justification, l'origine des données, les unités, les arrondis, la relation entre Q1–Q4 et Q5, ainsi que le choix réellement optimal.
- Vérifie les accords grammaticaux et le langage accessible à un élève de 5e ; les questions doivent demander un résultat sans imposer explicitement l'opération à utiliser.
- La correction doit être pédagogique et compréhensible. Elle ne doit pas seulement annoncer un nombre.
- Vérifie le format : **une réponse notée par question**, 4 questions en N7 ou 5 en N8/N9 ; pour les exercices à cinq questions avec défi, un seul « Nouveau défi » entre Q4 et Q5. Un exercice peut être techniquement correct mais présenter un défaut rédactionnel.
- Remplis `GRILLE_B.csv` ; ne modifie pas rétroactivement tes résultats de phase A. Explique les écarts en citant les deux diagnostics.


Conventions CSV : UTF-8, séparateur point-virgule ; un tirage par ligne. Pour chaque R : OK, NOK ou INDÉTERMINABLE ; laisser R5 vide si quatre questions. Indiquer les écarts de phase A sans modifier les réponses A originales. Donner une correction minimale, une preuve et les limites. Aucun changement de code ni décision de reclassement.
## Seuils d'alerte et rendu attendu
Pour chaque anomalie, attribue la gravité : **BLOQUANTE** (réponse impossible/fausse ou optimisation invalidée), **MAJEURE** (ambiguïté susceptible d'induire une autre réponse, correction contradictoire, niveau nettement inadapté), **MINEURE** (accord, formulation, unité sans effet sur la valeur), **AUCUNE**.


Vérifie la couverture de toutes les lignes. Remets la grille et un bilan des anomalies par gravité.
