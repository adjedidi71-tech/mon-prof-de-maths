# MathiCap — Kit de production V2.0

**1er décembre 2026 · Référence de travail pour les futurs chapitres**

Ce kit est indépendant de l'application en production. Conserver le ZIP et le guide dans les ressources du projet. Au début d'un chapitre, fournir le guide V2 et la dernière version réellement utilisée de l'application. Ne pas remplacer `banque_priorites.py` ou `app.py` par les démonstrateurs.

## Contenu

| Fichier | Usage |
|---|---|
| `MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md` | Référentiel complet : V1 conservé et actualisé, V3.1-E, décisions, architecture, contrôles et clôture. |
| `CHECKLIST_LIVRAISON.md` | Feuille de route opérationnelle courte. |
| `exemple_banque.py` | Démonstrateur d'un registre unique, générateur reproductible, formateur et variantes. Un seul modèle de démonstration ; pas une nouvelle banque pédagogique. |
| `audit_mathicap.py` | Audit hors ligne, rapports JSON/CSV, erreurs par graine, contrôle du sélecteur, variantes et correspondance statique. |
| `oracles_exemples.py` | Recalculs indépendants à partir des énoncés : P7-M04, P7-M19, P8-M10 et démonstrateur. À compléter pour les nouveaux modèles. |
| `manifest_chapitre1.json` | Inventaire vérifié des 76 générateurs, niveaux actifs et trois oracles exemples. |
| `manifest_exemple.json` | Modèle de manifeste à adapter. |
| `preparer_lot.py`, `spec_lot_exemple.json` | Génération d'un lot anonyme à partir de trois graines choisies ; énoncés et corrigés séparés, grilles et correspondance privée. |
| `PROMPT_PHASE_A.md`, `PROMPT_PHASE_B.md` | Prompts identiques pour Claude et Gemini, à transmettre séparément. |
| `exemple_lot_anonymise/` | Exemple produit par le script ; ne transmettre que la phase autorisée. |
| `validation_exemple/`, `validation_chapitre1/` | Preuves des tests de ce kit, distinctes de l'audit final de la banque. |
| `sources_V1/` | Archives exactes du guide et du prompt d'origine. |

## Démarrage (Python 3.10+ recommandé)

Décompresser. Ouvrir un terminal dans le dossier du kit. Aucun paquet tiers n'est requis pour les scripts. Les modules de banque importés peuvent en nécessiter ; n'exécuter que du code de confiance.

### 1. Tester le démonstrateur

```sh
python audit_mathicap.py --bank exemple_banque.py --manifest manifest_exemple.json --oracle oracles_exemples.py --require-oracles --draws 1000 --series 10 --out audit_demo
```

Attendu : 1 000 générations, 4 000 champs et 4 000 recalculs. Le statut `CONTROLES_EXECUTES_OK` ne signifie pas « validé en production ».

### 2. Contrôler le chapitre 1 sans le modifier

Mettre à disposition les fichiers **du commit de référence** `9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2`, ou une version ultérieure explicitement identifiée. Remplacer les chemins d'exemple par ceux des fichiers réels.

```sh
python audit_mathicap.py --bank /chemin/banque_priorites.py --manifest manifest_chapitre1.json --oracle oracles_exemples.py --app /chemin/app.py --draws 30 --series 3 --jobs 4 --out audit_rapide
```

Pour le passage final, remplacer `--draws 30 --series 3` par `--draws 1000 --series 30 --timeout 300`. Ajuster `--jobs` aux ressources disponibles. Sous Windows, utiliser les chemins Windows entre guillemets. Les résultats s'enregistrent progressivement ; un rapport incomplet n'est jamais un audit terminé. Un code de sortie non nul signale un échec. `--timeout` borne la durée de chaque processus de modèle et du processus de sélection ; un dépassement est un échec à investiguer, pas un modèle conforme.

`--baseline /chemin/ancienne_banque.py` compare exactement les sorties sur les graines testées pour les modèles déclarés inchangés (par défaut, tous). Pour un modèle volontairement modifié, mettre `"inchange": false` dans le manifeste **et** documenter les différences autorisées avec un test ciblé ; cela ne dispense pas de contrôler ses réponses.

### 3. Adapter à un prochain chapitre

Créer un manifeste depuis le registre réel : `id`, `niveau` effectif, `fonction`, `oracle`, et éventuellement `binaire`, `question_choix` ou `observateur`, `tolerance`, `defi_obligatoire`, `titre_correction_obligatoire`. Pour les nouveaux modèles, exiger un oracle indépendant qui renvoie un dictionnaire question → valeur depuis `id`, `titre`, `enonce`. N'utiliser ni la correction ni les attendus. Pour un choix interne qui n'est pas le champ noté, définir un observateur indépendant de l'issue réelle. `--require-oracles` impose la présence des oracles ; ne pas l'utiliser sur le manifeste historique tant que les 73 autres oracles n'ont pas été écrits.

Le sélecteur doit accepter `difficulte` (1/2/3 pour N7/8/9), `nombre`, `historique_modeles`. Pour une autre signature ou un registre dynamique, écrire un adaptateur. `--app` vérifie uniquement un dictionnaire littéral déclaré dans le manifeste (par défaut `_MC_SIM_MODELES`), sans importer Streamlit. Le futur registre central ne nécessite pas de recopier cette table ; prévoir son propre test de couverture. Les contrôles de variantes de l'audit utilisent le générateur directement et ne simulent ni le bouton, ni la persistance.

Pour les nouveaux problèmes, compléter la fiche V3.1-E, l'oracle et les cas limites. Le script ne vérifie pas automatiquement toute la grammaire, la pertinence du niveau, l'exhaustivité des scénarios N9 ou les preuves mathématiques au-delà des oracles. Ces contrôles restent obligatoires dans le processus, via des tests spécifiques et l'audit externe. Le contrôle 45–55 % sur 1 000 tirages est une alerte, pas un seuil officiel de réussite.

### 4. Préparer les contre-expertises

Choisir dans le manifeste les modèles du lot et trois graines contrastées par modèle ; vérifier visuellement les énoncés et les données, puis créer une spécification similaire à `spec_lot_exemple.json` (nouveau nom de lot, codes anonymes non ambigus, graines). Le script n'identifie pas automatiquement les cas limites et ne garantit pas que les trois graines représentent les différentes branches. Choisir ces graines après examen des résultats.

```sh
python preparer_lot.py --bank exemple_banque.py --manifest manifest_exemple.json --spec spec_lot_exemple.json --out lot_demo
```

1. Transmettre uniquement `PHASE_A/` et `PROMPT_PHASE_A.md` à chacun des deux évaluateurs. Les résultats de Claude restent séparés de Gemini.
2. À réception de toutes les lignes A, transmettre uniquement `PHASE_B/` et `PROMPT_PHASE_B.md` à chacun dans sa propre conversation.
3. Ne transmettre ni `ORGANISATEUR/` ni l'archive entière. Les documents générés sont en Markdown (convertibles en PDF si souhaité) ; relire et vérifier qu'aucune donnée privée, niveau déclaré, code interne, graine ou indice de correction n'est inclus dans A.
4. ChatGPT rapproche et vérifie les divergences, puis regroupe les propositions de corrections à valider. Archiver les rapports originaux et la version de banque. Refaire un audit ciblé si un changement affecte le sens ou les réponses.

## Validation effective du kit

- Démonstrateur : 1 000/1 000 tirages conformes, 4 000 réponses recalculées depuis l'énoncé, 10 variantes directes, 10 banques et 10 séries, choix 472 A / 528 B.
- Banque de référence : 1 520/1 520 tirages (20 par modèle), 7 080 champs structurels, 260 réponses recalculées (3 modèles), 760 variantes directes, 9 banques et 9 séries. Premier passage CLI interrompu par la durée de session après 42 modèles ; second passage parallèle via les fonctions du script, complet. Le rapport le précise. Ce n'est pas un nouvel audit final de 76 000 tirages.
- Tests négatifs : valeur NaN et correspondance manquante dans un registre de test détectées. Export de lot : 1 modèle, 3 tirages, dossiers A et B distincts et correspondance organisateur séparée.
- Pas de test Streamlit/Supabase avec ce kit. Le contrôle statique sur un fichier app.py réel reste à inclure au prochain passage complet ; le registre de référence avait été vérifié sur GitHub lors du correctif. Pas de nouvelle publication du kit sur GitHub ni de modification de la banque validée.

Le kit est utilisable pour la conception, la standardisation et les audits. Il ne contient pas les oracles des 76 modèles ni un système d'arbitrage automatique des évaluations externes ; ces éléments doivent être construits au fil des futurs chapitres. Les seuils de test et l'architecture standard sont des choix méthodologiques proposés, non de nouvelles règles de difficulté.
