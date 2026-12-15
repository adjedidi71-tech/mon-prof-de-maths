# MathiCap — Dépôt de l'application

Application pédagogique de mathématiques pour le collège (Streamlit, Supabase).
Parcours actuellement développé : 5e, chapitre 1 « Opérations », clôturé le
1er décembre 2026 (76 modèles de problèmes N7–N9 : 26 / 24 / 26).

## Documents de référence
- `HANDOFF.md` : dossier de passation (état, décisions, feuille de route).
- `docs/production/MathiCap_Kit_V2/` : guide maître V2, `LISEZ_MOI.md`,
  checklist de livraison, outils d'audit et de préparation des lots, prompts
  de contre-expertise, manifeste du chapitre 1 et preuves de validation du kit.

## Application
- `app.py` : interface, génération des séries, sauvegarde et reprise
- `banque_priorites.py` : banque des exercices du chapitre Opérations
  (référence validée : blob Git `af69779534c74baf2b7a314fc3b178dbd0754a2a`)
- `mathicap_*.py` et `auth_persistante.py` : composants métier et authentification ;
  `mathicap_saisie.py` est la seule règle de lecture des réponses numériques
  (exercices principaux, exercices similaires, diagnostic)
- `mathicap_questions_en_ligne.py` : découpage « question puis case » (N6–N9) ;
  `mathicap_defilement.py` : Mes séries, retour à la position de la carte après
  « Replier la série » en bas d'une série
- `mathicap_unites.py` : dictionnaire commun des unités admises ;
  `mathicap_format.py` : écriture française des nombres (« 19 600 », « 12,90 »)
- `docs/production/audits/` : rapports d'audit et de tests archivés par lot
- `requirements.txt` : dépendances de déploiement

Les secrets (`SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_SECRET_KEY`,
`GEMINI_API_KEY`, `GROQ_API_KEY`) sont lus via `st.secrets` : en local dans
`.streamlit/secrets.toml`, exclu de Git par `.gitignore`.

## Tests automatiques
Commande : `python -m unittest discover -p "test_*.py" -v`

- `test_banque_actuelle.py` : inventaire 26/24/26 et reclassements, structure
  des questions et réponses, diversité, reproductibilité, historique des tirages.
- `test_calculs_independants_actuels.py` : recalcul indépendant, depuis
  l'énoncé, de trois modèles représentatifs (100 tirages chacun). Pour P8-M10,
  la question 5 attend l'écart de prix positif (décision du lot 05).
- `test_competences_historique.py` : annotations de compétences des 76 modèles
  (`mathicap_competences.py`) et rattachement de l'historique des tirages au
  niveau réel des modèles reclassés (`mathicap_historique.py`).
- `test_lot_pedagogique_20261201.py` : P8-M24 Q5 (minutes restantes ou
  manquantes, recalcul indépendant), P7-M09 Q4, absence de « signé » dans
  les questions et contrôle correspondant du kit V2.
- `test_lot4_saisie_20261202.py` : lecture des nombres (« 1 000 », « 12,90 € »,
  négatifs, saisies illisibles), réaction identique de l'exercice principal,
  des exercices similaires et du diagnostic sur les 76 modèles, relecture des
  bilans historiques, corrections rédactionnelles du lot 4.
- `test_questions_en_ligne_20261215.py` : exercices N6 à N9 affichés « une question,
  puis sa case » (`mathicap_questions_en_ligne.py`) : découpage reconnu sur toute
  la banque, aucun champ ni texte perdu, retour à l'affichage habituel sinon
  (N1–N5 inchangés : réponses déjà en face des calculs).
- `test_lot4bis_saisie_affichage_20261202.py` : saisies ambiguës (« 1.000 »),
  dictionnaire des unités, écriture des nombres ≥ 1 000 sur les 76 modèles.

Le workflow GitHub `.github/workflows/test-banque.yml` exécute un contrôle de
syntaxe puis cette suite à chaque push et pull request.

Audit rapide du kit V2 (hors ligne, sans Streamlit ni Supabase), depuis
`docs/production/MathiCap_Kit_V2/` :

```sh
python audit_mathicap.py --bank ../../../banque_priorites.py --manifest manifest_chapitre1.json --oracle oracles_exemples.py --app ../../../app.py --draws 30 --series 3 --jobs 4 --out audit_rapide
```

**Limites de preuve.** Les contrôles structurels ne prouvent pas que tous les
calculs des 76 modèles sont exacts. Les recalculs indépendants (tests et
oracles du kit) ne couvrent que quelques modèles : P7-M04, P7-M08, P7-M19,
P8-M10, P8-M24 et P9-M02 (tournoi). Les autres oracles restent à écrire.

## Archives
- `archives/tests_historiques/` : six anciens tests conservés à titre
  documentaire. Ils étaient adaptés à des modèles/énoncés précédents et ne
  doivent pas être exécutés comme contrôle de la banque actuelle.
- `archives/outils_historiques/` : référentiel V1, scripts historiques et
  `validation_independante_v3.py` (archivé le 1/12/2026 : ses expressions
  régulières ne reconnaissent plus la formulation actuelle de P9-M06 et
  produisent un faux écart). Ils ne sont pas importés par l'application.
