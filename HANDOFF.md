# MathiCap Collège — dossier de passation à Claude

**Version de la passation : 1.0 — 1er décembre 2026**  
**Dépôt :** [adjedidi71-tech/mon-prof-de-maths](https://github.com/adjedidi71-tech/mon-prof-de-maths)  
**Branche de production de référence :** `main`  
**Dernier commit vérifié :** [`9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2`](https://github.com/adjedidi71-tech/mon-prof-de-maths/commit/9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2) — activation des exercices similaires pour les 76 modèles validés.  
**État :** chapitre 1 « Opérations », classe de 5e, clôturé pour la banque et les tests fonctionnels convenus ; nouveau cycle de standardisation achevé sous forme de kit hors production ; chapitre 2 non commencé.

## Mode d'emploi de cette passation

Claude reprend le rôle de développeur principal de MathiCap, avec accès au dépôt, mais sans l'historique de nos échanges. Ce document transmet les décisions et les méthodes, pas seulement la description du logiciel. Lire en priorité les sections 0, 5, 8, 9 et 12, puis examiner le code de la version courante. Le **guide maître V2** et le **kit de production V2** sont les annexes opérationnelles de ce dossier.

**Hiérarchie des sources :** une décision explicite récente de l'utilisateur prime sur un guide ancien ; le code réellement déployé et les résultats des tests déterminent ce qui fonctionne. Ne pas confondre une intention, un prototype, un test local, une publication GitHub et une validation en production.

Marqueurs de fiabilité utilisés : **VALIDÉ** = confirmé par l'utilisateur ou par les tests spécifiés ; **CODE** = constat direct sur les fichiers du commit de référence ; **À VÉRIFIER** = couverture ou comportement non établi ; **PROPOSITION** = recommandation, pas une modification déjà approuvée. Le dossier ne contient aucune valeur de clé ou de jeton.

---

## 0. Instructions permanentes pour le développeur

- Travailler en français, avec précision, concision, rigueur mathématique et neutralité. Les messages à l'élève restent simples, encourageants et adaptés à l'âge.
- L'utilisateur souhaite avancer par lots cohérents, avec un test global à la fin, sans validations intermédiaires répétitives. Exécuter de manière autonome les tâches techniques raisonnablement réversibles ; réserver les questions aux choix qui changent le contenu, le périmètre, la difficulté, l'architecture ou les comportements validés.
- Avant toute modification : lire les vrais fichiers concernés, retrouver la cause, identifier les appels et dépendances, vérifier le commit de départ. Ne pas inventer de numéros de ligne, de fonction ni de chemin. Si une manipulation manuelle est requise, donner des repères exacts (texte à rechercher, bloc avant/après).
- Préférer des modifications minimales, une source unique de vérité et un fichier consolidé. Éviter les correctifs superposés qui laissent des dépendances invisibles. Ne pas réécrire un module fonctionnel uniquement pour le rendre plus élégant.
- Préserver l'authentification, les sessions persistantes, la sauvegarde Supabase, la reprise, la notation et les données de l'élève. Pas de suppression de données réelles ni de modification destructive de schéma sans décision explicite.
- Les changements pédagogiques soumis à validation doivent être présentés ensemble, idéalement en PDF : ancien passage barré, proposition nouvelle soulignée en vert ; identifier chaque modèle et la question/réponse concernée, expliquer l'effet éventuel sur l'attendu. Respecter les propositions refusées. Ne pas appliquer un changement de sens avant validation.
- Tester et livrer le résultat dans la réponse en cours ; ne pas prétendre avoir exécuté des tests ou publié du code si ce n'est pas le cas. Indiquer clairement les blocages, écarts et limites.
- Maintenir `HANDOFF.md` et le guide maître après chaque chapitre ou décision importante. Les conserver avec le projet, pas uniquement dans la mémoire d'une conversation.

## 1. Vision et objectifs

### 1.1 Produit et public

MathiCap (ancien nom « Mon Prof de Maths ») est une application web éducative de mathématiques en français, destinée à terme aux collégiens de **6e, 5e, 4e et 3e**. Le nom de marque est MathiCap ; « MathiCap Collège » identifie le produit. Une version lycée reste une possibilité de long terme, non un chantier ouvert. Le projet est à vocation pédagogique personnelle, non marchande à ce stade. Le premier parcours développé est la 5e, initialement pour une élève de cet âge ; ne pas inscrire d'informations familiales dans le dépôt.

Le produit doit être utilisable sur ordinateur (Windows, navigateur, Chromebook) et smartphone, sans installation locale obligatoire pour l'élève. Une interface responsive et une connexion persistante permettent de travailler à son rythme et de retrouver ses séries sur plusieurs appareils.

**Objectif :** comprendre, acquérir les automatismes, appliquer les connaissances dans des situations progressivement plus complexes, apprendre de ses erreurs et mesurer les compétences réellement maîtrisées. La finalité n'est pas seulement le nombre de bonnes réponses ni le volume d'exercices générés.

### 1.2 Principes de conception

- Progression N1 à N9 à l'intérieur d'un chapitre, distinguant automatismes, entraînement et résolution de problèmes.
- Variations numériques fiables et diversité des structures mathématiques, pas uniquement des prénoms ou des contextes.
- Correction détaillée accessible à l'élève, sans dévoiler l'opération à exécuter dans la question.
- Possibilité de refaire un exercice du même type et du même niveau indépendamment du score de la série principale.
- Suivi des premières réponses autonomes ; l'élève peut se corriger sans réécrire artificiellement son résultat initial.
- Génération locale déterministe/testable autant que possible ; une IA générative n'est pas un oracle de vérité mathématique.
- Pas de gamification au détriment de la compréhension ; contextes réalistes et variés (école, sciences, sport, culture, lecture, dessin, jeux vidéo, manga, collections), sans laisser un thème dominer.

### 1.3 Langue et expérience

Interface intégralement en français, tutoiement de l'élève, phrases courtes, vocabulaire accessible au collège, unités explicites et virgule décimale française. Éviter le jargon de programmation et les consignes ambiguës. Le logo MathiCap est conservé comme identité principale, le mot « collège » distinguant cette version. Ne pas relancer une refonte graphique générale sans objectif précis.

## 2. État actuel (au 1er décembre 2026)

### 2.1 Ce qui fonctionne et ce qui reste à faire

| Fonction | État réel | Commentaire |
|---|---|---|
| Site Streamlit et navigation | VALIDÉ sur les parcours testés | En-tête responsive, accueil, sélection de classe, recherche, profil, navigation vers exercices et séries. |
| Classes | PARTIEL | `CLASSES_MATHICAP = ("6e", "5e", "4e", "3e")`. `mathicap_accueil.py` bloque explicitement les exercices 5e pour les autres classes ; celles-ci sont en préparation. |
| Authentification | CODE + tests historiques positifs | Supabase Auth : e-mail/mot de passe, pseudo, confirmation, récupération et changement de mot de passe ; sessions persistantes. Le scénario de renouvellement complet sur 30 jours n'a pas été revalidé ici. |
| Chapitre 1, N1–N6 | VALIDÉ selon tests utilisateur précédents | Génération locale, cinq sous-notions mélangées ; vérifier la couverture complète lors de tout ajout. Pas de nouvel audit indépendant exhaustif des N1–N6 dans la dernière session. |
| Chapitre 1, N7–N9 | VALIDÉ | 76 modèles actifs (26/24/26), 76 000 tentatives réussies après corrections ; audit externe en cinq lots, puis tests Streamlit confirmés. |
| Exercices similaires | VALIDÉ sur N7–N9 après correctif du 1/12 | 76/76 modèles actifs reconnus ; l'utilisateur a confirmé « test ok ». N1–N6 pris en charge par notion identifiée, chapitre 1. |
| Sauvegarde/reprise des séries | VALIDÉ sur scénarios convenus | Supabase, sauvegarde automatique, reprise après actualisation et changement de série ; préservation des scores initiaux. Concurrence et isolation à recontrôler sur tout changement. |
| Mes séries | CODE + validations historiques | Filtres chapitre/niveau/avancement, pagination 5/10/20, numérotation par chapitre, série ouverte et sélecteur. Préserver ouverture dans la même page, repli et état des filtres. |
| Cours et QCM | CODE, chapitre 1 | Modules autonomes avec cours, banque de questions, démarrage/reprise, résultats/progression. Pas d'audit complet de chaque QCM pendant la clôture N7–N9. |
| Diagnostic / bilan / entraînement ciblé | PARTIEL | Modules et tables dédiés présents ; premier résultat autonome, bilan par compétences, conseils et entraînement ciblé. Registre de compétences historique incomplet, voir §8. Ne pas présenter les 76 modèles comme tous annotés. |
| Autres chapitres de 5e | NON FINALISÉS | Catalogue présent ; code contient des chemins d'IA et des exercices de repli, dont des messages « Exercices à développer ». Ils ne constituent pas une banque validée. |
| Parcours conseillé | MAQUETTE / PARTIEL | `mathicap_accueil._page_en_preparation` propose un parcours chapitre 1, les étapes non développées sont annoncées. |
| Mon Prof IA | NON CONNECTÉ | Page explicitement en préparation. Ne pas la confondre avec les appels Gemini/Groq des autres chapitres. |
| Fiches de révision / évaluations et autres classes | PRÉVU / À CADRER | Présence de rubriques préparatoires possible ; aucune preuve de fonctionnalité complète. |
| Kit de production V2 | LIVRÉ hors production | Guide, registre exemple, audit générique, préparation des lots, prompts A/B et résultats ; pas encore dans GitHub ni intégré à Streamlit. |

**Ne pas rouvrir le chapitre 1 pour reclasser ses modèles d'après le référentiel V3.1-E.** Les défauts techniques avérés ou nouveaux risques doivent être isolés, testés et arbitrés, sans annuler les validations pédagogiques.

### 2.2 Chronologie récente à conserver

- 22 novembre : guide maître V1, mise à jour des tests historiques ; banque 26/24/26. Les anciens tests sont archivés, pas des critères de validation actifs.
- 25 novembre et jours suivants : Claude et Gemini auditent les modèles anonymisés, indépendamment, trois tirages par modèle, phases A puis B ; consolidation et arbitrage en cinq lots.
- 1er décembre : validation groupée des corrections, notamment MC073, MC021, MC055 ; audit final de non-régression, détection de P8-M10, harmonisation N7/N9 et équilibrage P7-M04 ; nouvelle banque auditée et publiée.
- 1er décembre : le test fonctionnel révèle le bouton similaire absent pour une partie de la banque. Ajout de 45 correspondances dans `app.py` ; retest positif par l'utilisateur.
- 1er décembre : clôture fonctionnelle du chapitre 1, puis **capitalisation V2** décidée par l'utilisateur. C'est le dernier chantier achevé avant la passation. Voir §12 pour le contenu exact et les commandes.

## 3. Architecture technique

### 3.1 Stack et versions

| Élément | Réalité du dépôt |
|---|---|
| Langage | Python 3 ; la version exacte du runtime Streamlit Cloud n'a pas été vérifiée. Le kit recommande Python 3.10+ et les artefacts locaux de l'audit sont issus d'un environnement Python 3.13 (ne pas imposer cette version à la production). |
| Interface / serveur | Streamlit, **`streamlit==1.66.0`** dans `requirements.txt` ; usage de `st.session_state`, `st.query_params`, `st.fragment`, composants navigateur et CSS/HTML. |
| Base / authentification | Supabase (PostgreSQL, Auth, Storage), SDK `supabase` ; version non épinglée. |
| IA externe | `google-genai`, `groq` ; versions non épinglées. `generer_exercice_ia` utilise la chaîne `gemini-3.8-flash` et `generer_exercice_groq` `openai/gpt-oss-20b` dans le code vérifié. Disponibilité effective de ces modèles/API non testée ici. |
| Images | `pillow` (PIL), version non épinglée ; traitement des avatars. |
| Tests | `unittest` (README), scripts Python autonomes, exports Markdown/CSV/JSON ; pas de build frontend séparé. |
| Hébergement | Streamlit Community Cloud, dépôt GitHub. URL de l'application et réglages actuels de visibilité à vérifier auprès de l'utilisateur ou dans la console de déploiement. |

### 3.2 Arborescence et fichiers réellement constatés

Le tableau ci-dessous est l'inventaire des modules importants directement lus ou mentionnés par le README ; il n'est pas un relevé exhaustif de tous les assets, scripts SQL ou tests. Faire `git ls-files` au démarrage pour compléter. Ne pas créer un fichier supposé déjà existant.

| Chemin | Rôle / symboles importants |
|---|---|
| `app.py` (~9 200 lignes) | Point d'entrée Streamlit. Auth, profil/avatar, en-tête, recherche, catalogue `CHAPITRES_MATHICAP`, création/reprise de séries, exercices N1–N6, routage N7–N9, affichage, notation, sauvegarde, variantes et diagnostic. |
| `banque_priorites.py` (~12 300 lignes) | Banque paramétrée N7–N9 du chapitre 1. `generer_exercices_priorites(difficulte, nombre=1, historique_modeles=None)` ; 76 fonctions actives `generer_modele_*`, wrappers successifs, exemples statiques historiques `BANQUE_PRIORITES` / `REPONSES_PRIORITES`. |
| `mathicap_accueil.py` | Navigation responsive, accueil, styles communs `_styles`, pages préparatoires, `afficher_interface_mathicap`, `_aller_vers`. Arrêt `st.stop()` pour éviter le rendu non pertinent. |
| `auth_persistante.py` | Persistance navigateur et serveur : `creer_jeton`, `empreinte_jeton`, `expiration_session`, `enregistrer_session`, `verifier_session`, `supprimer_session`, `enregistrer_jeton_navigateur`, `lire_jeton_navigateur`, `effacer_jeton_navigateur`. |
| `mathicap_cours_qcm.py` | Cours/illustrations, `LESSONS`, `QUESTION_BANK`, `afficher_cours`, `afficher_qcm`, `_tirer_questions`, `_demarrer`, `_ouvrir_serie_qcm`, `_sauvegarder_partie_en_cours`, `_score_qcm`. |
| `mathicap_qcm_banque_plus.py` | Enrichissement de la banque QCM, `enrichir_banque`, calculs notamment via `Decimal`. |
| `mathicap_qcm_resultats.py` | `enregistrer_partie`, `enregistrer_resultat`, `charger_parties`, `charger_partie`, `questions_deja_vues`, `charger_resultats`, `afficher_progression_qcm`. Gestion du compte valide avant accès privé. |
| `mathicap_diagnostic.py` | `MARQUEUR`, `premier_bilan`, `enregistrer_premier_evenement`, `charger_indicateurs_autonomes`, `resumer_indicateurs_autonomes`. Premier événement pédagogique immuable. |
| `mathicap_competences.py` | `CODES_PAR_MODELE`, `CHAMPS_PAR_MODELE`, `LIBELLES_ACCEPTES_PAR_MODELE`, `competences_par_question`. Annotation par modèle, schéma et libellé stricts ; dette de couverture (31 IDs). |
| `mathicap_adaptatif.py` | `questions_pedagogiques`, `resumer_questions`, `analyser_bilan`, `conseil_argumente`, sélection des difficultés/entraînement. |
| `mathicap_tableau_bilan.py` | `charger_evenements`, `calculer_bilan`, `afficher_tableau_series`, tableau et détail des résultats pédagogiques. |
| `requirements.txt` | Dépendances d'exécution. |
| `README.md` | Instructions existantes, tests du 22/11, politique des archives. |
| `archives/tests_historiques/` | Six anciens tests documentaires selon README. Ne pas les lancer comme tests de la banque actuelle. |
| `archives/outils_historiques/` | Ancien référentiel et scripts non importés dans l'application. |
| `test_*.py` | Suite `unittest` mentionnée par README ; noms individuels à inventorier avec `git ls-files` (pas de liste exhaustive obtenue ici). |
| `HANDOFF.md` | Ce document, à enregistrer à la racine. |
| `docs/production/MathiCap_Kit_V2/` | **Chemin proposé, pas encore présent sur GitHub** : destination pour les annexes de capitalisation fournies séparément. |

`mathicap_modele_cours.py` n'a pas été trouvé sur `main` : c'était un chantier d'essai, pas une dépendance à inventer ou réintroduire. La recherche de branches a renvoyé `main`, `essai-modele-cours` et `maintenance-tests-banque-20261122` (liste potentiellement paginée). Des suppressions de branches avaient été demandées auparavant ; ne pas présumer que toutes ont été réalisées ni supprimer une branche sans vérifier son contenu et l'accord de l'utilisateur.

### 3.3 Flux de données — exercices

```text
Navigateur / Streamlit
  -> compte élève et classe -> chapitre / catégorie / niveau / taille
  -> app.py : génération locale N1–N6 ou sélection de banque N7–N9
  -> ajout des métadonnées mathicap_chapitre / mathicap_partie / mathicap_niveau
  -> sauvegarder_serie : snapshot des exercices + JSON réponses + code de reprise
  -> widgets (serie_version, numéro, id du champ) -> sauvegarde automatique
  -> vérification / premier événement pédagogique -> correction affichée
  -> variante similaire après saisie complète et vérification
  -> Mes séries / profil / bilan / reprise : relecture du snapshot Supabase
```

- `generer_exercice(chapitre, partie, difficulte, type_exercice)` gère les exercices locaux. Pour le chapitre 1 et N1–N6, les notions sont mélangées ; le programme enregistre la vraie notion de chaque exercice.
- Pour les problèmes du chapitre 1, `generer_exercices_priorites` remplace les exemples statiques par les générateurs actifs, en prenant l'historique récent. **Attention : la sélection actuelle génère tous les modèles du niveau avant d'en choisir le nombre demandé.** Une exception dans un seul modèle peut donc faire échouer une série entière.
- `_mathicap_historique_modeles_priorites(eleve_id, difficulte)` combine un cache de session (60 IDs mémorisés) et jusqu'à 150 séries du même élève lues depuis Supabase. Le sélecteur privilégie les modèles inconnus ou les moins récemment vus ; les égalités de priorité sont aléatoires. Ne pas promettre l'absence de répétition si la capacité est insuffisante ou si l'historique n'est pas disponible.
- `sauvegarder_serie(exercices)` exige un élève connecté, crée un code, insère un snapshot, exige une confirmation serveur, retient `serie_id_actuel` et initialise le cache de réponses.
- `recuperer_serie(code)` filtre à la fois sur `code_reprise` et `eleve_id`. Le code de reprise seul ne doit pas permettre d'accéder au travail d'un autre élève.
- `sauvegarder_reponse(code, numero, reponse, *, champ_id=None)` met à jour uniquement la réponse concernée via un contrôle de révision optimiste ; clé réservée `__mc_revision_sauvegarde_v1`. Quatre tentatives maximum, relecture en cas de concurrence. Ne pas reconstituer tout le JSON à partir de widgets manquants.
- `enregistrer_reponse_auto`, `enregistrer_reponse_texte_auto`, `enregistrer_reponses_banque_auto` pilotent les callbacks. `_mathicap_afficher_serie_et_reponses` est un `@st.fragment` ; le but est de conserver la stabilité du défilement et de ne pas réexécuter inutilement l'en-tête.
- Une série enregistrée conserve ses anciens énoncés, réponses attendues et corrections ; une nouvelle banque n'est pas un mécanisme de migration automatique des séries existantes.

### 3.4 Exercices similaires — contrat impératif

Dans `app.py`, `_MC_SIM_MODELES` associe l'ID à la fonction de `banque_priorites.py`. Il contient, depuis `9f6d812`, les **76 modèles actifs et 15 correspondances historiques**. Pour N1–N6, on s'appuie sur le chapitre et la sous-notion. Pour N7–N9, le modèle exact est régénéré.

Fonctions à connaître : `_mc_sim_modele_supporte`, `_mc_sim_generer_meme_notion`, `_mc_sim_limite`, `_mc_sim_original_termine`, `_mc_sim_termine`, `_mc_sim_bloc`, `_mc_sim_variantes`, `_mc_sim_ecrire_variantes`, `_mc_sim_afficher_variante`, `_mc_sim_evaluer`, `_mc_sim_mettre_a_jour_reponse`, `_mc_sim_supprimer_derniere`.

- Connexion et série enregistrée obligatoires ; métadonnées `mathicap_chapitre`, `mathicap_partie`, `mathicap_niveau` valides. Limite actuelle au chapitre `1. Opérations` ; les autres chapitres devront être raccordés explicitement.
- Le bouton « Essayer un exercice similaire » n'apparaît qu'après **toutes les réponses évaluables saisies et vérifiées**, bonnes ou fausses. La rédaction libre n'est pas une condition de notation automatique. La valeur numérique zéro est une vraie réponse.
- Les variantes 2a, 2b… sont indépendantes ; au maximum **4 par original N1–N6, 2 par original N7–N9**. Le bouton se déplace sous la dernière variante, laquelle doit aussi être terminée avant la suivante. Anciennes variantes repliables ; possibilité de supprimer la dernière avec confirmation.
- La génération tente jusqu'à 10 fois de produire un énoncé différent de l'original et des variantes existantes ; elle ne doit pas changer de notion ou de niveau.
- Stockage dans la clé `__mathicap_similaires_v1` du JSON `reponses` ; ne pas introduire une table supplémentaire pour cette fonction ni modifier le score de la série principale. La variante n'est affichée comme créée que lorsque sa sauvegarde a réussi.
- Les anciennes séries sans métadonnées fiables restent consultables ; ne pas leur inventer une notion. Toute extension à un nouveau chapitre doit garantir la couverture du registre et les mêmes règles UX/persistance.

### 3.5 Stockage, services et sécurité

| Ressource Supabase | Données / usage |
|---|---|
| Auth (utilisateurs) | E-mail, mot de passe géré par Supabase Auth ; métadonnées de profil, pseudo/classe selon code. |
| `series_exercices` | Colonnes observées : `id`, `eleve_id`, `code_reprise`, `exercices`, `reponses`, `progression`, `created_at`. JSON des exercices et réponses, marqueurs réservés ; vérifier le schéma réel et les contraintes avant migration. |
| `sessions_persistantes` | Jeton de session persistant et expiration côté serveur ; `auth_persistante.py` hache le jeton avec SHA-256, stockage local du jeton navigateur via composant Streamlit. Expiration/renouvellement sur 30 jours ; la durée réelle du parcours de reconnexion reste à tester. |
| `mathicap_diagnostic_premiers` | Premières vérifications/autonomie ; `mathicap_diagnostic.py` et `mathicap_tableau_bilan.py`. Le marqueur JSON `__mc_diag_actif_v1` identifie les nouvelles séries suivies. |
| `mathicap_qcm_resultats` | Parties QCM en cours/terminées, réponses, score, notion, historiques et reprise. Accès par compte valide, sauvegarde via SDK. |
| Bucket `mathicap-avatars` | Avatars traités avec Pillow ; vérifier droits d'accès, chemin par utilisateur, suppression et redimensionnement. |

`connexion_supabase()` utilise la clé standard ; `connexion_supabase_privee()` la clé serveur privilégiée, également utilisée par `mathicap_qcm_resultats._client_prive`. **La clé serveur ne doit jamais être envoyée au navigateur ni enregistrée dans Git.** Toute requête privilégiée doit contrôler l'identité et la propriété des données. Ne pas supposer que les règles RLS protègent une clé privilégiée. Les politiques RLS, les scripts SQL d'origine et le schéma complet de production n'ont pas été audités dans cette passation. Vérifier leurs noms avec `git ls-files`, puis la console Supabase. Le code de diagnostic indique explicitement qu'un script SQL du « projet 2 » doit être installé ; ne pas inventer son nom ni lancer un SQL destructif.

Le diagnostic distingue la première vérification autonome de la progression ultérieure. L'application peut refuser une vérification/une ouverture de correction si elle n'a pas pu enregistrer l'événement ; ne pas contourner cette protection en supprimant le diagnostic. Les conseils ciblés utilisent les compétences évaluées, pas seulement le score brut. Toute donnée historique non interprétable doit rester « non annotée » plutôt que recevoir une attribution inventée.

## 4. Installation, lancement, tests et déploiement

### 4.1 Récupération du code

```bash
git clone https://github.com/adjedidi71-tech/mon-prof-de-maths.git
cd mon-prof-de-maths
git switch main
git pull --ff-only origin main
git rev-parse HEAD
git status --short
git ls-files
```

Si Claude dispose déjà d'un clone, ne pas recloner ni écraser ses modifications locales. Pour comparer à l'état validé : `git show 9f6d812:app.py`, `git show 9f6d812:banque_priorites.py`. Ne pas faire de `reset --hard` ni de push forcé sur `main`. Dans le doute, créer un worktree ou une branche de travail.

### 4.2 Environnement local

Utiliser de préférence la version Python réellement configurée dans Streamlit Cloud. Elle n'est pas documentée par un fichier de version identifié : `runtime.txt`, `.python-version` et `.streamlit/config.toml` n'ont pas été trouvés sur `main` lors du contrôle. Exemple de préparation (à partir de la racine) :

```bash
python -m venv .venv
# Linux / macOS / Chromebook avec environnement Linux :
source .venv/bin/activate
# Windows PowerShell, à la place de source : .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python --version
python -m pip show streamlit supabase google-genai groq pillow
```

Sous Windows, `py -m venv .venv` est une alternative si `python` n'est pas dans PATH. Si PowerShell bloque l'activation, utiliser `.venv\Scripts\python.exe -m pip ...` et `.venv\Scripts\python.exe -m streamlit ...` sans changer une politique de sécurité inutilement.

Dépendances exactes observées :

```text
streamlit==1.66.0
supabase
google-genai
groq
pillow
```

La reproductibilité des versions non épinglées doit être améliorée après capture d'un environnement réellement fonctionnel, pas par choix de versions arbitraires.

### 4.3 Configuration privée — noms uniquement

Le code lit **`st.secrets`**, et non un chargeur `.env` générique. Pour le local, configurer `.streamlit/secrets.toml` hors versionnement ; pour le cloud, les Secrets dans les paramètres de l'application. Les noms réellement lus sont :

| Nom | Rôle |
|---|---|
| `SUPABASE_URL` | URL du projet Supabase. |
| `SUPABASE_KEY` | Clé standard du client/Auth. |
| `SUPABASE_SECRET_KEY` | Clé privilégiée côté serveur (ne jamais divulguer). |
| `GEMINI_API_KEY` | Appels `google-genai` du chemin IA. |
| `GROQ_API_KEY` | Appels Groq du chemin de secours. |

Les trois noms Supabase sont nécessaires au démarrage car les clients sont initialisés dans `app.py` ; les clés IA sont utilisées sur les chemins concernés, pas par la banque déterministe du chapitre 1. Aucune valeur n'est fournie. Obtenir l'accès légitime à un projet de test, pas aux secrets de production par message, et ne jamais utiliser les données réelles d'élèves pour des essais destructifs.

**Important :** aucun `.gitignore` à la racine n'a été trouvé lors de la lecture du dépôt. Vérifier avant de créer des fichiers locaux et ajouter des exclusions explicites pour `.streamlit/secrets.toml`, `.venv/`, `__pycache__/`, `.env*`, exports privés (en préservant un éventuel fichier d'exemple sans secret). Ne jamais faire `git add .` à l'aveugle. Ne pas publier de résultats contenant des données d'élève. Pour vérifier ce qui serait ajouté, `git status --short` et `git diff --cached`.

### 4.4 Lancement et tests

```bash
python -m streamlit run app.py
```

URL locale habituelle : `http://localhost:8501`. Le navigateur et les identifiants de test sont nécessaires pour les parcours authentifiés. La banque et le kit d'audit fonctionnent hors ligne, indépendamment de Streamlit/Supabase et des clés IA.

```bash
# Contrôle de syntaxe des modules principaux (sans les exécuter)
python -m py_compile app.py banque_priorites.py mathicap_accueil.py auth_persistante.py mathicap_diagnostic.py mathicap_competences.py mathicap_adaptatif.py mathicap_tableau_bilan.py mathicap_cours_qcm.py mathicap_qcm_banque_plus.py mathicap_qcm_resultats.py
# Suite existante : commande du README
python -m unittest discover -p "test_*.py" -v
```

La suite `unittest` du README (22 novembre) couvre inventaire 26/24/26, structure, diversité, reproductibilité, historique et trois oracles représentatifs (100 tirages chacun). Elle n'a pas été relancée lors de cette passation : vérifier que les assertions restent adaptées aux modifications du 1/12. Distinguer une assertion obsolète d'une régression réelle ; ne pas supprimer un test uniquement parce qu'il échoue. Ne pas exécuter les six anciens tests archivés comme critères de la banque actuelle. Voir §12 pour les commandes du kit V2, qui a ses propres rapports.

### 4.5 Build et publication

Pas de build séparé Node/npm, d'image Docker, de binaire ou de commande de compilation de site identifié : Streamlit exécute `app.py` et installe `requirements.txt`. La compilation Python ci-dessus est un contrôle de syntaxe, pas un build de production. Vérifier l'existence de workflows ou d'autres configurations via `git ls-files` plutôt que d'inventer une CI.

Procédure recommandée, sur branche de travail :

```bash
git switch -c dev/chapitre-02
# ... modifications localisées et tests ...
git diff --check
git status --short
git diff
git add <fichiers-valides>
git diff --cached
git commit -m "MathiCap : [chapitre] description précise du lot"
git push -u origin dev/chapitre-02
```

Remplacer `<fichiers-valides>` par les chemins réels (ce n'est pas une commande à copier telle quelle). La convention `dev/chapitre-02` est une proposition, pas une branche existante. Faire tester le lot, recueillir l'autorisation de publier, intégrer sans écraser d'autres changements. Pour une intégration contrôlée : PR vers `main` ou commit ciblé, puis vérifier SHA et fichiers modifiés.

Dans Streamlit Community Cloud, vérifier le dépôt, la branche `main`, le fichier d'entrée `app.py`, le runtime Python et les Secrets. Le déploiement habituel suit la mise à jour de la branche, mais contrôler effectivement le redéploiement et les logs avant d'annoncer le succès. Pas de commande CLI de déploiement confirmée. Ne pas rendre l'application plus publique sans accord : l'utilisateur a demandé une visibilité privée par défaut. Le dépôt a été rendu public historiquement ; la visibilité exacte actuelle de l'application n'a pas été contrôlée, ne pas confondre dépôt et site.

Test de production minimal : compte de test, création N1/N7/N8/N9, réponse juste/fausse/zéro, correction, variante et limite, reprise après actualisation, changement de série, diagnostic, QCM, mobile et PC. En cas de défaut, identifier le commit, corriger sur une branche ou revenir via un revert ciblé autorisé ; conserver l'historique et les données.

## 5. Contenu pédagogique — référentiel à préserver

### 5.1 Catalogue de 5e constaté dans `CHAPITRES_MATHICAP`

| Chapitre | Sous-notions actuellement affichées |
|---|---|
| 1. Opérations | Addition, soustraction et multiplication de nombres décimaux ; division euclidienne, multiples et diviseurs ; division par un nombre décimal ; priorités opératoires ; distributivité simple. |
| 2. Nombres relatifs | Les nombres relatifs ; repérage sur une droite graduée ; repérage dans un repère orthogonal du plan ; comparaison de nombres relatifs. |
| 3. Addition, soustraction de nombres relatifs | Simplification d'écriture ; addition ; soustraction ; enchaînement d'additions et de soustractions. |
| 4. Nombres rationnels | Comparaison de fractions ; comparaison de proportions ; addition et soustraction de fractions ; résolution de problèmes avec des fractions. |
| 5. Puissances | Carré et cube ; carrés des entiers 0 à 12 ; calculs avec puissances simples ; valeur d'une expression contenant une puissance. |
| 6. Calcul littéral | Produire des expressions ; valeur d'une expression ; somme/produit ; distributivité simple ; test d'égalité ; équation du 1er degré. |
| 7. Représentation de l'espace | Perspective cavalière et patrons ; unités volume/capacité ; volumes pavé droit/prisme droit ; aire du disque ; volume du cylindre. |
| 8. Transformations, angles | Symétrie centrale/demi-tour ; propriétés conservées ; centre/axe de symétrie ; figures usuelles ; vocabulaire des angles ; angles alternes-internes et correspondants. |
| 9. Triangles | Somme des angles ; construction ; médiatrices ; médiatrices du triangle rectangle ; aire et hauteurs ; médianes. |
| 10. Parallélogrammes | Connaître/reconnaître ; rectangles, losanges, carrés ; aire ; unités de longueur et d'aire. |
| 11. Statistiques | Effectif, fréquence ; moyenne ; représentations graphiques. |
| 12. Probabilités | Expérience et événement ; probabilité d'une issue ; probabilité d'un événement. |
| 13. Proportionnalité | Pourcentages ; proportions ; situations proportionnelles ou non ; linéarité/retour à l'unité ; coefficient ; graphique ; produire une formule. |
| 14. Fonctions | Expression d'une grandeur en fonction d'une autre ; interprétation de tableau/graphique ; formule vers tableau ; produire une formule. |

Ce catalogue est celui du code, **pas une attestation de conformité officielle ni une preuve que les chapitres 2 à 14 sont réalisés**. La référence réglementaire applicable à la 5e a été vérifiée lors de cette passation : [Bulletin officiel n° 10 du 5 mars 2026, arrêté du 18 février 2026, NOR MENE2602912A](https://www.education.gouv.fr/bo/2026/Hebdo10/MENE2602912A), notamment l'article 3. Le nouveau programme s'applique en 5e en 2026–2027, en 4e en 2027–2028 et en 3e en 2028–2029. Pour la 6e, vérifier séparément le programme du cycle 3.

**Premier rapprochement avec le programme officiel** ([annexe 2, PDF officiel](https://www.education.gouv.fr/sites/default/files/document/Annexe%202%20%E2%80%93%20Programme%20de%20math%C3%A9matiques%20pour%20le%20cycle%204-480716.pdf), pages PDF 1, 7–8 et 12, consultées le 1/12/2026) :

| Périmètre MathiCap | Correspondance ou point à vérifier |
|---|---|
| Chapitre 1 | Les opérations, la division décimale, les priorités, la distributivité et les multiples/diviseurs sont bien au programme. Mesurer aussi la couverture des critères de divisibilité et de la traduction d'une situation en expression. |
| Chapitre 2 | Prévoir définition, signe, zéro, opposé et valeur absolue, ordre et repérage. La lecture **et le placement** sur une droite graduée ainsi que dans un repère orthogonal doivent être couverts. |
| Chapitre 3 | L'addition et la soustraction des relatifs relèvent de la 5e ; différer multiplication et division des relatifs au parcours de 4e. Conserver la séparation des chapitres 2 et 3 sauf arbitrage. |
| Chapitres suivants | Les grands thèmes du catalogue correspondent au sommaire officiel, mais leurs objectifs détaillés doivent être vérifiés. Le domaine de pensée informatique apparaît au programme et n'a pas de chapitre explicitement dédié dans le catalogue. Examiner son intégration ultérieure. |

Le référentiel interne N1–N9 / V3.1-E n'est pas le barème officiel du ministère. Aucun contrôle exhaustif de chaque exercice par rapport au programme 2026–2027 n'a été effectué ; le chapitre 1 reste validé sur son périmètre et ses tests. Documenter la matrice notion ↔ compétence ↔ objectif officiel ↔ niveau avant d'écrire le chapitre 2. Ressources : [Éduscol — accompagnement du programme du cycle 4](https://eduscol.education.gouv.fr/5736/ressources-d-accompagnement-du-programme-de-mathematiques-au-cycle-4).

### 5.2 Organisation des niveaux

| Groupe | Niveaux | Intention |
|---|---|---|
| « Mes automatismes » | N1 à N3 | Acquisition puis consolidation des procédures élémentaires. |
| « Je m'entraîne » | N4 à N6 | Exercices d'application et de transfert, difficulté croissante. |
| « Je résous des problèmes » | N7 à N9 | Situations contextualisées, stratégie, synthèse et décisions. |

Dans les générateurs historiques, `difficulte=1,2,3` est **locale au groupe** ; ne pas la confondre avec le niveau absolu 1–9. Pour `generer_exercices_priorites`, 1=N7, 2=N8, 3=N9. Le niveau réellement enregistré de la série (`mathicap_niveau`) prévaut sur le filtre qui prépare la prochaine série et sur le préfixe de l'ID.

Pour le chapitre 1 : N1–N6 mélangent les cinq sous-notions au lieu de demander une sélection obligatoire de sous-chapitre ; conserver la vraie notion dans les métadonnées pour les exercices similaires. Les problèmes N7–N9 couvrent le chapitre complet. Les 76 modèles concernent uniquement ces trois niveaux ; ne pas les présenter comme le nombre total de tous les exercices de MathiCap.

### 5.3 Exigences pédagogiques validées pour N7–N9

1. N7 = **4 questions** ; N8 et N9 = **5 questions**. Exactement une réponse évaluée par question. La dernière question résout le problème principal ou réalise une vraie synthèse ; éviter la simple répétition de Q4.
2. Ne jamais prescrire l'opération dans la question (« soustrais », « divise », « calcule d'abord… »). Demander le résultat recherché, laisser les opérations dans la correction.
3. Proscrire dans les questions les formulations « différence signée », « variation signée », « solde signé ». Employer « écart », « combien reste-t-il ou manque-t-il ? » avec un champ cohérent. Un vrai nombre négatif reste légitime quand c'est la grandeur mathématique demandée (en particulier pour un futur chapitre sur les relatifs) ; ne pas transformer toute réponse en valeur absolue. Distinguer écart positif et variation orientée.
4. **Un seul « Nouveau défi »**, entre Q4 et Q5 en N9 ; en N8 lorsqu'il existe un défi distinct, selon le guide V2. Pas de défi artificiel ni de changement rétroactif des données Q1–Q4.
5. Correction : une seule section « Réponses détaillées » (titre `**Réponses détaillées**` dans le nouveau formateur, sans duplication avec l'interface), puis `**Réponse 1 — …**` à `**Réponse 4 — …**` ou `**Réponse 5 — …**`. Supprimer le double bloc « Réponses attendues » / « Méthode et calculs détaillés ». Calculs indispensables, phrases courtes, unités et accords, sans retours à la ligne inutiles. Le code historique peut utiliser des wrappers internes, mais le rendu final doit respecter cette présentation.
6. R5 rappelle le besoin et son origine (énoncé ou réponse précédente), montre les calculs des scénarios utiles et conclut explicitement. Les contraintes cumulées sont toutes prises en compte.
7. Optimisation N9 encadrée : **au plus cinq scénarios pertinents à examiner**. Les borner par une contrainte crédible dans l'énoncé ; prouver que les cas omis sont dominés ou non admissibles. Ce n'est pas une limite de cinq opérations ni un plafond sur la profondeur E.
8. Vrai choix binaire unique (A/B, B/C…) : les deux issues doivent apparaître, viser ~50/50, pas d'égalité quand un gagnant unique est demandé. Choisir la branche puis générer des données compatibles ; ne jamais changer arbitrairement l'attendu. Ne pas forcer une répartition égale de trois stratégies d'optimisation.
9. Toujours garantir une solution faisable lorsqu'elle est supposée par la question ; traiter explicitement les impossibilités si elles font partie de l'exercice. Quantités, stock, budget, temps, capacité, places, disponibilité, tarifs conditionnels et simultanéité sont des contraintes réelles, pas du décor.
10. Formats : virgule décimale française, unités et précision annoncées, quotient/reste explicites si nécessaires, singulier/pluriel, distinction entre égalité exacte et approximation. Aucun `//`, `ceil`, `Maximum(...)`, `⌈ ⌉` ni syntaxe Python visible. Ne pas arrondir en cours de calcul si cela change la décision ; annoncer la règle d'arrondi.
11. Un titre distinctif par modèle ; varier le thème **et la structure de raisonnement**. Trois tirages contrastés avant validation (courant, limite, autre issue si pertinente).
12. Aucun reclassement rétrospectif des modèles validés uniquement pour satisfaire un nouveau barème. La difficulté d'un nouveau modèle est évaluée séparément de la correction mathématique.

### 5.4 Référentiel V3.1-E (nouveaux modèles uniquement)

Adopté le 20 novembre 2026. **Descriptif, sans pondération totale validée.** Ne pas inventer une note sur 100, ni des seuils mécaniques, ni considérer un modèle plus difficile simplement parce que ses chiffres ou son texte sont plus grands.

| Critère | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| P — Planification | Étapes données | Une étape à trouver | Plusieurs étapes à organiser | Stratégie globale à construire et contrôler |
| S — Structure | Calcul isolé | Chaîne simple / branches guidées | Inversion, sélection, arrondi ayant un effet réel | Dépendances imbriquées / réévaluation complexe |
| C — Contraintes | Aucune active | Une active | Deux actives/interactives | Plusieurs contraintes et cas limites significatifs |
| D — Décision | Procédure unique | Vérification / choix simple guidé | Comparaison calculée d'options | Recherche et preuve de faisabilité/optimalité |
| E — Profondeur | E0/SQ0 direct | E1/SQ1 : un résultat intermédiaire indispensable | E2/SQ2 : deux successifs | E3/SQ3+ : trois ou plus, ou exploration complexe |

Marqueurs descriptifs : **B** (branches parallèles), **G** (guidage par les questions précédentes), **X** (véritable exploration). Pas de points supplémentaires. Un quotient, son reste et l'arrondi au lot supérieur forment une même procédure, pas trois étapes. Ne pas sommer les branches parallèles comme une chaîne de profondeur. Ne pas recompter comme nouveaux les résultats déjà fournis par Q1–Q4.

- **N7** : consolidation guidée, surtout SQ0/SQ1, synthèse abordable ; SQ2 rare et guidée.
- **N8** : transfert, changement d'une donnée ou d'une condition, SQ1/SQ2 possibles, décision simple et contrainte effective.
- **N9** : intégration, stratégie, contraintes, SQ2/SQ3+ ou véritable recherche X ; recherche bornée. Un N9 n'est pas forcément plus long qu'un N7.

Le guide V2 contient la fiche modèle complète et les exemples historiques. Les anciens scores V1/V2.1/V3 ne doivent pas être réintroduits comme critères officiels de classement.

### 5.5 Identifiants et banque actuelle

| Niveau réel | Modèles actifs | Particularité |
|---|---:|---|
| N7 | 26 | P7-M01 à P7-M26. |
| N8 | 24 | 22 modèles d'origine N8 (P8-M21 remplacé par P8-M26 ; P8-M03/M05/M06 déplacés en N9), plus P9-M01 et P9-M13 reclassés en N8. |
| N9 | 26 | 23 modèles d'origine N9, plus P8-M03, P8-M05, P8-M06 reclassés en N9. |
| Total | 76 | Ne jamais déduire le niveau réel du préfixe. |

L'inventaire exact ID ↔ fonction ↔ niveau réel est dans `manifest_chapitre1.json` du kit. Les noms historiques sont conservés pour ne pas casser l'identification des séries. P8-M21 (ancienne quête) n'est plus tiré dans les nouvelles séries ; P8-M26 (portails) le remplace sans réutiliser son ID. Les cinq exemples statiques par niveau sont historiques et remplacés à la génération. La capacité future ne doit pas être copiée mécaniquement : 26/24/26 n'est pas un quota pour le chapitre 2.

### 5.6 Contrat des données d'exercice

Exemple de structure (illustratif, pas un nouveau problème validé) :

```python
{
    "id": "ID-STABLE-DU-MODELE",
    "titre": "Titre distinctif",
    "enonce": "**Titre**\n\nDonnées...\n\n**Questions**\n\n1. ...",
    "correction": "**Réponses détaillées**\n\n**Réponse 1 — ...**\n\n...",
    "reponse_attendue": None,  # problèmes à champs multiples
    "champs_reponse": [
        {"id": "r1", "question": 1, "libelle": "Nombre de ...",
         "type": "nombre", "attendu": 12, "unite": "objets"},
        {"id": "r2", "question": 2, "libelle": "Choix le moins cher",
         "type": "choix", "attendu": "B", "options": ["B", "C"]},
        # compléter jusqu'à 4 ou 5 questions selon le niveau
    ],
    "mathicap_niveau_pedagogique": 7,  # si fourni par la banque
    # métadonnées ajoutées par app.py lors de la création de série :
    "mathicap_chapitre": "1. Opérations",
    "mathicap_partie": "Priorités opératoires",
    "mathicap_niveau": 7,
}
```

Certains générateurs acceptent `seed` et renvoient la graine ; des fonctions historiques exploitent le hasard global. Ne pas changer le format JSON existant sans tester reprise/notation/diagnostic. Pour un exercice à réponse simple, `reponse_attendue` peut être un nombre et `champs_reponse` vide. `texte_libre` est historique et non noté automatiquement ; ne pas juger une justification par égalité textuelle naïve. Les nouveaux problèmes N7–N9 doivent éviter plusieurs champs évalués pour une même question. Les libellés, identifiants, options, numéros, types, unités et attendus doivent être cohérents. Vérifier les tolérances de comparaison réellement utilisées par l'interface, et documenter toute nouvelle précision numérique.

## 6. Décisions et raisons (à ne pas rouvrir sans motif)

| Décision | Raison / option non retenue |
|---|---|
| MathiCap Collège, 5e d'abord | Développer et stabiliser un parcours utile avant de généraliser aux quatre classes. Ne pas proposer 6e/4e/3e comme opérationnels. |
| Streamlit + Python + Supabase | Web PC/mobile, développement rapide et stockage multi-appareils ; pas de client natif ni d'architecture frontend séparée à ce stade. |
| Auth Supabase + session persistante | Reprise sans ressaisie constante ; jeton haché serveur, durée de 30 jours. Ne pas stocker mot de passe ni clé privilégiée dans le navigateur. |
| Générateurs locaux pour banque validée | Reproductibilité, maîtrise des données/réponses et coût ; pas de génération IA en direct pour les problèmes du chapitre 1. Les chemins IA existants hors chapitre 1 ne sont pas un substitut à une banque validée. |
| Mélange des sous-notions en chapitre 1 | Diversité de l'entraînement ; éviter d'imposer un filtre de sous-chapitre, tout en gardant la métadonnée réelle. |
| 9 niveaux / trois catégories | Progression pédagogique lisible ; N7–N9 structurés en quatre/cinq questions plutôt que des exercices ouverts non notables. |
| Diagnostic par compétences (option C) | Savoir ce qui bloque et proposer un entraînement ciblé, au lieu de se limiter à un score ou à un niveau global. |
| Variantes indépendantes | Permettre l'entraînement sans gonfler ni écraser le score initial. Pas de création avant vérification complète ; limites et sauvegarde. |
| Premier résultat autonome immuable | La correction et les nouvelles tentatives ne doivent pas effacer l'information pédagogique de départ. |
| ID stable, niveau explicite | Maintenir les anciennes séries et éviter les erreurs liées au préfixe après reclassement. |
| V3.1-E pour nouveaux modèles uniquement | Référentiel qualitatif, profondeur E et marqueurs B/G/X ; pas de classement rétroactif ni de poids inventés. |
| Audit indépendant en deux phases | Éviter l'ancrage sur les réponses attendues et les conclusions d'une autre IA ; arbitrer par preuve. |
| Standardisation V2 pour les prochains chapitres | Registre unique, formatage commun, oracles, audit et export de lots ; ne pas refactoriser en masse la banque de 12 300 lignes déjà validée. |
| Lots cohérents et arbitrage utilisateur | Moins d'allers-retours, préservation des choix de rédaction et de difficulté ; pas de changements silencieux. |

### Cas pédagogiques à retenir de la révision finale

- **MC073 = P7-M19, carnets de transport :** un carnet de 10 billets est toujours moins cher que 10 billets à l'unité ; C achète le maximum de carnets sans dépasser le besoin puis complète à l'unité. Q4 exactement : « Quel choix coûte le moins cher : B ou C ? ». Champ R4 « Choix le moins cher », options B,C. L'option A n'est pas le choix final. Jamais d'égalité B/C ; les deux issues doivent exister.
- **MC021 et MC055 :** propositions acceptées par l'utilisateur, intégrées dans l'historique (`60a7136`). Ne pas reconstituer leur formulation à partir de souvenirs ; relire le commit et les vrais textes si modification nécessaire.
- **MC041 :** formules de location de terrains autorisées et contraintes de simultanéité ; le nombre de terrains ne suffit pas à démontrer qu'un calendrier est réalisable. Commit `ea011dc`.
- **MC036 :** division euclidienne avec quotient entier et reste pour les robinets ; commit `e230998`. Respect de l'arrondi et de l'écriture exacte/approchée.
- Autres exemples dans le guide : tarif réduit conditionnel, extension de cinéma payante uniquement si utilisée, quantité de rouleaux B bornée, stock et budget simultanément, arrêt des essais dominés uniquement si justifié.

## 7. Conventions de développement et d'interface

### 7.1 Code

Le code réel utilise des fonctions et variables françaises en `snake_case`, constantes en majuscules, helpers internes préfixés `_mc_` / `_mathicap_` / `_n9_`. Préserver les noms publics existants tant qu'ils sont utilisés. Pas de formatter/linter imposé identifié ; privilégier PEP 8, types explicites, docstrings courtes et helpers testables. Ne pas renommer tous les symboles historiques.

Pour les nouveaux chapitres (standard proposé dans V2) : registre unique avec ID stable, niveau réel, notion et fonction ; déduire capacité et sélection de ce registre, utiliser le même pour variantes et historique. Générateur paramétré `seed=None`, RNG local `random.Random`, état de calcul cohérent puis rendu partagé, oracles indépendants séparés. Rejets bornés, erreurs explicites, pas de boucle infinie. Sélectionner d'abord les modèles, générer seulement ceux demandés si l'architecture le permet. Ne pas dupliquer une table `_MC_SIM_MODELES` par chapitre. Ajouter une annotation de compétences dès la création, liée à un schéma versionné.

Toute exception doit être interprétable et reproductible par ID/graine. Ne pas avaler une erreur pour déclarer un test réussi. Garder les montants entiers en centimes ou utiliser `Decimal` pour les nouveaux calculs monétaires lorsque pertinent ; rendre la notation française à la fin. Distinguer données de calcul, décision interne et réponse à afficher.

### 7.2 Git

- `main` = référence validée/déployable. Travailler de préférence en branche de développement pour les nouveaux chapitres. Les correctifs approuvés peuvent être publiés directement de manière ciblée si l'utilisateur l'autorise.
- Commits courts, descriptifs, par lot cohérent, en français (ex. `MathiCap : corriger l’équilibrage P8-M10`). Pas de mélange avec des migrations ou une refonte non demandée. Relire le diff et vérifier le SHA attendu avant écriture ; pas de push forcé.
- Historique : `071e606d` dernier lot rédactionnel, `54ec7f8` banque finale, `9f6d812` variantes. Conserver ces jalons ; aucune modification d'un fichier non concerné dans le dernier correctif.
- Si un changement du dépôt intervient après la passation, comparer à `9f6d812` et examiner les écarts avant de reprendre. Les scripts de test et rapports doivent identifier la version exacte (SHA de commit et/ou SHA-256 du fichier).

### 7.3 Interface et accessibilité

- En-tête : logo/slogan à gauche ; avatar/profil, cloche, loupe/recherche et connexion à droite, sans débordement horizontal sur smartphone. Badge « Connecté/Déconnecté » correctement aligné. Garder un style commun dans `mathicap_accueil._styles` ; éviter les duplications CSS et les sélecteurs trop globaux de Streamlit.
- Libellé « Pseudo » préféré ; français et navigation cohérente. Notifications brèves (~3 s) ; ne pas dépendre exclusivement d'une couleur ou d'une icône. Vérifier lisibilité, contraste, tailles tactiles, focus clavier et alternatives textuelles. Il ne s'agit pas d'une certification d'accessibilité déjà obtenue.
- « Mes séries » : filtres chapitre/niveau/avancement, pagination 5/10/20, numérotation par chapitre, conservation de l'état. Lorsque l'élève ouvre une série, une seule série visible ; elle se replie pour retrouver la liste. Afficher son numéro et proposer un sélecteur d'autres séries du même niveau, sans écraser la précédente. Vérifier les détails de cette UX sur le déploiement actuel avant de les changer.
- Cours/QCM : retour entre cours et QCM, reprise/démarrage, résultat consultable ; ne pas faire tourner le générateur d'exercices en arrière-plan sur une autre page. Privilégier les composants partagés et une navigation stable.
- Les corrections sont accessibles après la vérification selon les protections existantes. Conserver le score initial et séparer les variantes ; tester après actualisation.
- Toute modification CSS/Streamlit doit être testée PC et smartphone ; les styles ciblant `data-testid` peuvent être fragiles à la montée de version. Garder les clés de widgets stables et les mises à jour de session avant reconstruction des widgets.

## 8. Bugs connus et dette technique — priorités de reprise

Le chapitre 1 a été clôturé sur les tests convenus. Les anomalies de la première version du 1/12 ont été corrigées. Les points suivants sont **des risques de couverture ou des limites constatées dans le code**, pas une déclaration selon laquelle tout le chapitre serait cassé. Toute correction doit conserver le comportement approuvé et être traitée sur un lot séparé.

| Priorité | Point | État, preuve ou raison | Critère de résolution |
|---|---|---|---|
| P0 — vigilance sécurité | Secrets, accès privilégiés, isolation des élèves | Pas de `.gitignore` racine retrouvé ; plusieurs clients privilégiés, RLS et schéma de production non audités. Aucun incident de fuite démontré. | Exclusions locales vérifiées, aucune valeur secrète suivie par Git, accès strictement limités au propriétaire, tests avec deux comptes de test ; aucun changement de visibilité. |
| P1 — diagnostic incomplet | `mathicap_competences.py` | **CODE :** `CODES_PAR_MODELE` comporte 31 IDs P7-M01…11, P8-M01…10, P9-M01…10. 45 des 76 actifs ne sont donc pas dans ce registre. De plus, `competences_par_question` retourne `{}` si le schéma (question, id, type) ou les libellés divergent ; des modèles anciens révisés peuvent être écartés. Le nombre d'exercices effectivement annotés n'a pas été mesuré. | Audit de couverture sur les vrais tirages 76/76 : annotations fiables par question, contrôle des champs et libellés, absence d'inférence hasardeuse, bilan et entraînement ciblé testés. Préserver les événements autonomes existants. |
| P1 — historique des reclassements | `_mathicap_id_modele_priorites`, `_mathicap_memoriser_tirage_priorites`, `_mathicap_historique_modeles_priorites` | **CODE :** la normalisation se fonde sur `P{6+difficulte}-M`. Elle ignore au niveau cible les IDs reclassés à préfixe différent (P9-M01/M13 en N8, P8-M03/M05/M06 en N9). Les séries des anciens niveaux peuvent également être mal attribuées si seul l'ID est utilisé. Les tests de sélection avec historique fourni à la banque ne couvrent pas nécessairement ce chemin `app.py`/Supabase. | Cas tests avec les cinq IDs et vraies métadonnées `mathicap_niveau`, historique récent session + Supabase, aucun mélange de niveau ni élève, aucune répétition évitable sur trois séries. Conserver les alias anciens. |
| P1 — intégration des futurs chapitres | `_mc_sim_modele_supporte` limité au chapitre 1, routage N7–N9 en dur | **CODE :** ajouter une banque ne suffit pas pour rendre ses variantes, historique et diagnostic utilisables. Le problème des 45 correspondances manquantes a été corrigé pour le chapitre 1 uniquement. | Ajouter un registre partagé adapté au nouveau chapitre, test de parité sélection/variantes/compétences/historique ; aucune modification des 76 existants. |
| P1 — autres chapitres non finalisés | Catalogue ≠ banques prêtes | **CODE :** chemins de génération IA et repli `generer_exercice`, avec possibilité de `Exercices à développer` et `Correction non disponible`. Les chaînes de modèle IA sont à tester, pas présumées valides. | Cadrer chapitre 2 puis implémenter localement, pas de placeholder présenté comme exercice réussi ; couvrir N1–N9. |
| P1 — preuve mathématique incomplète | Oracles indépendants | Les 354 000 champs de l'audit final ont été contrôlés structurellement ; 14 000 Q5 d'optimisation ont été recalculées lors de l'audit antérieur. Le kit générique n'a que 3 oracles historiques + démonstrateur. Ce n'est pas une preuve exhaustive des 76 problèmes. | Oracle indépendant par nouveau modèle, validation de chaque question sur l'échantillon et cas limites, rapport explicite de couverture ; compléter les anciens oracles uniquement par lots utiles et sans révision injustifiée. |
| P1 — installation et migrations | Diagnostic / QCM / sessions / stockage | Le code suppose des tables et contraintes Supabase existantes ; inventaire SQL, RLS, schéma complet et renouvellement 30 jours non contrôlés ici. | Relever schéma, scripts et droits dans un environnement autorisé ; documenter procédure de test non destructive et erreurs de configuration. |
| P2 — dette structurelle | `app.py` ~9 200 lignes, `banque_priorites.py` ~12 300 lignes | Couplage UI, génération, persistance ; couches de wrappers et dictionnaires parallèles historiques. Le sélecteur génère l'ensemble du niveau avant sélection. | Pour les nouveaux chapitres, isoler la banque et le registre, générer seulement les modèles sélectionnés. Ne migrer l'existant qu'avec tests de comparaison et accord. |
| P2 — reproductibilité | Dépendances non épinglées, Python cloud inconnu | Seule version épinglée observée : Streamlit 1.66.0. | Capturer le runtime et les versions fonctionnelles ; documenter une installation de référence et vérifier la suite existante. |
| P2 — tests existants | Suite `unittest` du 22/11 + kit séparé | Le README précède les derniers changements. Les nouveaux outils sont hors dépôt ; premier passage CLI du kit interrompu, passage direct parallèle réussi. | Relancer la suite courante, enregistrer les résultats, intégrer les outils avec commande documentée et contrôles négatifs ; ne pas remplacer un test indépendant par une assertion sur les attendus. |
| P2 — UX / accessibilité / performances | CSS Streamlit, navigation, QCM, sessions | Derniers tests fonctionnels utilisateur positifs ; pas de mesures d'accessibilité ni de charge exhaustive. `?mesure_nav=1` est un mode de mesure présent dans `app.py`. | Tester PC/mobile, clavier, filtres, pagination, défilement, connexion/reprise, compte de test, temps de réponse ; comparer avant/après plutôt qu'ajouter des CSS dispersés. |
| P3 — fonctionnalités futures | 6e, 4e, 3e, autres chapitres, Mon Prof IA, parcours, révisions/évaluations | Préparatoires ou non développés. | Planifier après stabilisation du parcours 5e, selon décisions de l'utilisateur. |

**Priorité d'action :** sécurité de l'environnement avant toute connexion, vérification ciblée de la couverture diagnostic/historique avant de reproduire ces mécanismes pour le chapitre suivant. Une fois les faits établis, proposer un petit lot de correction distinct de la conception du chapitre 2. Ne pas modifier le stock pédagogique du chapitre 1 pour traiter ces problèmes d'intégration.

### 8.1 Anomalies résolues — ne pas les réintroduire

- **P8-M10 — Le transport du matériel** : la Q5/R5 est devenue un écart absolu, mais `_mc_n8_choix_observe_20261119` lisait encore le signe de `val(5)`. Une issue A recherchée devenait impossible ; `_mc_n8_equilibrer_generateur_20261119` réessayait jusqu'à 250 fois puis levait `RuntimeError`. Solution retenue : observer la comparaison des tarifs A/B après hausse, à partir de la hausse indiquée et des montants initiaux, indépendamment de R5. R5 explique directement quelle entreprise coûte moins cher, avec écart positif. Ne jamais restaurer une comparaison par le signe de l'écart affiché.
- **P7-M04 — L'exposition de photos** : A/B observé autour de 37/63 % avant correction ; choix cible équiprobable avant génération, économie minimale 1,50 € conservée, aucun changement de question.
- **Format N7** : 26 modèles harmonisés avec R1–R4, sans « Réponses attendues ». L'application affiche la correction brute (`st.markdown(texte_correction.replace(...))`) pour les problèmes : ne pas compter sur un nettoyage invisible par l'interface.
- **N9** : repère « Nouveau défi » ajouté aux neuf modèles P9-M12/M14/M15/M17/M20/M21/M22/M23/M24 sans changer leurs questions ni les attendus. Position avant Q5 ; aucune duplication.
- **Bouton exercices similaires** : `_MC_SIM_MODELES` n'avait que 31 modèles actifs reconnus (11 N7, 8 N8, 12 N9 en comptant les reclassements). Correction finale : +45 entrées, aucun retrait, total 76 actifs + 15 alias historiques. L'utilisateur a testé avec succès. Ne pas confondre ce problème résolu avec la dette distincte de `mathicap_competences.py`.

## 9. Feuille de route recommandée — ordre de reprise

| Étape | Travail et livrable | Critère de réussite |
|---|---|---|
| 0. Prise en main | Lire ce dossier, le guide V2, `LISEZ_MOI.md` et la checklist ; identifier HEAD, état du dépôt, fichiers et environnement ; conserver la référence. | Claude sait distinguer versions déployées, outils hors production et projets futurs ; aucun fichier validé écrasé. |
| 1. Installer les références | Enregistrer `HANDOFF.md`, conserver le kit V2 (annexe), les rapports finaux et le manifeste ; accès aux fichiers sans divulguer les secrets. | `HANDOFF.md` et les annexes accessibles à Claude ; SHA de la banque de référence vérifié. |
| 2. Contrôle de base | Installer l'environnement de test, relancer la suite `unittest` et l'audit rapide V2 ; inspecter diagnostic, historique et registre réel. Vérifier la configuration Supabase sans modifier de données réelles. | Rapport avec nombre réel de tests, anomalies reproductibles, limites et plan ciblé. Couverture des 76 modèles confirmée pour sélection et variantes ; statut du diagnostic mesuré séparément. |
| 3. Traiter les risques d'intégration prioritaires | Si le constat est confirmé, lot technique distinct : normalisation des IDs reclassés selon niveau réel, annotations de compétences fiables, contrôle des écritures et reprise. Proposer le périmètre à l'utilisateur si changement de comportement. | Tests unitaires ciblés + non-régression des 76 modèles + test Streamlit avec compte de test, sans altération des réponses ni scores. Ne pas retoucher la pédagogie du chapitre clôturé. |
| 4. Cadrer le chapitre 2 | Proposition logique : « 2. Nombres relatifs » (catalogue actuel). Vérifier programme officiel applicable, notions et frontière avec le chapitre 3. Définir matrice compétence/sous-notion/niveau, types de réponse (nombres signés, repérage, graphiques si nécessaire), cas limites et nombre de modèles. | Périmètre validé en un seul jalon utile ; aucun quota 26/24/26 imposé ; critères V3.1-E et progression N1–N9 cohérents. |
| 5. Conception pédagogique et technique | Concevoir les solutions avant la rédaction ; fiches modèles, oracles, trois tirages contrastés ; nouveau module et registre unique compatibles avec l'application. | Modèles reproductibles, questions accessibles, solutions vérifiables, tests indépendants écrits. Pas de génération IA non vérifiable en production pour la banque validée. |
| 6. Production locale complète | N1–N6 puis N7–N9 par lots cohérents (ou par familles de notions), corrections au format commun ; raccordement au catalogue, variantes et diagnostic. | Couverture de chaque notion et niveau ; smoke test 30 tirages par modèle ; aucun placeholder ni branche impossible ; aucune régression du chapitre 1. |
| 7. Audits externes | Préparer automatiquement les lots A/B anonymisés ; deux évaluations indépendantes ; synthèse des divergences ; propositions groupées. | Toutes les lignes/tirages/questions traités, contre-calculs documentés, pas de bloquante ou majeure non résolue, décisions pédagogiques tracées et approuvées. |
| 8. Audit final | 1 000 tirages/modèle N7–N9, oracles couvrant les réponses, bords, 30 banques et 30 séries par niveau, variantes et registre, comparaison des modèles inchangés. Pour N1–N6 adapter les tests à leur format et vérifier chaque notion. | CSV/JSON et catalogue réellement généré ; aucun échec ni changement non autorisé ; déclarer précisément contrôles structurels vs recalculs. |
| 9. Intégration | Version consolidée, branche de travail puis `main` après accord ; contrôle du déploiement, tests fonctionnels PC/mobile, Supabase et diagnostic ; préservation des séries existantes. | Confirmation utilisateur des scénarios convenus ; nouveau chapitre clôturé et guide/passation actualisés. |
| 10. Élargissement progressif | Cours/QCM du nouveau chapitre, chapitre 3 et suivants, parcours conseillé, révisions, évaluations, autres classes et éventuel professeur IA selon priorités. | Chaque fonctionnalité possède des critères de réussite, n'est pas confondue avec un placeholder et n'affaiblit pas l'existant. |

Les étapes 1–3 ne signifient pas que l'utilisateur doit refaire toutes les validations du chapitre 1. Les contrôles techniques non intrusifs sont regroupés ; seules les décisions nécessaires et les nouveaux tests fonctionnels sont demandés. Le premier chantier pédagogique reste le cadrage du prochain chapitre, pas une refonte générale.

## 10. Points d'attention techniques et pédagogiques

### 10.1 Ne jamais casser les invariants de l'application

1. **Reruns Streamlit :** ne pas modifier la valeur d'un widget déjà instancié dans le même cycle ; purger les clés sensibles avant reconstruction. Conserver `serie_version`, les identifiants de champ et le fragment d'affichage. Ne pas réinitialiser la série courante lors d'une simple navigation ou d'un changement de filtre préparatoire.
2. **Sauvegarde :** écrire côté serveur avant de considérer une création ou modification comme réussie. Maintenir les contrôles d'identité, la révision optimiste et les clés réservées du JSON. Ne pas écraser les réponses d'un onglet avec un snapshot obsolète. Tester reprise après actualisation et deux onglets, avec comptes de test.
3. **Diagnostic :** enregistrer le premier événement avant de rendre visible la correction lorsque le parcours le requiert. Ne pas substituer la dernière réponse corrigée au premier résultat autonome. Ne pas inventer une compétence pour un modèle non annoté ou dont le schéma a changé.
4. **QCM :** distinguer partie en cours et terminée ; conserver choix, identifiants des questions, score et historique. Ne pas remplacer un QCM sauvegardé par un nouveau tirage lors de la reprise.
5. **Session :** distinguer session Streamlit, Supabase Auth et jeton persistant navigateur. Ne pas stocker de clé privilégiée, de mot de passe ni de jeton brut dans Git ou les logs. Ne pas présumer que l'absence de cache signifie déconnexion de tous les appareils.
6. **Métadonnées :** `mathicap_niveau` et `mathicap_partie` sont ceux de l'exercice réellement enregistré. Un ID historique n'est pas une indication fiable du niveau actuel. Pour les anciens snapshots, privilégier les métadonnées fiables ; sinon garder un état inconnu.
7. **Registres multiples :** couverture de la banque, des exercices similaires, de l'historique et du diagnostic à comparer systématiquement. Tout ajout/reclassement doit être visible par les consommateurs concernés. Un test de génération seul ne valide pas l'interface.
8. **HTML/CSS :** préserver les styles communs, les clés des conteneurs et la mise en page responsive. Échapper les textes utilisateur ; pas d'injection HTML non maîtrisée. Tester l'avatar, les recherches et les menus avec des textes longs.
9. **Séries historiques :** l'utilisateur a auparavant autorisé la suppression de séries de test historiques dans un contexte de révision de banque. Ce n'est pas une autorisation générale d'effacer des données de production. Les séries sauvegardées ne doivent pas être migrées silencieusement.
10. **Publication :** ne jamais élargir la visibilité du site ni transmettre données d'élève ou secrets. Si un accès à Supabase/GitHub/Streamlit manque, le signaler et continuer les contrôles hors ligne qui sont possibles.

### 10.2 Pièges mathématiques récurrents

| Piège | Contrôle obligatoire |
|---|---|
| Écart absolu vs différence orientée | La grandeur notée et le choix interne sont distincts ; comparer les vrais montants, pas le signe d'une valeur absolue. |
| Contraintes implicites | Un élève ne doit pas deviner une politique d'achat, un prix conditionnel, une réserve minimale ou une disponibilité. Tout ce qui détermine la réponse doit être dans l'énoncé. |
| Lots entiers | Justifier quotient/reste et arrondi au supérieur si achat de capacité ; arrondi inférieur si production de lots complets. Tester restes 0/1 et capacité exacte. |
| Optimum seulement apparent | Énumérer tous les cas admissibles (ou démontrer la domination). Ne pas s'arrêter au premier faisable s'il existe une option meilleure. |
| Simultanéité | `matchs_simultanes <= min(terrains, equipes // 2)` est une borne, pas une preuve de calendrier réalisable ; vérifier la construction. |
| Unités/précision | Cohérence cm/m/km, g/kg, euros/centimes ; décimales françaises, « ≈ » pour un résultat approché, pas d'arrondi non annoncé. |
| Résultats forcés | Choisir des paramètres compatibles avec l'issue visée, ne jamais modifier l'attendu pour faire atteindre une fréquence. |
| Niveau artificiellement gonflé | Les grosses valeurs et les opérations dictées ne mesurent pas la profondeur. Utiliser P/S/C/D/E et les marqueurs descriptifs, sans pondération inventée. |
| Corrigé qui suppose une lecture non imposée | En phase A, toute interprétation raisonnable concurrente est une alerte ; reformuler en amont et refaire les cas affectés. |
| PDF préparatoire différent du code | Relire des énoncés/corrigés vraiment générés par la version finale ; contrôler le hash du fichier publié. |

### 10.3 Mesurer correctement la non-régression

- Distinguer tentative, génération réussie, champ structurellement valide, valeur recalculée par un oracle, correction relue, test de sélection, test UI et test de stockage. Ne pas additionner ces grandeurs comme si elles représentaient le même niveau de preuve.
- L'oracle doit partir de l'énoncé ou d'une représentation indépendante ; ne pas lire `attendu` ou recopier la formule qui l'a produit. Pour une optimisation, énumérer indépendamment les combinaisons faisables et les départages.
- Un code de sortie non nul, une exception ou un timeout ne vaut jamais « conforme ». Conserver les graines, le cas d'échec, la version du code et les contrôles non réalisés.
- Pour les modèles inchangés : comparer exactement les sorties sur des graines de référence, ou documenter une normalisation autorisée si seule la présentation change. Pour les modèles modifiés : tester le changement ciblé et vérifier que les autres données/champs restent conformes.
- Un audit externe de trois variantes n'est pas exhaustif ; un audit structurel de 1 000 tirages ne remplace pas l'audit de sens ni les cas limites construits. Les deux approches sont complémentaires.
- Ne pas utiliser l'absence d'erreurs parmi des modèles non sélectionnés comme preuve. Tester le générateur individuel, le sélecteur complet, le parcours de variantes, le vrai état de l'application et la persistance.

## 11. Questions ouvertes — décisions utilisateur réellement nécessaires

Éviter de demander de nouveau les choix déjà tranchés. Les questions ci-dessous sont à poser **au moment utile**, groupées, et non comme condition préalable à la lecture des fichiers ou aux tests hors ligne.

| Sujet | Proposition / état | Décision nécessaire |
|---|---|---|
| Chapitre suivant | Chapitre 2 « Nombres relatifs » est la suite logique du catalogue, mais son périmètre n'a pas été validé. | Confirmer l'ordre des chapitres et le périmètre exact (repérage/comparaison vs opérations du chapitre 3), après vérification du programme. |
| Couverture et types d'exercices | Nombre de modèles par niveau à définir selon notions ; représentation sur droite graduée/repère peut nécessiter un format différent. | Valider le volume cible et, si nécessaire, le format d'interaction graphique, sans imposer le quota du chapitre 1. |
| Priorité diagnostic/historique | 45 IDs sans annotation dans le registre ; risque de préfixe pour cinq reclassements. | Après reproduction et estimation du périmètre, valider le petit lot technique avant/avec le chapitre 2, surtout s'il modifie la présentation ou les conseils. |
| Intégration du kit V2 | Kit livré hors production, chemin proposé `docs/production/MathiCap_Kit_V2/`. | Choisir conservation dans le dépôt ou dans des ressources privées accessibles à Claude ; ne pas publier de documents internes sans accord, surtout si dépôt public. |
| Rôle de Claude | Claude devient développeur principal, alors qu'il était auparavant évaluateur externe. | Organiser deux audits réellement séparés : par exemple Claude dans une conversation indépendante sans accès aux corrigés, Gemini, ou un autre assistant indépendant. L'auteur ne doit pas compter sa propre relecture comme une contre-expertise. |
| Référentiel de difficulté | V3.1-E descriptif validé ; aucune pondération numérique approuvée. | Aucun choix à demander sauf si l'utilisateur souhaite ultérieurement un barème pondéré ou une nouvelle politique de niveaux. |
| Infrastructure | Runtime exact, schéma SQL et visibilité actuelle du site non vérifiés ; environnement de test à établir. | Fournir accès légitime aux consoles ou confirmer les réglages, sans envoyer les valeurs secrètes par chat. Décider si un environnement Supabase/Streamlit de test distinct est souhaité. |
| Extension du produit | Cours/QCM, parcours, révisions, évaluations, professeur IA, autres classes. | Prioriser ces chantiers après cadrage du chapitre 2 ; ne pas tous développer en parallèle par défaut. |

## 12. Dernière conversation — clôture du chapitre 1 et capitalisation V2 (à transmettre intégralement dans l'esprit)

Cette section est centrale pour la reprise. La demande la plus récente **n'était pas de commencer le chapitre 2**, mais de transformer les enseignements du chapitre 1 en une procédure et des outils durables. L'utilisateur a expressément accepté les cinq objectifs suivants :

1. Actualiser le guide maître de création et de validation des chapitres.
2. Formaliser les exigences pédagogiques définitivement retenues.
3. Standardiser les générateurs, les corrections et les exercices similaires.
4. Préparer un protocole d'audit automatisé réutilisable.
5. Optimiser la procédure de collaboration entre ChatGPT, Claude et Gemini.

### 12.1 État figé du chapitre 1 et preuves de référence

| Version | SHA / référence |
|---|---|
| Dernier lot avant audit correctif | `071e606d468d4e07086d2b31f08594586bbbcd77` |
| Banque finale corrigée | [`54ec7f80babee4715940324eed2d9dff6aa80d2e`](https://github.com/adjedidi71-tech/mon-prof-de-maths/commit/54ec7f80babee4715940324eed2d9dff6aa80d2e) ; seul `banque_priorites.py` modifié (+62/-6). |
| Clôture / variantes | [`9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2`](https://github.com/adjedidi71-tech/mon-prof-de-maths/commit/9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2) ; seul `app.py` modifié (+45/-0). |
| Blob Git `banque_priorites.py` | `af69779534c74baf2b7a314fc3b178dbd0754a2a` |
| SHA-256 du fichier de banque | `af1647d51623c4868fa435d7627149eea5b1a49840eaf941ef8b490c8f1bf740` |
| Blob Git `app.py` | `f49e2c96625b493a572fc5e7a7016fe32419417b` |

La copie locale de la banque finale a été comparée à son blob Git lors de l'intégration ; son SHA-1 Git et SHA-256 ont également été vérifiés lors de cette passation. Pour reproduire la vérification sur un clone du commit :

```bash
git rev-parse 9f6d812:banque_priorites.py
git rev-parse 9f6d812:app.py
# Comparer le fichier du checkout courant si HEAD est bien le commit de référence :
git hash-object banque_priorites.py
python -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('banque_priorites.py').read_bytes()).hexdigest())"
```

Attention aux conversions automatiques de fins de ligne par Git sous Windows : le hash du blob de référence est indépendant du fichier de travail éventuellement converti. Ne pas modifier le code pour faire correspondre artificiellement un hash.

**Avant correction :** 76 000 tentatives, 75 508 réussites, 492 échecs (tous P8-M10), 351 540 champs structurels. Sur 30 banques complètes N8, 13 échecs ; les banques N7/N9 réussissaient. La cause était l'équilibrage sur le signe d'un écart absolu. La correction n'a pas changé Q5 ni la valeur positive attendue, elle a changé l'observation interne de la décision et la phrase R5. En parallèle, équilibrage P7-M04, correction N7 et repères N9. L'utilisateur a validé les propositions, puis autorisé l'intégration finale.

**Audit final après correction :**

| Niveau | Modèles | Tentatives | Réussies | Champs contrôlés structurellement |
|---|---:|---:|---:|---:|
| N7 | 26 | 26 000 | 26 000 | 104 000 |
| N8 | 24 | 24 000 | 24 000 | 120 000 |
| N9 | 26 | 26 000 | 26 000 | 130 000 |
| Total | **76** | **76 000** | **76 000** | **354 000** |

- 35 820 comparaisons avant/après, aucune différence non autorisée ; 2 000 contrôles ciblés des deux générateurs modifiés.
- P8-M10 : 492 A / 508 B ; P7-M04 : 503 A / 497 B ; MC073 : 503 B / 497 C sur 1 000 tirages chacun ; aucune égalité indésirable sur ces cas.
- 30 banques complètes et 30 séries de cinq exercices par niveau annoncées réussies (90/90 chacune), aucune répétition sur les trois séries précédentes dans ces essais. Le rapport JSON détaille les banques complètes et les répétitions ; ne pas extrapoler à l'historique complet de l'application (cf. §8).
- 14 000 Q5 recalculées indépendamment lors de l'audit précédent, sur P9-M11/M12/M14…M25 (14 modèles, 1 000 chacun) ; aucune erreur détectée dans ces recalculs. Les 354 000 autres contrôles de champs ne sont pas un recalcul indépendant de toutes les valeurs.
- Après publication, l'utilisateur : « tout ok sauf le bouton exercice similaire est manquant ». La cause exacte était la table des 31 modèles actifs supportés dans `app.py`, pas un problème mathématique. Ajout de 45 entrées ; 760 variantes directes testées ; commit `9f6d812`. L'utilisateur a confirmé « test ok ». Le chapitre 1 a alors été déclaré clôturé sur les tests convenus.

Les rapports d'origine joints dans `docs/production/audits_chapitre1/` permettent de distinguer les faits des résumés : `audit_mathicap_76_resultats.json`, `MathiCap_audit_final_76_modeles.csv`, `audit_mathicap_optimisations.json`, `resultats_correctif.json`, `resultats_correctif.csv`, `audit_final.py`. Ce dernier est un script historique du test local, pas le nouvel outil générique ; ses chemins éventuels doivent être adaptés. Les rapports finaux concernent la banque, pas un test de bout en bout Supabase exécuté par l'IA. Les tests utilisateur en production sont une validation distincte. Ne pas prétendre avoir effectué un nouvel audit de 76 000 tirages lors de la rédaction de ce dossier.

### 12.2 Guide maître V2 et règles nouvelles de travail

Le guide V1 du 22/11/2026 a été retrouvé, conservé dans les sources, puis enrichi en V2.0 au 1/12/2026. **V2 est la référence de méthode ; V3.1-E est le référentiel de difficulté**, ne pas confondre leurs numéros de version. Les règles pédagogiques de §5 sont conservées. Les nouvelles règles d'ingénierie sont un standard de travail proposé et accepté dans son principe pour les futurs chapitres, pas une autorisation de réécrire la banque en production.

Les enseignements nouveaux à appliquer sont :

- Registre central ID → niveau réel → notion → compétences → fonction → variantes, source unique de vérité ; vérifier les correspondances à chaque ajout. Sélectionner les IDs avant de générer les exercices, calculer la capacité depuis le registre, séparer alias historiques et actifs.
- Générateur reproductible avec `seed`, hasard local et paramètres valides par construction ; décision interne distincte du champ noté ; exceptions identifiées, tentatives bornées. Énoncé, attendu et correction dérivés du même état cohérent. Formateur commun plutôt que wrappers correctifs en cascade.
- Oracles séparés qui lisent les données de l'énoncé sans consulter les attendus/corrections. Énumération ou preuve indépendante des solutions optimales ; cas limites construits ; unités et tolérances explicites.
- Contrôler le générateur isolé, le sélecteur complet, les variantes directes et le registre UI. Puis vérifier le comportement réel en production, notamment sauvegarde et reprise. Le bug des 45 correspondances démontre pourquoi il faut ces deux niveaux de tests.
- Regrouper les changements ; préparer une version unique relue à partir du code final. Conserver avant/après, versions, graines et rapports. Ne pas déclarer la clôture si une erreur bloquante/majeure demeure ; documenter les mineures acceptées.

### 12.3 Kit de production livré (25 fichiers dans `MathiCap_Kit_Production_V2.zip`)

Le kit complet est fourni avec cette passation. Dans l'archive de passation, le dossier `docs/production/MathiCap_Kit_V2/` contient les fichiers d'origine du kit ; ce chemin est une **convention proposée** pour les rendre disponibles dans le dépôt, pas une assertion qu'ils y sont déjà. Si Claude ne reçoit que `HANDOFF.md`, lui transmettre aussi le ZIP du kit : le présent document ne remplace pas les scripts.

| Fichier ou dossier du kit | Utilité |
|---|---|
| `MATHICAP_GUIDE_MAITRE_CREATION_VALIDATION_CHAPITRES_V2.md` | Guide complet : V1 actualisé, règles, V3.1-E, fiche modèle, checklist, leçons du 1/12, architecture et procédure d'audit. À lire avant tout nouveau chapitre. |
| `LISEZ_MOI.md` | Mode d'emploi, commandes réelles, périmètre de validation et limites. |
| `CHECKLIST_LIVRAISON.md` | Liste de contrôle par jalon, jusqu'à la clôture. |
| `exemple_banque.py` | Démonstrateur autonome d'un modèle N7 (« Les cahiers du club »). `Modele`, `REGISTRE`, `MODELES`, `nombre`, `choix`, `presenter`, `generer_devis`, `selectionner`, `similaire`. Ne pas copier ce fichier à la place de `banque_priorites.py`. |
| `audit_mathicap.py` | Audit générique hors ligne : manifeste, tirages/graines, structure, déterminisme, variantes, sélection/historique, registre littéral dans app.py, comparaison baseline et oracles ; résultats CSV/JSON et erreurs reproductibles. |
| `oracles_exemples.py` | Oracles indépendants pour P7-M04, P7-M19, P8-M10 et le démonstrateur. Il reste 73 oracles historiques à écrire si une couverture complète est recherchée. |
| `manifest_chapitre1.json` | Inventaire des 76 modèles (ID, niveau effectif, fonction, options de contrôle et trois oracles), commit de référence et sélecteur. Utiliser ce manifeste plutôt que supposer les niveaux à partir des IDs. |
| `manifest_exemple.json` | Exemple de manifeste pour une nouvelle banque. |
| `preparer_lot.py` et `spec_lot_exemple.json` | Préparer les lots A/B et la correspondance organisateur à partir de graines choisies ; génération en Markdown, CSV, métadonnées. |
| `PROMPT_PHASE_A.md`, `PROMPT_PHASE_B.md` | Prompts indépendants séparés, à transmettre dans l'ordre et dans des conversations séparées. |
| `exemple_lot_anonymise/PHASE_A/` | `ENONCES.md`, `GRILLE_A.csv`, `SYNTHESE_A.csv`. |
| `exemple_lot_anonymise/PHASE_B/` | `CORRIGES.md`, `GRILLE_B.csv`. |
| `exemple_lot_anonymise/ORGANISATEUR/` | `CORRESPONDANCE_PRIVEE.csv`, `VERSION.json` ; à réserver à l'organisateur et jamais aux évaluateurs A. C'est un exemple sans données d'élève. |
| `validation_exemple/` et `validation_chapitre1/` | `rapport.json`, `modeles.csv` : preuves des tests du kit, pas les preuves de l'audit final complet du 1/12. |
| `sources_V1/` | Guide V1 original et ancien prompt Claude/Gemini, conservés pour traçabilité, pas la procédure à privilégier pour les nouveaux lots. |

### 12.4 Commandes du kit — audit et préparation des lots

Les commandes suivantes supposent que le kit est copié dans le chemin proposé et que les deux fichiers de production sont à la racine du clone. Elles sont à exécuter depuis `docs/production/MathiCap_Kit_V2/`, avec les chemins adaptés si le kit est décompressé ailleurs. Python 3.10+ recommandé par son README. Les outils n'exigent pas de paquet tiers ; les banques importées peuvent en exiger. N'exécuter que du code de confiance.

**Démonstrateur :**

```bash
cd docs/production/MathiCap_Kit_V2
python audit_mathicap.py --bank exemple_banque.py --manifest manifest_exemple.json --oracle oracles_exemples.py --require-oracles --draws 1000 --series 10 --out audit_demo
```

Attendu : 1 000 générations, 4 000 champs et 4 000 recalculs. Statut `CONTROLES_EXECUTES_OK` ne signifie pas « validé en production ».

**Chapitre 1 — audit rapide sans modification :**

```bash
python audit_mathicap.py --bank ../../../banque_priorites.py --manifest manifest_chapitre1.json --oracle oracles_exemples.py --app ../../../app.py --draws 30 --series 3 --jobs 4 --out audit_rapide
```

**Audit renforcé de référence :**

```bash
python audit_mathicap.py --bank ../../../banque_priorites.py --manifest manifest_chapitre1.json --oracle oracles_exemples.py --app ../../../app.py --draws 1000 --series 30 --jobs 4 --timeout 300 --out audit_complet
```

Ajuster `--jobs` et `--timeout` aux ressources réellement disponibles. Le timeout borne la durée de chaque processus de modèle et du sélecteur. Un dépassement n'est pas un succès. Les rapports s'enregistrent progressivement ; un rapport incomplet n'est jamais un audit terminé. Un code de sortie non nul indique un échec. Sous Windows, utiliser des chemins réels entre guillemets. Ces commandes sont celles documentées par le kit, avec adaptation des chemins ; **la commande d'audit renforcé V2 n'a pas été exécutée dans cette passation**.

**Comparaison avant/après :** ajouter `--baseline <chemin-vers-ancienne-banque.py>` avec un vrai chemin. Le manifeste compare par défaut les modèles déclarés inchangés. Si un modèle est volontairement modifié, `"inchange": false` dans le manifeste exclut sa comparaison exacte ; documenter les différences autorisées et réaliser des tests ciblés. Ne jamais exclure simplement un modèle parce qu’il échoue.

**Nouveau chapitre :** adapter un manifeste au registre réel. Les champs sont `id`, `niveau` effectif, `fonction`, `oracle` et, selon modèle, `binaire`, `question_choix` ou `observateur`, `tolerance`, `defi_obligatoire`, `titre_correction_obligatoire`. L'oracle renvoie question → valeur depuis `id`, `titre`, `enonce`, sans lire les attendus. Un observateur indépendant sert aux choix internes non notés. Utiliser `--require-oracles` pour les nouveaux modèles ; **ne pas l'utiliser sur le manifeste historique tant que les 73 oracles manquants n'ont pas été écrits**. Le sélecteur attendu accepte `difficulte` locale 1/2/3, `nombre`, `historique_modeles` ; si signature différente, écrire un adaptateur. `--app` vérifie un dictionnaire littéral déclaré dans le manifeste (actuellement `_MC_SIM_MODELES`) sans importer Streamlit. Pour un registre futur dynamique, créer un test de couverture équivalent, pas une table dupliquée pour satisfaire l'outil.

**Préparer un lot de contre-expertise :**

```bash
python preparer_lot.py --bank exemple_banque.py --manifest manifest_exemple.json --spec spec_lot_exemple.json --out lot_demo
```

Pour un vrai lot, adapter `--bank`, `--manifest`, `--spec`, `--out`. L'organisateur choisit trois graines contrastées par modèle ; le script ne garantit pas à lui seul la couverture d'un bord ou d'une autre branche. Relire le lot généré. Conserver des codes anonymes non ambigus par chapitre, version et lot ; aucun niveau historique, ID de production, graine, correction, indication de choix gagnant ou métadonnée privée dans la phase A. Les documents générés sont en Markdown, convertibles en PDF si souhaité. Ne jamais transmettre le dossier `ORGANISATEUR/` ou le ZIP complet aux évaluateurs A.

### 12.5 Validation réellement effectuée du kit V2

| Contrôle | Démonstrateur | Chapitre 1 | Total |
|---|---:|---:|---:|
| Tirages réussis | 1 000/1 000 | 1 520/1 520 (20/modèle) | 2 520/2 520 |
| Champs contrôlés structurellement | 4 000 | 7 080 | 11 080 |
| Réponses recalculées indépendamment | 4 000 | 260 (3 modèles) | 4 260 |
| Variantes directes testées | 10 | 760 | 770 |
| Banques / séries testées | 10 / 10 | 9 / 9 | 19 / 19 |

- Démonstrateur : 472 A / 528 B sur 1 000 tirages.
- Le premier passage CLI sur le chapitre 1 a été interrompu après 42 modèles par la limite d'exécution. Un second passage parallèle par appel direct aux mêmes fonctions worker et intégration du script a couvert les 76 ; le rapport `validation_chapitre1/rapport.json` mentionne explicitement ce mode d'exécution. Ne pas le présenter comme une exécution CLI complète ni comme le nouvel audit de 76 000 tirages.
- Tests négatifs : valeur NaN et correspondance de registre manquante dans un cas de test détectées. Export de lot vérifié pour un modèle, trois tirages, séparation A/B et organisateur.
- Le kit n'a pas été intégré à Streamlit et n'a pas été publié sur GitHub. Pas de test Supabase effectué par le kit. Le contrôle statique `--app` sur le vrai fichier `app.py` doit encore être inclus dans le prochain passage complet, même si les 76 correspondances ont été vérifiées sur GitHub après le correctif.
- La grammaire complète, la pertinence du niveau, l'exhaustivité de l'optimisation N9, les tests UI et les oracles manquants exigent des contrôles dédiés. Ne pas confondre `CONTROLES_EXECUTES_OK` et validation globale du produit.

### 12.6 Processus standard pour chaque prochain chapitre

| Jalon | Action et seuil technique proposé | Preuve attendue |
|---|---|---|
| Cadrage | Programme, prérequis, familles de problèmes et compétences ; couvrir N1–N9 ; ne pas imposer quatre/cinq questions à N1–N6. | Matrice chapitre/compétence/notion/niveau et limites. |
| Conception | Solution et oracle d'abord ; fiche V3.1-E pour nouveaux problèmes ; trois tirages contrastés. | Fiche modèle, attendu unique, cas limites, calcul indépendant. |
| Implémentation | Registre unique, génération reproductible, formatage commun ; smoke test 30 tirages par modèle. | Code importable et rapport rapide, variantes, inventaire. |
| Audit général | ≥200 graines par nouveau modèle lorsque nécessaire, vérification mathématique et rédactionnelle. | Recalculs couverts, aucune impossibilité non prévue. |
| Audit externe | Lots conseillés de 10–16 modèles selon longueur, 3 tirages/modèle, deux évaluateurs indépendants, A puis B. | Grilles complètes et synthèses, sans partage préalable des résultats. |
| Arbitrage | Dédupliquer, reproduire divergences, classer les anomalies, PDF groupé avant changement de sens. | Décisions utilisateur et liste de corrections ; refus conservés. |
| Audit final | 1 000 tirages par modèle N7–N9, oracles indépendants, cas limites, 30 banques et 30 séries par niveau, variantes, registre, comparaison baseline. | JSON/CSV avec graines, SHA, nombres structurels/recalculés distincts ; pas de bloquante ni majeure ouverte. |
| Livraison | Catalogue réel généré, une version consolidée, accord de publication, GitHub puis Streamlit. | Tests PC/mobile, correction, sauvegarde/reprise, variante, score, diagnostic ; clôture utilisateur. |

Les seuils sont des standards de travail proposés, pas des critères officiels de difficulté. Pour un vrai choix binaire, viser ~50/50 sans égalité ; la plage 45–55 % sur 1 000 tirages est un **signal d'investigation**, non une condition pédagogique absolue. Vérifier l'issue réellement observée, pas la cible demandée. La non-répétition sur trois séries suppose assez de modèles ; si la capacité est insuffisante, minimiser les répétitions inévitables. Les cas limites doivent être construits même si l'échantillon aléatoire n'en contient pas.

### 12.7 Collaboration ChatGPT, Claude et Gemini — méthode à conserver, rôles à adapter

**Répartition historique acceptée lors de la capitalisation :** ChatGPT était l'organisateur/développeur (architecture, conception, code, tests, préparation des lots, arbitrage et intégration), Claude et Gemini les deux évaluateurs externes indépendants, l'utilisateur décidait des changements pédagogiques et validait le test fonctionnel final. **Avec cette passation, Claude reprend le rôle d'organisateur/développeur.** Ne pas continuer à supposer que ChatGPT pilotera les prochains chapitres automatiquement. Pour conserver un regard indépendant, utiliser une conversation d'audit Claude séparée et sans accès à la banque/corrigés, Gemini, ChatGPT ou un autre évaluateur indépendant selon accès ; si l'indépendance n'est pas assurée, le dire. L'organisateur ne doit pas compter son propre avis comme une validation indépendante.

Protocole par lot :

1. Figer la version de banque, le manifeste et les trois graines par modèle ; créer les documents A/B et la correspondance privée. Conserver une trace du hash et des IDs organisateur.
2. Envoyer **le même prompt `PROMPT_PHASE_A.md`, les mêmes énoncés et grilles A** à chaque évaluateur, dans des conversations séparées. Aucune correction, niveau attribué, code Python, historique de note ni réponse d'un autre évaluateur. Résoudre chaque Q1…Q4/Q5, avec unités et contre-calculs, proposer un profil P/S/C/D/E sans score inventé. Si la question est ambiguë, écrire `INDÉTERMINABLE` et expliquer ce qui manque, sans fabriquer une hypothèse.
3. Après remise complète A de chaque évaluateur, vérifier unicité code/tirage/question, couverture des lignes, résultats et synthèse. Un lot de 16 modèles × 3 tirages contient 48 lignes si la grille est par tirage ; adapter aux colonnes exactes et ne pas déclarer complet un fichier tronqué.
4. Seulement après dépôt A, transmettre **`PROMPT_PHASE_B.md`, les corrigés et la grille B** à l'évaluateur correspondant. Comparer à ses propres calculs A, expliquer les écarts ; ne jamais réécrire rétroactivement les résultats A. Examiner la justification, l'origine des données, les unités, les arrondis, l'optimalité et les formulations de 5e.
5. L'organisateur rapproche les résultats par code anonyme, tirage et question, résout les désaccords par preuve mathématique (un accord entre IA n'est pas une preuve). Distinguer **BLOQUANTE** (réponse impossible/fausse ou optimum invalidé), **MAJEURE** (ambiguïté déterminante, correction contradictoire, difficulté nettement inadéquate), **MINEURE** (formulation/accord/unité sans effet sur la valeur), **AUCUNE**. Isoler les simples suggestions facultatives.
6. Produire une synthèse et un PDF unique des modifications nécessaires (ancien barré, nouveau souligné en vert, impact sur attendu). Faire valider les changements de sens en un seul lot cohérent. Les propositions refusées restent tracées et ne sont pas réintroduites. Corriger les erreurs objectives et retester systématiquement.
7. Si modification des paramètres, contraintes ou réponse, refaire un audit ciblé sur les variantes concernées. Pour une correction purement linguistique, relecture et test ciblés peuvent suffire, avec non-régression documentée. Ne pas recommencer les cinq lots sans raison.
8. Archiver résultats A et B originaux, correspondance organisateur (privée), arbitrage, version finale, rapport de tests et validation utilisateur. Mettre à jour le guide à partir des enseignements réellement nouveaux, pas de simples préférences d'un évaluateur.

### 12.8 Fiche modèle obligatoire à compléter pour les nouveaux problèmes

```text
Chapitre / sous-notion :
ID / titre distinctif :
Niveau réel visé (N7/N8/N9) :
Compétences évaluées / annotation du diagnostic :
P / S / C / D (0–3), E par question et marqueurs B/G/X :
Q1 : résultat noté / dépendances / unité :
Q2 : résultat noté / dépendances / unité :
Q3 : résultat noté / dépendances / unité :
Q4 : résultat noté / dépendances / unité :
Q5 si N8/N9 : résultat noté / domaine admissible / recherche :
Nouveau défi (obligatoire N9, conditionnel N8, avant Q5) :
Contraintes effectives et cas limites :
Variations attendues / issue réelle du choix :
Oracle indépendant / preuve d'optimalité (≤5 scénarios utiles si optimisation encadrée) :
R1–Rn : calculs, unités, origine des données, conclusion :
Contrôles structure, absence de consigne opératoire, grammaire :
Tirages / graines / couverture des oracles / cas limites :
Tests de sélection, variantes, diagnostic, non-régression :
Statut : CONÇU / À CORRIGER / TESTÉ PYTHON / TESTÉ STREAMLIT / VALIDÉ UTILISATEUR
```

## 13. Sources et limites de la passation

Sources directement vérifiées le 1/12/2026 : fichiers du dépôt `main` au commit de référence, notamment `app.py`, `banque_priorites.py`, `requirements.txt`, `README.md`, `mathicap_accueil.py`, `auth_persistante.py`, les modules QCM et diagnostic indiqués au §3 ; historique des derniers commits ; guide V1, guide V2 et kit complet ; rapports JSON/CSV de l'audit final et de validation des outils. Les validations utilisateur et préférences pédagogiques proviennent des échanges du projet. Les décisions ultérieures explicites doivent rester prioritaires.

Limites à conserver : pas d'accès de cette passation aux consoles privées Supabase/Streamlit ni aux valeurs des secrets ; pas de vérification exhaustive du schéma/RLS, du runtime, des dépendances installées, de la visibilité actuelle du site ni de la couverture de chaque objectif du programme officiel 2026–2027 (référence réglementaire et cadrage partiel vérifiés au §5.1) ; inventaire Git complet à réaliser sur clone. Les tests chiffrés sont ceux des sessions précédentes et de leurs rapports, pas une nouvelle campagne exécutée en rédigeant ce document. Les deux risques nouveaux de registre de compétences et d'historique sont des constats statiques à reproduire en test. Le chapitre 1 reste validé sur les scénarios convenus, sans prétendre à une absence universelle de défauts.

**Ce document et ses annexes n'ont pas été publiés sur GitHub par la passation.** Ils sont prêts à être placés à la racine (`HANDOFF.md`) et, si souhaité, dans `docs/production/` pour les outils et preuves. Avant publication, tenir compte de la visibilité du dépôt et des documents organisateur. Ne pas ajouter de secret, de données personnelles d'élève ou de fichier de travail non nécessaire.

## 14. Suivi depuis la passation

- **1er décembre 2026 — lots 1 et 2 (Claude), PR #2.** Kit V2 intégré dans `docs/production/MathiCap_Kit_V2/` ; test P8-M10 aligné sur l'écart positif (CI rouge depuis `3ed48e2`) ; `.gitignore` ajouté ; `validation_independante_v3.py` archivé (faux écart sur P9-M06). Constat : 0 modèle sur 76 réellement annoté (les 31 entrées historiques visent d'anciens schémas) ; registre `ANNOTATIONS_BANQUE_20261201` ajouté pour les 76 modèles. Historique : `mathicap_historique.id_modele_pour_niveau` rattache les 5 reclassés à leur niveau réel. Banque inchangée. Rapport et tests : `docs/production/audits/lot2_20261201/RAPPORT.md`. Points à arbitrer par l'utilisateur : « écart signé » dans P8-M24 Q5, double question dans P7-M09 Q4, validation des codes d'annotation. Tests Streamlit/Supabase du lot 2 non exécutés par Claude.
- **1er décembre 2026 — arbitrages de l'utilisateur et lot 3 pédagogique (Claude), PR #2.** Annotations : P8-M03 Q1–Q3 en R, P8-M15 Q5 en B ; six catégories et registre historique conservés. P8-M24 Q5 : « Combien de minutes resteront après le tournoi ou combien de minutes manqueront pour le terminer ? », réponse positive, observateur d'équilibrage fondé sur les durées et non sur le signe de R5. P7-M09 Q4 (achat impossible) : « Combien de pièces lui manque-t-il pour acheter cet équipement ? ». `audit_mathicap.py` détecte désormais toute forme « signé(e)(s) » dans les questions. Rapport : `docs/production/audits/lot3_20261201/RAPPORT.md`. Rapports historiques absents du ZIP : non reconstitués, voir `docs/production/audits_chapitre1/LISEZ_MOI.md`. Fusion de la PR subordonnée à la validation fonctionnelle Streamlit de l'utilisateur.
- **2 décembre 2026 — tests Streamlit N7/N8/N9 de l'utilisateur et lot 4 (Claude), PR #2.** 3 × 4 séries vérifiées : 0 erreur de calcul, 0 modèle répété. Lot A : `mathicap_saisie.py` est la seule règle de lecture des nombres (milliers avec espace, virgule/point, unité attendue, négatifs) pour l'exercice principal, les exercices similaires et le premier résultat du diagnostic ; une saisie illisible n'est ni comptée ni enregistrée ; les bilans historiques sont relus avec la règle de l'époque. Lot B : corrections rédactionnelles (P7-M15 Q4, P9-M09 « 0 châssis », P8-M05 montants et sans négatif, P8-M07 sans division décimale, P8-M22, P8-M26, signe moins, autres résultats négatifs des corrections) ; aucune réponse attendue modifiée (11 400 exercices comparés). P9-M12 : tirages à bénéfice actuel strictement négatif (≈ 3 %) rejetés et régénérés (décision de l'utilisateur), 0 € admis, tirages conformes identiques. Lot 4 bis (retours Streamlit) : saisies ambiguës « 1.000 » refusées, dictionnaire d'unités `mathicap_unites.py`, écriture « 19 600 » à la source via `mathicap_format.py`, guide V2 § 11. Lot C (familles de raisonnement dans le sélecteur) à présenter séparément. Rapport : `docs/production/audits/lot4_20261202/RAPPORT.md`.

---

## Par où commencer (résumé, 10 lignes maximum)

1. Lire `HANDOFF.md`, le guide maître V2 et `LISEZ_MOI.md` ; conserver leurs versions.
2. Vérifier le HEAD de `main` contre `9f6d812` et inventorier les fichiers réellement présents.
3. Installer l'environnement de test sans divulguer les secrets ni toucher aux données de production.
4. Relancer `unittest` et l'audit rapide V2 ; vérifier registre, diagnostic et historique des cinq reclassements.
5. Traiter les éventuels défauts d'intégration par un lot ciblé, sans rouvrir les 76 modèles validés.
6. Cadrer le chapitre 2 (Nombres relatifs proposé), vérifier le programme et obtenir l'arbitrage utile.
7. Créer la nouvelle banque avec registre unique, générateurs reproductibles, corrections communes et oracles indépendants.
8. Appliquer le protocole d'audit A/B, les tests finaux et la validation groupée avant toute publication.
9. Tester le produit sur Streamlit, préserver la sauvegarde et mettre à jour le guide et la passation à chaque clôture.
