# MathiCap — Guide maître de création, d'audit et de validation des banques d'exercices

**Version : 2.0 — 1er décembre 2026**  
**Destinataire prioritaire : l'assistant qui développe MathiCap, et tout évaluateur indépendant.**  
**Champ : futurs chapitres de 5e, en particulier la catégorie « Je résous des problèmes », niveaux 7, 8, 9.**  
**Statut : référentiel consolidé après clôture du chapitre 1.** Les sections historiques sont conservées ; les nouvelles procédures techniques sont proposées pour les futurs chapitres, sans migration automatique de l’existant.

> **Objectif prioritaire :** concevoir une fois, vérifier suffisamment, présenter un lot cohérent et éviter de faire corriger plusieurs fois par l'utilisateur les mêmes défauts. Ce guide est une **liste de vérification obligatoire**, pas un prétexte pour complexifier les exercices ou multiplier les validations.
>
> **Source de vérité :** la banque réellement utilisée et les dernières décisions explicites de l'utilisateur. Ce fichier est une référence méthodologique ; il ne remplace ni l'examen du code courant ni les tests. En cas de contradiction avec une décision ultérieure de l'utilisateur, mettre ce guide à jour en indiquant la modification.

---

## 0. Règles non négociables — lire avant de commencer

1. **Ne jamais dicter l'opération dans l'énoncé d'une question** : proscrire « Soustrais B à A », « Divise… », « calcule d'abord… », « après calcul du nombre de conteneurs… ». La question demande **ce qu'il faut trouver**, et non **comment le trouver**. Les calculs appartiennent au corrigé.
2. **Ne jamais employer « différence signée », « variation signée », « solde signé » dans une question destinée à un élève de 5e.** Préférer des formulations naturelles et neutres : « Quel est l'écart entre les deux coûts ? », « Combien reste-t-il ou combien manque-t-il ? ». « De combien A est-elle plus chère ? » ne convient **que si A est réellement plus chère dans tous les tirages visés**. S'assurer que la question admet **une seule réponse auto-notée**. Ne pas transformer automatiquement une réponse négative en valeur absolue : préciser ce qui est évalué et ce que signifie le résultat dans le corrigé.
3. **Une seule réponse évaluée automatiquement par question.** Une question demandant à la fois « quel chemin ? » **et** « combien de pièces ? » exige deux réponses ; soit la reformuler autour d'une seule donnée, soit disposer explicitement d'une interface de réponse adaptée. Ne jamais faire semblant de noter deux informations dans un seul champ numérique.
4. **N7 : 4 questions. N8 et N9 : 5 questions.** La dernière question est une résolution ou synthèse authentique ; elle ne doit pas simplement répéter Q4 sous d'autres nombres.
5. **« Nouveau défi » est entre Q4 et Q5** et n’altère pas rétroactivement Q1–Q4. Obligatoire en N9 ; en N8, un seul repère lorsqu’un nouveau défi est effectivement introduit. Aucun repère Q5 en N7. Cette précision respecte les modèles N8 validés qui ne portent pas ce libellé.
6. **Les cinq corrections N8/N9 (quatre en N7) sont « Réponse 1 » … « Réponse 5 ».** Pas de double bloc « Réponses attendues » puis « Méthode ». Chaque réponse donne les calculs utiles, une phrase très courte si nécessaire, et le résultat avec unité.
7. **En R5, rappeler l'origine du besoin** : donnée de l'énoncé, calcul immédiat, ou « (réponse 3) ». Montrer les expressions de calcul de chaque option utile ; expliquer pourquoi l'option retenue est admissible et meilleure. Ne pas répéter intégralement les calculs déjà faits.
8. **Pour les recherches de choix N9 : au plus cinq scénarios pertinents à examiner** (repère pédagogique validé pour les Q5 d'optimisation encadrées). Il ne s'agit **pas** d'une limite de cinq opérations, ni d'un plafond sur l'indicateur E. Exclure les scénarios dominés seulement si leur domination est démontrable, et inscrire dans l'énoncé une contrainte crédible limitant les options.
9. **Vrai choix binaire unique :** les deux issues doivent varier, viser environ 50 % chacune à l'échantillonnage, sans égalité si la question exige un gagnant. Ne jamais retoucher arbitrairement la réponse pour forcer une issue : régénérer **tout le tirage cohérent**. **Optimisations à plusieurs solutions :** exiger la diversité et l'exactitude, mais **ne pas imposer 50/50** entre A seul, B seul et mélange.
10. **Pas de situation mathématiquement impossible non annoncée.** Si la question suppose une solution, garantir sa faisabilité à la génération (budgets, places, masses, simultanéité, stocks, nombre de lots, contraintes cumulées).
11. **Le référentiel V3.1-E est destiné à la conception et à l'évaluation des NOUVEAUX modèles.** Ne pas retoucher un stock validé rétroactivement pour le faire entrer dans ses repères. Les reclassements restent des décisions explicites, distinctes de l'audit.
12. **Avant toute livraison : relire les textes réellement générés**, et pas seulement le code ou un PDF de maquette. Un PDF préparatoire n'est pas une preuve de bon fonctionnement de `banque_priorites.py`.
13. **Ne pas faire perdre du temps à l'utilisateur :** regrouper les changements cohérents ; ne solliciter sa validation qu'à des jalons utiles (conception d'ensemble, puis version de relecture), pas après chaque virgule. Produire un seul fichier consolidé à installer.

---

## 1. Référentiel pédagogique V3.1-E pour les futurs exercices

### 1.1 Les cinq dimensions, évaluées séparément

| Critère | Niveau 0 | Niveau 1 | Niveau 2 | Niveau 3 |
|---|---|---|---|---|
| **P — Planification** | Toutes les étapes sont données | Une étape est à trouver | Plusieurs étapes sont à organiser | Stratégie globale à concevoir et contrôler |
| **S — Structure** | Calculs isolés | Chaîne simple ou branches guidées | Inversion, sélection, arrondi ayant un effet réel | Dépendances imbriquées, réévaluation complexe |
| **C — Contraintes** | Aucune contrainte active | Une restriction active | Deux contraintes actives ou interactives | Plusieurs contraintes et cas limites significatifs |
| **D — Décision** | Procédure unique | Test ou choix simple guidé | Comparaison calculée d'options concurrentes | Exploration et preuve d'optimalité ou de faisabilité |
| **E — Profondeur des étapes intermédiaires** | **E0 / SQ0** : réponse directe | **E1 / SQ1** : un résultat intermédiaire indispensable | **E2 / SQ2** : deux résultats intermédiaires successifs | **E3 / SQ3+** : au moins trois, ou exploration complexe explicitée |

**Précision importante :** il n'existe **pas** de pondération officielle validée pour E, ni de seuil total sur 100 qui classe à lui seul un modèle. Les notes P/S/C/D et E aident au jugement pédagogique, mais ne le remplacent pas.

**Marqueurs associés à E (descriptions, pas des points à additionner) :**

- **B — Branches** : plusieurs options sont calculées en parallèle ; ne pas confondre largeur de l'exploration et profondeur d'une chaîne de calcul.
- **G — Guidage** : les questions précédentes fournissent une partie des étapes ; ne pas recompter leurs résultats comme des étapes nouvelles dans la question suivante.
- **X — Exploration** : recherche d'une solution optimale ou faisable parmi plusieurs décisions possibles, avec contraintes. Une liste d'options déjà entièrement calculées n'est pas nécessairement une véritable recherche X.

**Règles de comptage :** un quotient, son reste et l'arrondi au lot supérieur constituent une **même procédure de division**, non trois sous-questions. Les calculs des branches A/B, s'ils sont indépendants, ne s'ajoutent pas mécaniquement comme autant d'étapes successives. Noter la dépendance réelle des calculs, pas la longueur du texte.

### 1.2 Profils de conception

| Niveau | Intention | Profil E indicatif | Dernière question |
|---|---|---|---|
| **N7 — Consolidation guidée** | Traduire et relier des calculs accessibles | SQ0 dominantes ; SQ1 admises ; SQ2 rare et guidée | Synthèse, vérification ou seuil simple, souvent préparé |
| **N8 — Transfert** | Réutiliser des acquis après changement d'une donnée ou d'une condition | Plusieurs SQ1 ; une ou deux SQ2 possibles ; SQ3+ exceptionnelle | Recalcul, choix simple, lots et restes, contrainte effective |
| **N9 — Intégration** | Articuler contraintes et stratégies | SQ2/SQ3+ plus fréquentes **ou** vraie recherche X ; pas de quota rigide | Comparaison de stratégies, faisabilité ou optimum justifié, **avec recherche bornée** |

**Ne pas biaiser la difficulté :** des chiffres plus grands, un contexte plus long, davantage de questions ou des opérations nombreuses mais dictées n'impliquent pas un niveau supérieur. Un exercice N9 peut être exigeant avec Q1–Q4 relativement simples si Q5 mobilise une vraie autonomie et plusieurs contraintes ; à l'inverse, un choix entre deux devis sans réflexion peut relever d'un niveau inférieur.

### 1.3 Cas historique à ne pas oublier

Sur la banque « Opérations » validée le 01/12/2026, deux modèles historiquement nommés **P9-M01 — Le potager du collège** et **P9-M13 — Les fournisseurs du laboratoire robotique** ont été **reclassés en N8**, et ne doivent plus être tirés en N9. En sens inverse, P8-M03, P8-M05 et P8-M06 appartiennent au N9. P8-M21, retiré de la sélection, est remplacé par P8-M26. Répartition contrôlée à cette date : **26 N7 / 24 N8 / 26 N9 = 76 modèles actifs**. Ne pas inférer le niveau actuel du préfixe historique de l'identifiant. Ce point est un **précédent de gestion de la sélection**, pas un quota pour les futurs chapitres.

---

## 2. Conception d'un nouveau chapitre : procédure rapide en six étapes

### Étape A — Cadrer une seule fois le chapitre

Avant d'écrire du Python, établir une **matrice courte** : sous-notions du programme réellement couvertes, compétences recherchées, prérequis, erreurs d'élèves fréquentes, familles de problèmes et nombre de modèles souhaité par niveau. Pour un nouveau chapitre, vérifier le programme et les conventions mathématiques applicables ; ne pas recopier aveuglément les contraintes du chapitre « Opérations ».

**Livrable interne :** tableau `ID provisoire | titre unique | compétence | Q1–Q5 (objectif seulement) | difficulté P/S/C/D/E | contraintes | forme de Q5 | réponse notée | cas limites`.

**Prévention des doublons :** varier les scénarios (vie scolaire, sciences, jeux, loisirs, transport, lecture, culture, etc.) **et surtout les structures mathématiques**. Deux énoncés avec des personnages différents mais le même algorithme ne constituent pas deux modèles variés. Distinguer les titres lorsque plusieurs exercices partagent un thème.

### Étape B — Concevoir la solution AVANT l'énoncé

Pour chaque modèle :

1. Définir les grandeurs, les contraintes, la solution et son unité.
2. Écrire un algorithme de **résolution de référence indépendant** du générateur.
3. Identifier les cas limites : reste nul/non nul, manque/réserve, budget suffisant/insuffisant, A/B/tie, option dominée, capacité atteinte, impossibilité.
4. Définir une Q5 exigeante mais **bornée** ; si elle compare des quantités de B, fixer une disponibilité de B plausible et ne pas examiner plus de cinq scénarios pertinents.
5. Vérifier qu'une seule réponse est attendue dans le champ, que la réponse est reproductible à partir de l'énoncé et qu'aucune donnée n'est cachée.

**Conception recommandée :** produire au moins trois tirages contrastés **avant** d'accepter l'énoncé : un courant, un limite, un menant à une autre branche ou solution optimale. Si l'on ne sait pas varier le résultat sans rendre le problème incohérent, revoir la structure du modèle dès maintenant.

### Étape C — Rédiger Q1…Q5 et les corrections dans leur forme finale

Écrire d'abord **un tirage intégralement résolu** par modèle. Préparer un **catalogue unique** de relecture (PDF ou HTML) contenant les énoncés et corrections de tous les modèles du lot, pas une succession de versions partielles.

**Énoncés :** français simple, âge 5e, phrases précises, données utiles visibles. Q1…Q4 conduisent logiquement à Q5 sans la résoudre par avance ; le « Nouveau défi » apporte une vraie nouveauté, pas un prétexte narratif. Pour N9, ne pas donner le mode opératoire dans Q3/Q4, même si les corrections le détaillent.

**Corrections :** une section par question, calculs réels et naturels, ni télégraphiques ni interminables. R5 commence par le **besoin et son origine** : « Besoin : 180 carreaux (donnée de l'énoncé) » ou « Il manque 34 € (réponse 4) ». Ensuite calcul de chaque scénario et conclusion unique. Pour les lots : préciser quotient et reste lorsqu'ils justifient l'achat du dernier lot, avec l'unité du reste (`1 300 g`, pas `1 300 (en grammes)`).

**Contrôle rédactionnel systématique :**

- Pas de « signé/signée », « soustrais », « divise », « après avoir calculé… », « utilise telle formule… » dans **les questions**.
- Pas de `//`, `ceil`, `Maximum(…)`, `Minimum(…)`, `⌈ ⌉`, `**` orphelins, syntaxe Python ni `1 doses` / `1 carreaux` dans **les textes visibles**.
- Notation décimale française, unités cohérentes et pluriels corrects.
- Les calculs de R5 tiennent compte **de toutes** les contraintes (budget, temps, stock, places, réserve, tarifs conditionnels).
- Éviter la répétition mécanique « expression complète » ; reprendre le résultat de R2/R3/R4 si disponible.
- Questions qui demandent un **seul résultat noté** ; la réponse et la correction portent sur la même grandeur.

### Étape D — Implémenter proprement

1. Lire **la dernière version réellement installée ou destinée à l'être**, les fonctions voisines, le registre de sélection, les traitements communs et l'interface de notation. Ne pas modifier une copie historique par erreur.
2. Privilégier **une source unique de vérité** pour paramètres, calculs de référence, mise en forme, choix A/B et sélection de modèles. Préférer des changements minimaux et regroupés ; éviter les séries interminables de correctifs enveloppants qui rendent les dépendances invisibles.
3. Générer **des paramètres cohérents**, puis déduire énoncé, champs `attendu`, unités et correction **du même état**. Ne jamais bricoler la valeur attendue après coup pour correspondre à un texte prédéfini.
4. Si les paramètres sont rejetés pour non-respect d'une contrainte, imposer des tentatives bornées et une stratégie de repli clairement testée. Pas de boucle aléatoire infinie ; pas de cas « impossible de diversifier » laissé en production.
5. Garantir la **reproductibilité par graine** si le modèle utilise `seed` ; tenir compte aussi des générateurs historiques qui exploitent le hasard global.
6. En cas de déplacement de niveau, modifier la **sélection effective** en un seul endroit : modèle présent une fois, absent du niveau d'origine. Ne pas renommer aveuglément les identifiants historiques : évaluer l'effet sur sauvegardes, diagnostics et reprises.
7. Ne pas modifier `app.py`, authentification, Supabase ou le format des séries sans nécessité vérifiée. Si ces changements sont indispensables, les traiter comme un lot séparé avec tests d'intégration.

**Schéma de sortie observé en novembre 2026 dans `banque_priorites.py` :** exercice avec `id`, `titre`, `enonce`, `champs_reponse` (notamment `attendu`, `type`, `libelle`, `unite` selon le type) et `correction`. La fonction `generer_exercices_priorites(difficulte, nombre, historique_modeles)` représente la sélection. **Ce schéma doit être redécouvert dans la version courante, et non supposé immuable.**

### Étape E — Valider en trois cercles, sans répétition manuelle inutile

**Cercle 1 — Automatique, à chaque changement**

- Import Python, syntaxe, pas d'exception ; inventaire complet, identifiants uniques, niveaux attendus.
- N7 = 4 questions, N8/N9 = 5 ; même nombre de champs notés, même nombre de « Réponse » ; **un seul** « Nouveau défi » en N9, ou en N8 lorsque le modèle introduit un défi.
- `enonce`, `correction`, `attendu`, types et unités présents ; pas de valeur invalide, pas de texte parasite ni de motifs interdits.
- Graine identique → mêmes énoncé, correction et réponses attendues (pour les générateurs conçus pour accepter une graine).
- Vérification des accords pour 0/1/pluriel, et comparaison des chiffres cités dans l'énoncé avec ceux utilisés dans le corrigé.

**Cercle 2 — Mathématique, sur tirages et cas limites**

- Calcul **indépendant** de chaque `attendu` depuis les paramètres, voire depuis l'énoncé lorsque possible (ce test doit être séparé des formules du générateur).
- Pour les minima/maxima : **énumérer toutes les solutions admissibles** sur le domaine borné, recalculer coût/score/temps, vérifier le minimum, les égalités et le départage. Ne pas simplement recalculer la formule qui a produit `attendu`.
- Tester les bords : reste 0, reste 1, lot exact, budget 0, capacité pleine, stock insuffisant, contraintes en conflit, variante contre-intuitive, limites simultanées.
- Pour une comparaison strictement binaire : aucun ex æquo ; les deux issues apparaissent. Mesurer la répartition sur une série de graines ; un ratio proche de 50/50 est le but, pas une garantie arithmétique sur chaque échantillon.
- Pour une optimisation à plusieurs solutions : documenter la diversité des vainqueurs et l'éventualité d'optima multiples ; ne pas calibrer artificiellement les trois catégories à parts égales.

**Cercle 3 — Pédagogique et intégration**

- Relire de **vrais énoncés/corrigés générés** : au minimum un tirage courant, un cas limite, une variante dont la décision change.
- Evaluer P/S/C/D/E et B/G/X sur le **raisonnement réel**, pas l'impression d'une Q5 longue. Confirmer la progression N7→N9 sans inventer un score chiffré officiel E.
- Vérifier que l'élève peut comprendre la consigne et que le corrigé permet de retrouver **chaque résultat final** sans dévoiler la méthode dans la question.
- Test Streamlit : génération, une seule valeur par champ, vérification des réponses, correction affichée, sauvegarde et reprise d'une **nouvelle** série, version ordinateur et smartphone. Dire explicitement si ce test d'intégration n'a **pas** été réalisé.

**Seuils de test proposés pour accélérer les prochains chapitres (objectifs internes, non règles pédagogiques déjà validées) :**

| Passage | Échantillon recommandé | Condition de passage |
|---|---|---|
| Smoke test | 20–30 tirages par modèle après chaque changement | 0 erreur structurale, 0 texte interdit |
| Audit général | ≥200 graines par nouveau modèle | 0 résultat impossible/erroné sur les cas couverts |
| Audit renforcé | ≥1 000 graines pour modèles à choix, contraintes complexes ou tirages rejetés | aucune égalité illégitime ; diversité ; pas d'exception |
| Vérification indépendante | ≥3 variantes contrastées par modèle, puis échantillonnage exhaustif des petits espaces de recherche | réponses et minima retrouvés de façon indépendante |
| Contrôle de distribution binaire | ≈1 000 tirages par modèle concerné | résultat proche de 50/50, sans égalité ; hors plage 45–55 %, examiner les causes |

**Actualisation V2 :** 1 000 tirages par modèle pour l’audit final d’un chapitre N7–N9, et audit renforcé des cas limites indépendamment de ce nombre. Le seuil 45–55 % reste un indicateur d’investigation, non une condition pédagogique absolue.

**Attention :** 200 ou 1 000 tirages sans erreur ne prouvent pas l'absence de toutes les erreurs ; documenter ce qui a réellement été vérifié. Augmenter l'échantillon ou corriger par construction quand une anomalie dépend d'un cas rare. Ne jamais annoncer « 0 erreur » sur des contrôles non exécutés.

### Étape F — Une seule livraison consolidée et traçable

Livrer **une seule banque complète**, pas des fragments concurrents, accompagnée de :

1. Un catalogue HTML ou PDF **généré à partir du nouveau code** (pas d'un texte provisoire), avec au moins trois tirages contrastés pour les modèles nouveaux ou sensibles.
2. Un rapport bref : modèle, modifications, statut, tests réellement exécutés, limites et problèmes restants.
3. Un inventaire des modèles et niveaux, et un contrôle de non-régression des chapitres et niveaux non concernés.
4. Une instruction d'installation explicite : branche d'essai, sauvegarde, remplacement minimal, tests Streamlit, puis éventuelle mise en production sur validation de l'utilisateur.

**Ne jamais présenter un correctif comme installé ou validé dans l'application si seuls les tests Python ont été exécutés.** Vérifier le chemin et l'existence de chaque fichier avant de fournir un lien de téléchargement.

---

## 3. Contrôles ciblés qui ont évité ou révélé des erreurs dans « Opérations »

| Cas réel | Défaut observé | Garde-fou obligatoire pour les prochains chapitres |
|---|---|---|
| **Championnat / terrains (ancien P9-M14)** | Le nombre de terrains était supérieur au nombre de matchs réellement simultanés ; temps minimal annoncé impossible | `matchs_simultanés ≤ min(terrains, équipes // 2)` ; construire ou prouver un calendrier réalisable, puis choisir le **moins cher parmi les options respectant la durée** |
| **Recyclage (P9-M07)** | R5 examinait 0 B alors que Q4 avait déjà étudié B seul et que le nouveau tarif dépendait d'au moins un B ; essais dominés | Si tarif réduit conditionnel, le dire dans l'énoncé ; R5 examine B = 1, 2, 3 si c'est la contrainte ; limiter B aux quantités pertinentes et justifier A restant |
| **Mangas (P9-M05)** | R5 continuait à tester 3 B alors que 2 B suffisaient déjà | Arrêter quand le besoin est couvert **si** un B supplémentaire payant ne peut pas améliorer une autre contrainte ; ne pas s'arrêter au premier cas faisable si un coût inférieur reste possible ailleurs |
| **Mosaïques, engrais, BD, cosplay** | Mélanges toujours gagnants, trop de possibilités, origine du besoin absente | Borner les choix dans l'énoncé ; recalculer l'optimum sur chaque tirage ; diversifier les compositions de solutions ; R5 rappelle la donnée ou la réponse antérieure |
| **Jeu de piste (P8-M05)** | Budget presque toujours insuffisant, Q5 trop complexe, quantités d'équipes non variables | Faire varier les deux états du budget si c'est un choix pédagogique ; distinguer « reste »/« manque », valeur attendue et nouveau supplément demandé |
| **Spectacle et dernières places (P9-M12)** | Trop de couples billets adultes/élèves possibles | Rendre le nombre de billets adultes **variable selon le tirage mais fixé dans l'énoncé** ; calculer le complément élève et vérifier places + bénéfice |
| **Cinéma** | Tarif fixe d'extension interprétable comme coût initial ; extension facturée inutilement | L'énoncé précise « supplément fixe pour 10 places supplémentaires » ; comparer la capacité réelle et ne facturer l'extension que si elle est utilisée et autorisée |
| **Aventure en jeu vidéo / manga** | « différence signée » et consignes qui dictent la soustraction | Poser la question sur l'écart ou l'avantage en langage courant ; la correction explique les opérations et l'interprétation des nombres négatifs |
| **Lots / boîtes / conteneurs** | Arrondis sans explication, nombres de lots faux, `1 lots` ou reste sans unité | Divisions euclidiennes avec quotient/reste, condition d'achat entier ; accords au singulier/pluriel contrôlés sur les tirages |
| **Deux modèles au nom similaire** | Exercice confondu avec une autre version | Donner des titres distinctifs et vérifier correspondance ID ↔ niveau ↔ fonction ↔ titre |
| **PDF préparatoire ≠ code** | Une correction validée en maquette réapparaissait autrement dans le générateur | Re-générer un catalogue **depuis le fichier final** et l'auditer ; automatiser la détection des formulations interdites |

### Risques de code spécifiques à la banque actuelle

La banque « Opérations » inspectée le 22 novembre 2026 (`MathiCap_Banque_N9_MAJ_20261122/banque_priorites.py`) est volumineuse (~12 000 lignes) et comporte plusieurs couches de fonctions et de wrappers successifs. Pour les **prochains chapitres**, rechercher une architecture plus simple **sans refactorisation risquée de la banque déjà validée** : fonctions de génération ciblées, calculs de référence séparés, formatage commun, registre central de modèles, tests automatisés à côté de la banque. Ce point est une **recommandation d'ingénierie**, pas un changement autorisé de l'existant.

---

## 4. Checklist finale anti-régression — cocher avant chaque livraison

### A. Pédagogie

- [ ] Compétences et niveau vérifiés sur **trois variantes contrastées** ; V3.1-E appliqué seulement aux nouveaux modèles.
- [ ] Chaque Q5 fait réellement travailler la compétence annoncée ; Q5 ne répète pas Q4.
- [ ] Aucun mode opératoire révélé dans une question ; aucune occurrence de « signé/signée » dans les textes affichés.
- [ ] N7 : 4 questions ; N8/N9 : 5 ; une seule valeur notée par question.
- [ ] Un seul « Nouveau défi » en N9 (et en N8 si défi), situé entre Q4 et Q5, sans confusion sur les données qui changent.
- [ ] Maximum cinq scénarios utiles en Q5 d'optimisation ; contraintes de cette limitation plausibles et énoncées.

### B. Mathématiques

- [ ] Paramètres, énoncé, attendu et correction provenant du **même tirage**.
- [ ] Tous les attendus recalculés par un algorithme distinct ; minima et maxima vérifiés sur le domaine admissible.
- [ ] Pas de faisabilité fictive : temps, simultanéité, capacité, budget, stock, places et coûts conditionnels cohérents.
- [ ] Quotients/restes/arrondis corrects, unités explicites, 0/1/pluriel vérifiés.
- [ ] Tous les choix binaires pertinents observés ; aucune égalité si gagnant unique ; diversité des optimisations multiples.

### C. Corrections

- [ ] « Réponse 1 » à « Réponse 5 » (ou R4 en N7), **pas de double correction**.
- [ ] R5 rappelle le besoin et sa provenance (énoncé ou réponse précédente), puis les expressions et la conclusion.
- [ ] Pas d'essais dominés sans nécessité ; justification suffisante du minimum/maximum ; pas de calculs déjà faits intégralement recopiés.
- [ ] Aucun artefact Python/Markdown, aucun accord incorrect, titres distinctifs.
- [ ] Aucun résultat négatif ni tiret « - » à la place du signe moins « − » dans les corrections du chapitre 1 ; montants décimaux à deux décimales (« 12,90 € »), valeurs entières sans « ,00 » (« 15 € ») ; entiers ≥ 1 000 écrits « 19 600 » ; accord au singulier après « 1 » (voir § 11).

### D. Livraison et application

- [ ] Code complet importable ; choix de modèles sans doublons ; anciennes fonctions non concernées inchangées.
- [ ] Chaque nouveau modèle est classé dans une famille de raisonnement de `mathicap_familles.py` (test obligatoire) ; chaque niveau compte au moins 5 familles (voir § 12).
- [ ] Tests et statistiques conservés, avec compte rendu honnête de leur portée.
- [ ] Catalogue réellement **généré depuis le code final** vérifié visuellement.
- [ ] Fichier unique consolidé, instructions pour branche d'essai et sauvegarde.
- [ ] Test de génération, notation, sauvegarde et reprise dans Streamlit effectué **ou déclaré non réalisé**.
- [ ] Aucune modification non demandée de `app.py`, authentification, Supabase ou d'autres chapitres.
- [ ] Chaque champ numérique a une `unite` présente dans `mathicap_unites.py` (ou ajoutée avec un test) ; la saisie passe uniquement par `mathicap_saisie.py` (voir § 11).

**Règle de décision :** s'il manque une case pédagogique ou mathématique critique, **ne pas livrer une banque prétendument validée**. Corriger en interne le lot concerné, relancer les tests, puis présenter un résultat unique. Ne pas demander à l'utilisateur de rechercher lui-même les défauts qu'un contrôle automatique ou une relecture systématique pouvait trouver.

---

## 5. Fiche modèle — à recopier pour chaque exercice nouveau

```text
Chapitre / sous-notion :
ID / titre distinctif :
Niveau visé (N7/N8/N9) :
Compétence(s) évaluée(s) :
P / S / C / D (0–3) :
E0/E1/E2/E3+ par question ; marqueurs B/G/X :
Q1 : résultat noté / dépendances / unité :
Q2 : résultat noté / dépendances / unité :
Q3 : résultat noté / dépendances / unité :
Q4 : résultat noté / dépendances / unité :
Q5 (si N8/N9) : résultat noté / recherche / domaine admissible :
Nouveau défi (obligatoire en N9, conditionnel en N8, uniquement avant Q5) :
Contraintes effectives :
Cas limites mathématiques :
Variantes attendues (A/B, gain/perte, etc.) :
Justification de la solution optimale (méthode indépendante) :
Conformité « <= cinq scénarios » si optimisation :
R1–R5 avec expressions de calcul et renvois, sans répétitions :
Contrôle absence d'indices opératoires dans les questions :
Nombre de tirages testés et graines :
Contrôle indépendant / égalités / diversité :
Non-régression / intégration Streamlit :
Statut : CONÇU / À CORRIGER / TESTÉ PYTHON / TESTÉ STREAMLIT / VALIDÉ UTILISATEUR
```

## 6. Prompt historique court de contre-expertise externe (conservé pour référence)

**V2 :** pour les nouveaux modèles, préférer le protocole détaillé de la section 10 et les deux prompts séparés joints. Ce prompt court ne remplace pas l’audit en deux phases.

> Tu es évaluateur indépendant en mathématiques de 5e. Tu reçois des modèles d'exercices et plusieurs tirages A/B/C. Résous chaque question **avant de lire les corrigés**. Vérifie depuis l'énoncé les attendus, les unités, les divisions à reste, les capacités et les contraintes. Pour chaque Q5, explore toutes les possibilités admissibles et prouve le minimum/maximum. Signale les cas impossibles, les résultats multiples non prévus, les indices d'opération donnés dans les questions, les ambiguïtés, et les corrections inadaptées à la 5e. Classe A = maths/faisabilité, B = ambiguïté, C = manque de justification, D = langue/notation, E = amélioration facultative. Ne modifie ni le niveau ni le code. Fournis un tableau modèle/tirage/question/anomalie/preuve/correction, puis un bilan chiffré. Si un contrôle n'a pas été effectué, dis-le. **N'utilise pas les conclusions d'autres évaluateurs avant d'avoir terminé.**

**Utilisation :** transmettre le **même prompt**, les mêmes lots anonymisés et les mêmes tirages à Claude et Gemini si une contre-expertise est demandée. **Vérifier ensuite les désaccords par calcul**, ne pas considérer un accord entre IA comme une preuve (l'audit du cinéma avait déjà produit un faux positif sur une extension facultative).

---

## 7. Historique de référence et maintien du fichier

- **17 novembre 2026** : référentiels V3/V3.1 puis V3.2, progression P/S/C/D sans seuil arbitraire ; double regard Claude/Gemini, mais vérification mathématique indépendante indispensable.
- **19 novembre 2026** : corrections N8, style pédagogique compact validé ; équilibrage des vrais choix binaires et suppression des égalités non prévues.
- **20 novembre 2026** : décision **V3.1-E pour les futurs exercices**, sous-questions SQ0–SQ3+ et marqueurs B/G/X ; ne pas recalibrer rétroactivement le stock.
- **20–22 novembre 2026** : révision N9, optimisation à scénarios bornés, nécessité de montrer l'origine des besoins en R5, contrôle des calendriers et des coûts, reclassement de P9-M01 et P9-M13 en N8 ; banque de référence 26/24/26.
- **22 novembre 2026** : création du présent guide maître V1.

**Au début d'un prochain chapitre :** ouvrir ce fichier, vérifier l'état de l'application et du référentiel courant, puis appliquer d'abord la section 0 et la checklist de la section 4. **À la fin du chapitre :** ajouter uniquement les leçons réellement nouvelles, avec date et exemple reproductible ; ne pas effacer silencieusement une règle validée.

**Ne pas dépendre uniquement de la mémoire du dialogue.** Conserver ce fichier avec le projet MathiCap et le joindre ou le retrouver lors des travaux futurs ; une mémoire conversationnelle seule peut omettre des détails ou ne pas refléter les dernières versions.


---

## 8. Clôture de la référence et leçons du 1er décembre 2026

### 8.1 Référence figée
- Dépôt `adjedidi71-tech/mon-prof-de-maths`, branche `main`, commit de clôture `9f6d8123288d7bb5c7f93c7ac240614e1c04d4c2`.
- Banque : blob Git `af69779534c74baf2b7a314fc3b178dbd0754a2a` ; application : blob `f49e2c96625b493a572fc5e7a7016fe32419417b`.
- 76 modèles actifs (26/24/26). La distribution est une référence historique et non un quota imposé aux futurs chapitres.
- Audit final : 76 000 générations conformes aux tests exécutés, 354 000 champs contrôlés structurellement, 35 820 comparaisons avant/après sans différence non autorisée ; 90 banques et 90 séries de cinq exercices générées sans répétition sur les trois séries précédentes dans ces essais. Les 14 000 Q5 d’optimisation recalculées lors de l’audit antérieur concernaient 14 modèles. Ces résultats ne prouvent pas le recalcul mathématique intégral des 354 000 champs.
- Tests fonctionnels en production confirmés par l’utilisateur, puis correctif des exercices similaires confirmé (« test ok »). Ne pas relancer une révision du chapitre 1 au seul motif qu’un nouveau référentiel propose une meilleure architecture.

### 8.2 Garde-fous supplémentaires, issus des erreurs effectivement rencontrées

| Cas | Exigence pour l’avenir |
|---|---|
| P8-M10 : Q5 devenue un écart absolu, mais le filtre A/B lisait encore son signe | Conserver une décision interne distincte de l’attendu élève ; tester l’observateur sur les grandeurs recalculées, pas sur un champ dont le sens peut changer. Rechercher tous les consommateurs d’un champ avant modification. |
| P8-M10 : 492 échecs sur 1 000 tentatives et 13 banques N8 sur 30 | Tester le générateur isolé **et** le sélecteur complet. Une seule exception peut bloquer tout un niveau si tous les modèles sont générés avant sélection. |
| P7-M04 : fréquence A/B 37/63 % avant correction | Pour un vrai choix binaire, choisir la branche de façon équiprobable puis construire des paramètres admissibles ; mesurer la branche réellement obtenue, jamais seulement la branche demandée. |
| MC073 / P7-M19 : prix des carnets et sens du choix C | Si la remise est une hypothèse, elle doit être vraie dans tous les tirages. C = maximum de carnets sans dépasser le besoin, puis unités restantes ; Q4 compare B et C uniquement. Une contrainte de politique d’achat n’est pas interchangeable avec une optimisation libre. |
| Formats N7 et repères N9 | Contrôler toutes les sections R1–Rn, l’absence du double bloc et la position du repère sur les exercices réellement produits ; vérifier aussi l’affichage de l’application. |
| Bouton absent sur 45 des 76 modèles | Le sélecteur et les exercices similaires doivent partager le même inventaire ID → niveau → fonction ; tester la totalité de cet inventaire et non seulement quelques modèles connus. |
| Niveaux reclassés, anciens identifiants | Le niveau actif est celui du registre/sélecteur ; pas le préfixe de l’ID, ni une métadonnée historique d’un générateur direct. Pour les nouveaux chapitres, garantir la cohérence du niveau à tous les points de sortie. |

## 9. Architecture standard pour les futurs chapitres (proposition d’implémentation)

### 9.1 Contrat commun
Un registre unique, par chapitre, déclare `id`, `niveau`, `notion`, `competence`, fonction de génération et disponibilité des variantes. Les identifiants sont stables et uniques sur l’ensemble de l’application. Le registre alimente sélection, capacité, diagnostic, export, exercices similaires et inventaire de tests. Un manifeste versionné constitue la photographie de cet inventaire à auditer. Les alias historiques restent distincts des modèles actifs. Ne pas modifier le registre existant sans analyse des sauvegardes.

- Générateur : `generer_modele_x(seed=None)`. Utiliser `random.Random(seed)` local et des paramètres valides par construction. Si un rejet est indispensable, le borner et tester sa limite. Ne pas faire d’appel IA à l’exécution des modèles validés.
- État du problème : paramètres et contraintes, résultats calculés, issue réelle, unités, cas limite. Utiliser entiers (centimes pour l’argent) ou Decimal/Fraction si nécessaire ; définir explicitement la précision, n’arrondir que selon la règle annoncée. Un arrondi approché utilise « ≈ », pas « = ».
- Présentation : produire l’énoncé, les champs et les corrections à partir du même état ; formateur unique `presenter(...)` pour le Markdown et les champs. Pas de chaînes de wrappers successives pour corriger les textes en aval. Titre distinct, bloc Questions, numérotation continue ; correction composée de R1–Rn sans bloc « Réponses attendues ». Le standard nouveau inclut le titre « Réponses détaillées » ; éviter sa duplication par l’interface.
- Contrat JSON compatible avec l’application : `id`, `titre`, `enonce`, `correction`, `champs_reponse`, `reponse_attendue=None`, métadonnées chapitre/notion/niveau à l’intégration. Champ évalué : `id` stable, `question`, `libelle`, `type` (`nombre` ou `choix`), `attendu`, `unite` pour une grandeur ou `options` pour un choix. Le brouillon reste non noté.
- Oracle de test séparé : relire l’énoncé ou une structure de paramètres indépendante ; produire les valeurs R1…Rn sans accéder aux attendus ni copier la fonction de résolution du générateur. Pour les optimisations, énumérer les solutions ou utiliser une preuve indépendante. Documenter les hypothèses, les cas exclus et la tolérance.

### 9.2 Sélection et variantes
Pour les nouveaux modules, préférer sélectionner les identifiants avant de générer leurs exercices. Prioriser les modèles non vus depuis trois séries ; si la capacité est insuffisante, minimiser les répétitions inévitables, sans doublon dans la série. Ne pas promettre zéro répétition si la capacité ne le permet pas. Conserver un comportement reproductible avec les graines.

Une variante reprend le même identifiant de modèle, le niveau et la sous-notion enregistrés, avec des données et un énoncé différents. Le code `exemple_banque.py` démontre le registre unique, le formateur et la génération de variantes (hors production). Il ne remplace pas le code de Streamlit.

Fonctionnement validé à préserver : utilisateur connecté, série enregistrée, toutes les réponses évaluables renseignées puis vérifiées (correctes ou non). Une variante à la fois, bouton sous la dernière variante, 4 variantes maximum pour N1–N6 et 2 pour N7–N9, suffixes 2a/2b, historique consultable, suppression de la dernière variante, sauvegarde dans la clé réservée `__mathicap_similaires_v1` du JSON `reponses`, aucun effet sur le score initial. Les anciennes séries sans métadonnées suffisantes ne doivent pas recevoir de variante improvisée. Toute adaptation aux nouveaux chapitres doit vérifier l’éligibilité au-delà du chapitre 1, et être testée avec authentification, reprise et diagnostic.

## 10. Processus d’audit réutilisable et collaboration IA

### 10.1 Gates de livraison (seuils techniques proposés)
1. **Cadrage** : matrice des notions et modèles, couverture N1–N6 (automatismes et entraînement) et N7–N9 (problèmes), programme et conventions vérifiés. Ne pas imposer quatre/cinq questions à N1–N6.
2. **Conception** : fiche V3.1-E, oracle indépendant, trois tirages contrastés (courant, limite, autre branche/stratégie si applicable). Concevoir la solution avant le texte.
3. **Smoke test** : 30 graines par modèle ; import, schéma, question/champ/correction, reproductibilité, variantes, inventaire, branche de décision. Correction interne immédiate des défauts objectifs, sans sollicitation sur chaque virgule.
4. **Audit externe A/B** : même lot anonymisé et mêmes trois tirages à Claude et Gemini. Phase A indépendante des corrigés, puis B après remise d’A. Lots de 10–16 modèles maximum conseillé, ajustable à la longueur ; aucun lot déclaré complet si des lignes manquent. Ne pas attribuer une note ou un niveau à partir de l’ID.
5. **Arbitrage** : ChatGPT rapproche les résultats par code/tirage/question, déduplique et reproduit les désaccords. Un verdict IA n’est pas une preuve. Classer anomalie bloquante, majeure, mineure ; proposer les changements nécessaires en un PDF consolidé (ancien barré, nouveau souligné vert) avant application des changements pédagogiques. Ne pas réintroduire les propositions refusées. Validation utilisateur groupée.
6. **Audit final** : 1 000 graines par modèle N7–N9 ; test indépendant pour toutes les réponses couvertes par les oracles ; cas limites explicitement construits ; contrôles avant/après des modèles déclarés inchangés. Tester 30 banques et 30 séries par niveau, variantes et correspondance registre. Les fréquences binaires autour de 50/50 sont des indicateurs, pas des preuves d’exactitude. Pour un choix binaire, observer la décision réelle. Rapporter séparément les nombres de champs structurels et recalculés. Arrêt si blocage, anomalie majeure non résolue, couverture manquante ou modification non autorisée ; mineures acceptées seulement avec décision tracée. Les tests qui ne sont pas exécutés restent « non testés ».
7. **Livraison** : un seul lot consolidé, rapport JSON/CSV et catalogue réellement généré ; empreinte du fichier, commit, comparaison avec la base, contrôle du déploiement. Aucun changement de production sans autorisation. Tester Streamlit (PC et smartphone si possible), génération, correction, variante, reprise, score et persistance Supabase ; validation finale utilisateur. Archiver les décisions et mettre à jour le guide uniquement lorsque des leçons nouvelles sont démontrées.

### 10.2 Répartition du travail
ChatGPT : architecture, rédaction, implémentation, tests automatisés, export anonymisé, arbitrage et intégration après accord. Claude et Gemini : contre-expertise indépendante identique, sans partage des conclusions avant remise de chaque phase. L’utilisateur : cadrage pédagogique, validation groupée des changements de sens, test fonctionnel final. Les erreurs mathématiques prouvées doivent être corrigées, les changements pédagogiques ne doivent pas être appliqués sans décision. Ne pas fournir de clés, données d’élèves, identifiants réels de série, table de correspondance ou corrigés en phase A.

**Préparer des lots figés** : inventaire organisateur (code anonyme ↔ ID ↔ graine ↔ hash), documents A énoncés seuls et CSV A ; documents B corrigés et CSV B. Identifiants de lot uniques par chapitre et version. L’organisateur contrôle la couverture des lignes, détecte doublons et écarts, conserve les résultats A originaux sans les réécrire. Un correctif modifiant des paramètres, la solution ou les contraintes exige un nouvel audit ciblé sur ces variantes ; une correction purement linguistique peut être contrôlée par relecture et test ciblés sans répéter toutes les phases externes, à condition de vérifier la non-régression.

### 10.3 Outils du kit
`audit_mathicap.py` : audit hors ligne en ligne de commande ; manifeste JSON des modèles et fonctions ; contrôles de format, graine, variantes distinctes, sélection, registre littéral dans app.py, comparaison à une banque de référence et oracles indépendants facultatifs. `--require-oracles` impose un oracle déclaré et disponible par modèle. L’audit de registre statique n’est pas une preuve d’affichage ou de sauvegarde. Les oracles exemples couvrent trois modèles du chapitre 1 ; créer les autres oracles pour les nouveaux modèles. Se référer à `LISEZ_MOI.md` pour les commandes, les limites et les preuves de test du kit.

### 10.4 Périmètre et décisions restant à prendre
Le chapitre 2 n’est pas sélectionné dans ce document. Le registre unique, les seuils de test, la taille des lots et la nouvelle architecture constituent un standard proposé pour les futurs développements, non une autorisation de refactoriser le chapitre 1. Les nouvelles notions pourront nécessiter d’autres types de champs, règles de précision ou contraintes pédagogiques : les adapter explicitement avant implémentation. Le guide V3.1-E reste descriptif sans pondération ni seuil de classement officiel.

---

## 11. Conventions de saisie, d'unités et d'écriture des nombres (2 décembre 2026)

Décisions de l'utilisateur après les tests Streamlit du chapitre 1 (lots 4 et 4 bis). Elles s'appliquent dès la création des prochains chapitres.

### 11.1 Saisie des réponses numériques
- **Une seule règle** : `mathicap_saisie.py` (`analyser_saisie`, `statuts_champs`, `saisies_invalides`). Exercices principaux, exercices similaires et premier résultat du diagnostic l'utilisent ; aucune autre conversion d'une saisie en nombre n'est admise.
- Acceptés : espaces (ordinaires, insécables, fines) entre groupes de trois chiffres (« 1 000 ») ; virgule décimale (« 12,9 », « 7,160 ») ; point décimal non ambigu (« 12.5 », « 20.8 », « 0.125 ») ; signe moins en tête (« −4 »), conservé pour les futurs chapitres ; unité attendue facultative (« 12,90 € », « 4coffre »).
- **Saisie invalide** (format illisible, écriture **ambiguë** comme « 1.000 » ou « 7.160 » — point suivi d'exactement trois chiffres —, ou unité non conforme) : la vérification est bloquée avec un message court par champ, identique pour l'exercice principal et l'exercice similaire : « Rien n'a été compté », puis « Écris seulement un nombre, ou laisse la case vide. » (variantes courtes pour l'unité et l'écriture ambiguë, dans `message_saisie_invalide`). Une case vide reste « Réponse manquante ». Elle n'est ni juste ni fausse, n'entre ni dans le score ni dans le premier résultat autonome du diagnostic ; l'élève corrige.
- Comparaison numérique à 10⁻⁶ près. Les bilans historiques ne sont jamais recalculés (relecture avec la règle de l'époque).

### 11.2 Unités
- Dictionnaire commun `mathicap_unites.py` : pour chaque unité, singulier, pluriel et synonymes admis (« cristal / cristaux », « € / euro / euros », « min / minute / minutes », « L / litre / litres »). Majuscules, accents et ligatures sont ignorés (« pieces », « noeuds »).
- Aucune forme fabriquée automatiquement : « cristau », « cristals », « crista » sont refusés. Une unité absente du dictionnaire n'admet que sa forme exacte : **ajouter toute nouvelle unité au dictionnaire, avec un test**, dès la création du modèle.
- Chaque champ numérique déclare son `unite` ; une unité incorrecte déclenche un message (« Unité attendue : « … ». Ou écris seulement le nombre. ») sans sanction pédagogique.

### 11.3 Écriture des nombres dans les textes
- Fonction commune `mathicap_format.py` (`nombre_fr`, `montant_fr`) utilisée **à la source**, dans les f-strings des générateurs (énoncés, libellés, corrections) — jamais par remplacement automatique dans un texte déjà généré.
- Entiers ≥ 1 000 avec espace insécable (« 19 600 g ») ; virgule décimale ; montants décimaux à deux décimales (« 12,90 € ») ; signe « − ».
- **Valeurs entières sans « ,00 »** (décision d'Amor du 2/12/2026) : « 15 € », « 3 kg », « 1 litre », même dans un calcul où figure un prix avec centimes (« 25 × 0,60 = 15 € » ; « 8 × 2 + 4 × 0,80 = 19,20 kg »). Une valeur non entière garde deux décimales (« 0,60 € », « 43,80 € », jamais « 43,8 € »). `montant_fr` applique les deux règles.
- Chapitre 1 seulement : plusieurs couches internes relisent encore « 3,00 kg » dans les énoncés ; les « ,00 » y sont retirés par une passe d'affichage finale (`mathicap_format.sans_zeros_inutiles`), appliquée à la sortie de chaque générateur. Les nouveaux chapitres écrivent directement `montant_fr(valeur)` à la source.
- **Accord après « 1 »** : « 1 fanion », « 1 énigme difficile », « 1 nouvelle photographie sera ajoutée ». Écrire l'accord dans le générateur quand une quantité peut valoir 1 ; la passe commune `mathicap_accord.accorder_un` (couples singulier/pluriel de `mathicap_unites` et adjectifs usuels) sert de filet de sécurité pour le chapitre 1. Noms invariables (colis, fois, châssis) inchangés. Tout nouveau nom compté s'ajoute au dictionnaire, avec un test.
- Ne pas appliquer aux années, dates, identifiants et numéros de modèles ; une échelle s'écrit « 1:25 000 ».
- Si un texte est relu par une couche ultérieure (expression régulière), cette lecture doit accepter « 1 190 » (`\d{1,3}(?:\u00a0\d{3})+`).
- La valeur interne et la réponse attendue ne changent jamais : contrôler, à graine égale, que seul l'espacement des milliers diffère.

### 11.4 Résultats négatifs au chapitre 1
- Aucune réponse attendue négative (P9-M12 : tirages à bénéfice strictement négatif régénérés, 0 € admis).
- Dans les corrections, pas de résultat ni de différence intermédiaire négatifs : comparer d'abord, puis soustraire le plus petit du plus grand (« 17 − 12,90 = 4,10 €. Il manque 4,10 €. »). Rédaction justifiée, jamais une valeur absolue appliquée mécaniquement.

## 12. Familles de raisonnement et variété des séries (lot C, 2 décembre 2026)

Décision d'Amor : dans une série de 5 exercices, **au plus 2 exercices d'une même famille**, donc au moins 3 familles, lorsque cela est possible sans compromettre l'historique des tirages.

### 12.1 Les 9 familles (`mathicap_familles.py`)
Chaque modèle reçoit une seule famille : celle du raisonnement qui fait sa difficulté principale (souvent la dernière question). Le classement est indépendant des catégories du diagnostic (Q, B, C, D, L, R).

| Code | Famille | Définition | Modèles (ch. 1) |
|---|---|---|---|
| F1 | Bilan d'une quantité | Ajouts et retraits successifs, puis ce qui reste ou ce qui manque, sans choix d'offre ni groupement décisif. | 11 |
| F2 | Budget et bénéfice | Recettes moins dépenses (argent réel), comparées à un objectif, à une réserve, ou partagées. | 7 |
| F3 | Comparaison d'offres | Coût de deux ou trois offres exclusives (tarifs, ou lots et véhicules entiers arrondis au supérieur), choix et écart, sans mélange. | 18 |
| F4 | Contenants entiers | Division euclidienne pour une seule offre : contenants entiers, arrondi au supérieur, quotient et reste. | 14 |
| F5 | Temps, distances et rythmes | Durées avec pauses, distances, échelles, consommation ou production à un rythme. | 13 |
| F6 | Ressource limitante | Plusieurs ressources pour un même objet : celle qui limite, puis ce qui manque. | 7 |
| F7 | Optimisation combinée | Mélange de deux offres ou plusieurs contraintes simultanées : coût minimal ou meilleur score. | 12 |
| F8 | Rencontres et séries | Rencontres « chacun contre chacun » réparties en séries sur plusieurs terrains. | 3 |
| F9 | Multiples et diviseurs | Multiple ou diviseur commun (départs simultanés, rangées, partages sans reste, dalles entières), trouvé par des listes courtes, sans les mots PGCD et PPCM. | 4 |

Règle de rattachement : une démarche « arrondir au lot supérieur, puis comparer A et B » relève toujours de F3 (jamais de F4), pour que le plafond limite réellement sa répétition. Une offre unique en contenants entiers relève de F4 ; le mélange autorisé des offres relève de F7.

**N9 du chapitre 1 (plan validé par Amor le 25/12/2026).** La question 5 comparait ou mélangeait des offres dans 23 modèles sur 26. Six doublons ne sont plus tirés (P9-M10, M11, M16, M20, M23, M24 ; toujours comptés ci-dessus et utilisables par les anciennes séries), P9-M04 et P9-M05 ont une question 5 sans mélange, et 13 modèles s'ajoutent (P9-M26 à M38, `banque_n9_varies.py`). Le N9 compte 33 modèles : au moins 4 par famille, pour que les exercices ciblés gardent le même raisonnement, sauf F8 (1 modèle) et F4 (aucun). Pour un nouveau chapitre, classer aussi les modèles d'après leur question 5.

### 12.2 Sélection
- Le sélecteur trie les modèles du moins récent au plus récent (historique de l'élève), puis passe un modèle dont la famille compte déjà 2 exercices ; ce modèle garde sa priorité pour la série suivante.
- L'historique prime : un modèle non récent écarté par le plafond passe avant un modèle vu dans les trois dernières séries. Le plafond peut alors être dépassé (simulation de 30 000 séries par niveau : 0 cas en N7, 23 en N8, 5 en N9 ; toujours au moins 3 familles).
- Sans historique : ordre aléatoire complet, plafond toujours respecté. Pour une grande série (plus de 2 exercices par famille impossibles à éviter), les modèles écartés complètent la série.

### 12.3 Pour un nouveau chapitre
- Classer chaque modèle à sa création, en justifiant la famille par le raisonnement de sa question la plus difficile ; signaler les cas limites.
- Prévoir au moins 5 familles par niveau et aucune famille au-delà d'environ 40 % des modèles du niveau.
- Simuler des séries avec historique avant livraison : plafond, nombre de familles, absence de répétition sur trois séries, fréquence par modèle.


## 13. Référentiel N1 à N9 (validé par Amor le 2 décembre 2026)

Document de référence : « Référentiel N1 à N9 — Chapitre 1 Opérations » (Claude Docs du projet). Il s'applique au chapitre 1, puis sert de modèle aux chapitres suivants.

### 13.1 Rôle des niveaux et nombre de questions
| Niveaux | Rôle | Questions par exercice |
| --- | --- | --- |
| N1 à N3 (« Mes automatismes ») | Calcul pur, sans énoncé rédigé | 4 |
| N4 et N5 (« Je m'entraîne ») | Calculs composés | 4 |
| N6 (« Je m'entraîne ») | Problèmes simples : chaque question dit quoi calculer, toutes les données sont écrites, ni choix de méthode ni comparaison d'offres | 4 |
| N7 | Problèmes à raisonnement (banque) | 4 |
| N8 et N9 | Problèmes à raisonnement (banque) | 5 |

### 13.2 Règles de N1 à N6
- Une question = une case, sans sous-question. Exception : en division euclidienne, deux cases jumelles côte à côte (quotient, reste) forment une seule question, juste seulement si les deux sont justes ; une case vide la rend non réussie ; une saisie illisible bloque la vérification ; le diagnostic porte sur la division entière.
- Cases jumelles (décisions d'Amor du 3/12/2026), en calcul comme dans les problèmes N6 : correction sous la forme « 141 ÷ 8 : quotient 17, reste 5. Vérification : 141 = 8 × 17 + 5, et 5 < 8. » ; dans un problème, les 2 cases sont sur une même ligne, libellé au-dessus, sous « Question n » ; une courte note rappelle qu'elles comptent pour une seule réponse ; « Vérifier mes réponses » donne une ligne par question et nomme la case fausse ; le reste n'est jamais nul.
- Problèmes N6 : toute réponse a au plus 2 décimales ; une question qui suppose une situation nouvelle la nomme (« pour avoir 14 billes dans chaque lot ») ; une question sur la situation de départ ne suit pas une question hypothétique (piège relevé par Amor le 3/12) ; deux questions d'un même problème n'ont pas la même réponse par construction.
- Les 4 questions portent sur la même partie. De N1 à N5, elles sont indépendantes et réparties entre les opérations du niveau : chaque exercice contient tous ses types d'opérations (3 ou 4 ; l'un revient une 2e fois s'il n'y en a que 3), dans un ordre tiré au hasard. En N6, les questions suivent un raisonnement. La difficulté monte d'un niveau à l'autre, pas d'une question à l'autre (précision d'Amor du 5/12/2026).
- N1 par compétence (décisions d'Amor du 7/12/2026, remplace le mélange ci-dessus pour le N1) : un exercice = une seule compétence, pour suivre la maîtrise de chaque opération. 10 compétences (`banque_n1_competences.py`) : addition, soustraction, multiplication de décimaux, × et ÷ par 10, 100, 1 000, division avec des décimaux, division euclidienne, divisibilité, multiples, diviseurs, priorités. Au plus 2 opérations du même type par question ; exception Priorités : 2 opérations différentes, jamais 3. Pas de Distributivité en N1. Entiers < 100, décimaux à 1 chiffre après la virgule. Chaque question porte une étiquette `competence` ; chaque correction rappelle la méthode en une phrase.
- N2 par compétence (décision d'Amor du 16/12/2026, objectifs N1-N5 validés le même jour) : comme en N1, un exercice = une seule compétence, avec plus de difficulté (un piège par modèle). 11 compétences (`banque_n2_competences.py`) : les 10 du N1 et la Distributivité (calcul astucieux). Nombres de l'énoncé < 1 000, décimaux à 2 chiffres ; au plus 2 opérations du même type ; Priorités : 2 opérations avec une parenthèse ou une division d'abord. Chaque correction rappelle la méthode. De N3 à N5, la règle du mélange par partie (5/12) reste valable. Référence : `docs/referentiel/pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md`.
- Au moins 3 gabarits par case (partie × niveau), chacun avec un identifiant (`N4-PRI-G2`, `N6-PRI-P1`…).
- Réponses numériques uniquement, saisies par `mathicap_saisie.py` ; conventions du § 11.
- Code : `banque_n1_n6.py`. Une partie migrée y est déclarée dans `GENERATEURS_PAR_PARTIE` ; `generer_exercice()` d'app.py l'appelle d'abord. Les exercices de calcul ont des champs `calcul_1` à `calcul_4` : l'appli affiche chaque calcul à côté de sa case.

### 13.3 Avancement
- Lot 1 (2/12/2026) : partie Priorités opératoires, N1 à N6 (18 gabarits). Audit : `docs/production/audits/lot1_n1n6_20261202/`.
- Lot 2 (2/12/2026) : Décimaux et Division par un décimal, N1 à N6 (37 gabarits) ; Priorités N1 sans quatre nombres identiques. Les décimaux sont tirés en centièmes entiers (aucun arrondi flottant). Plus aucun exercice N1-N6 n'utilise la case unique `number_input` : toutes les réponses passent par `mathicap_saisie.py`. Audit : `docs/production/audits/lot2_n1n6_20261202/`.
- Lot 3 (3/12/2026) : Division euclidienne, multiples et diviseurs, et Distributivité simple, N1 à N6 (32 gabarits et 6 problèmes). Division euclidienne : deux cases jumelles (quotient, reste) pour une seule question, juste seulement si les deux sont justes ; correction case par case ; le diagnostic compte la division. Distributivité avec des nombres seulement (manuel de référence). Diviseur commun et multiple commun : court rappel dans le cours, petits nombres au QCM, plus grands en N5 (décision d'Amor du 3/12). Les questions « combien de diviseurs », « oui/non » et de vocabulaire (« 36 est un multiple de 6 ») vont au QCM. Audit : `docs/production/audits/lot3_n1n6_20261203/`.
- Lot 4 (3/12/2026) : problèmes simples N6 des 5 parties. Priorités, Décimaux et Division par un décimal avaient déjà leurs 3 problèmes conformes au référentiel. Ajout de 4 problèmes pour les thèmes du référentiel qui manquaient : nombre de cars (arrondi au-dessus) et départs qui se répètent (multiple commun) en Division euclidienne ; l'erreur de Lila (oubli de la distributivité) et remise par article avec budget restant en Distributivité. Chaque partie a donc 3 à 5 problèmes N6, tirés au hasard. Chaque question dit quoi calculer (pas de choix de méthode). Dans les problèmes de division (melons, équipes, billes, cars), le quotient et le reste forment une seule question en cases jumelles, comme en N1-N5 (décision d'Amor du 3/12). Audit : `docs/production/audits/lot4_n6_20261203/`.
- Lot 5 (4/12/2026) : audit complet des 5 parties, N1 à N6. Relance des audits par gabarit des lots 1, 2 et 4 (oracle sur le texte affiché, 1 000 tirages par gabarit), puis 1 000 exercices complets par partie et par niveau contrôlés comme l'élève les voit (4 questions, réponses positives, au plus 2 décimales, unités connues, cases jumelles, reste non nul, écriture française, pas de calcul en double, tous les modèles tirés). Résultat : 0 anomalie. Audit : `docs/production/audits/lot5_n1n6_20261204/`.

- N1 par compétence (7/12/2026) : 10 compétences, 34 gabarits, étiquette par question, séries sans compétence en double, explications courtes dans les corrections, encadré « Multiplier ou diviser par 10, 100 ou 1 000 » dans le cours. Les anciens gabarits N1 ne sont plus tirés en N1. Audit : `docs/production/audits/n1_competences_20261207/`.

- N2 par compétence (16/12/2026) : 11 compétences, 41 modèles (25 nouveaux, 16 repris de l'ancien N2 et du N3), étiquette par question, séries sans compétence en double. Reclassement : « a + b × c − d » passe de N2 à N3 (`N3-PRI-G6`) ; le chiffre manquant pour 3 ou 9 quitte le N3 (`N3-EUC-G2`, `N3-EUC-G4`) pour la compétence N2-DVB. Les anciens dictionnaires N2 ne sont plus tirés. Audit : `docs/production/audits/n2_competences_20261216/`.

- Lot N3 (17/12/2026, plan validé par Amor) : Division euclidienne N3 remplacée (`banque_n3_euclidienne.py`, 5 modèles) : division par 11 à 40 (dividende à 3 chiffres), chiffre manquant pour deux critères à la fois (2 et 9, 4 et 9, 5 et 9, 3 et 4), toujours une seule réponse et jamais 0 ; 2 et 3 (et 3 et 5) écartés car une seule réponse y donne toujours 4 (ou 5), multiples de 26 à 50 par la division euclidienne. Règle du cours rappelée dans chaque correction. Tirage à tour de rôle étendu de N3 à N5 (sac de l'élève). Audit : `docs/production/audits/n3_lot_20261217/`.
- Lot N4 (17/12/2026, plan validé par Amor) : N4 nettement plus difficile (`banque_n4.py`). Parties de calcul : 2 questions « Calcule » + 2 d'un autre style (calcul à trou, erreur à corriger, comparer), au moins 3 opérations dans les styles A et B ; consigne « Calcule, complète ou réponds : ». Division par un décimal à 3 et 4 opérations ; Distributivité variée (développer, décomposer 98/99/101/102, regrouper, « sachant que »). Division euclidienne : raisonner à l'envers (diviseur, plus grand reste, reste imposé, trois critères, nombre à 4 chiffres). N1 à N3 inchangés. Audit : `docs/production/audits/n4_lot_20261217/`.
- Questions à trou (décision d'Amor du 17/12/2026) : une par exercice de calcul (`banque_trous.py`), 1 opération en N1, 2 en N2, programme de calcul de 3 étapes en N3 et de 4 étapes en N4 (manuel Nathan, ex. 90) ; pas de trou en Division euclidienne ni en Priorités N1. Hors trou : 3 ou 4 opérations par question en N4, 5 ou 6 en N5. N4 : 2 calculs + 1 programme de calcul + 1 question « erreur » ou « comparer ». Audit : `docs/production/audits/trous_20261217/`.
- Ajouts du 18/12/2026 (choix d'Amor) : en N3-N4, le trou prend 3 formes à tour de rôle (programme de calcul, « X pense à un nombre », égalité à trou). N4, modèles du manuel : diviseur commun et multiple commun (sans les mots PGCD et PPCM), frise et reste, quotient donné (612 ÷ 34 = 18), phrase à traduire, enchaînement d'opérations ; « trois critères » avec 4 bornes.
- Lot N5 (18/12/2026, plan validé par Amor) : `banque_n5.py`. Parties de calcul : 2 calculs + 1 trou à 5 opérations (3 formes à tour de rôle) + 1 question « erreur » ou « comparer » ; 5 ou 6 opérations hors trou ; crochets dans au moins une question par exercice (Décimaux, Division par un décimal, Priorités) ; corrections une opération à la fois. Distributivité : N5-DIS-G1 à G3 retirés (écart E5), ajout de développer deux produits, factoriser (somme 10 ou 100), décomposer 9,9/10,1/0,99. Division euclidienne : diviseur commun (40 à 200), divisible par trois nombres dont deux ont un diviseur commun (5 bornes, dont « compris entre »), reste imposé par deux diviseurs. N4 : « trois critères » avec deux nombres liés une fois sur deux. Audit : `docs/production/audits/n5_lot_20261218/`.
- Relecture externe N1-N6 (19/12/2026, ChatGPT et Gemini, phases A et B, 460 questions de 23 séries tirées par l'appli, dossier dans les fichiers du projet `relecture_n1_n6/`) : 0 réponse fausse. Corrections validées par Amor : en N6, un tirage où deux questions d'un même problème ont la même réponse est refait (16 problèmes sur 25 étaient concernés, jusqu'à 15,7 % des tirages ; la partie Priorités N6 passe aussi par `_exercice_probleme`) ; problème du vélo : « en heures » dans les questions de temps ; frise N4 : « le 1er du motif » ; questions « erreur à corriger » N4-N5 : la correction montre aussi le calcul de l'élève fictif (« Son calcul : … »), pour que le diagnostic soit vérifiable. Test : `test_relecture_externe_20261219.py`.

Modèles en place à la fin du lot 5 (97 au total) :

| Partie | N1 | N2 | N3 | N4 | N5 | N6 |
| --- | --- | --- | --- | --- | --- | --- |
| Priorités | 3 | 3 | 3 | 3 | 3 | 3 |
| Décimaux | 3 | 4 | 3 | 3 | 3 | 3 |
| Division par un décimal | 3 | 3 | 3 | 3 | 3 | 3 |
| Division euclidienne | 3 | 4 | 3 | 3 | 4 | 5 |
| Distributivité | 3 | 3 | 3 | 3 | 3 | 5 |
| **Total** | **15** | **17** | **15** | **15** | **16** | **19** |

- Correctif du 5/12/2026 (test d'Amor) : Distributivité N4 « à l'aide du résultat donné ». La case ne prenait que le résultat final, qui se calcule sans la méthode. L'élève complète maintenant le calcul : « Sachant que 28 × 11 = 308, alors 28 × 10 = 308 − … » (réponse 28). La correction garde le calcul complet. N1 à N3 restent tels quels (décision d'Amor).
- Suite prévue par la feuille de route : pondération du diagnostic (formule à valider par Amor), rééquilibrage N9, chapitre 2.
