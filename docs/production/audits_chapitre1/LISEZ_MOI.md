# Rapports d'audit historiques du chapitre 1 — absents

`HANDOFF.md` (§12.1) cite des rapports d'origine de l'audit final du 1er décembre 2026 qui devaient figurer dans ce dossier :

- `audit_mathicap_76_resultats.json`
- `MathiCap_audit_final_76_modeles.csv`
- `audit_mathicap_optimisations.json`
- `resultats_correctif.json`
- `resultats_correctif.csv`
- `audit_final.py`

**Ces fichiers n'ont pas été transmis** : ils ne figuraient pas dans `MathiCap_Kit_Production_V2.zip` reçu le 1/12/2026. Sur décision de l'utilisateur, ils ne sont pas reconstitués. Les chiffres que le dossier de passation leur attribue (76 000 tentatives, 354 000 champs, 14 000 Q5 recalculées, 35 820 comparaisons) restent donc des valeurs rapportées, non vérifiables dans le dépôt.

Preuves disponibles dans le dépôt, produites à partir de la banque de référence :

- `docs/production/MathiCap_Kit_V2/validation_chapitre1/` : validation du kit (20 tirages par modèle).
- `docs/production/audits/lot2_20261201/` : audit renforcé V2 réexécuté sur la banque inchangée (1 000 tirages par modèle). Il retrouve 76 000 tirages conformes, 354 000 champs structurels et les répartitions P7-M04, P7-M19 et P8-M10 annoncées. Il ne contient ni les 14 000 recalculs d'optimisation ni les 35 820 comparaisons de l'audit d'origine.

Si les fichiers d'origine sont retrouvés, les déposer ici tels quels, sans modification.
