# Lot 4 — Saisie des réponses (A) et corrections pédagogiques (B)

Date : 2 décembre 2026. Branche `claude/project-thread-ik8gmh` (PR #2, non fusionnée).
Origine : tests Streamlit de l'utilisateur (4 séries N7, N8 et N9) et contre-expertise.
Validation de l'utilisateur : lots A et B le 2/12/2026 ; lot C (familles de raisonnement) traité à part.

## Vérification des séries de l'utilisateur

| Niveau | Exercices | Réponses recalculées | Erreurs de calcul | Modèles répétés |
|---|---|---|---|---|
| N9 | 20 (20 modèles différents) | 100 | 0 | 0 |
| N8 | 20 (20 modèles différents) | 100 | 0 | 0 |
| N7 | 20 (20 modèles différents) | 80 | 0 | 0 |

## A. Saisie des réponses

- `mathicap_saisie.py` : seule règle de lecture (`lire_nombre`, `statuts_champs`,
  `saisies_invalides`, `bilan_champs`). Plus aucune conversion `replace(",", ".")`
  dans `app.py`, `mathicap_diagnostic.py` ou `mathicap_tableau_bilan.py`.
- Acceptés : « 1 000 » (espace ordinaire, insécable ou fine), « 12,9 », « 12.90 »,
  l'unité du champ (`unite`) et ses formes usuelles (« 12,90 € », « 12 euros »,
  « 7 minutes » pour « min », « 3 cristal » pour « cristaux », « 5 m2 »), et les
  nombres négatifs (« -4 », « −4,5 ») pour les futurs chapitres.
- Saisie illisible (« d », « 12 km » au lieu d'euros, « 12 5 ») : la vérification
  est bloquée avec un message par champ. Rien n'est compté, ni sauvegardé comme
  bilan, ni envoyé au premier résultat du diagnostic ; l'élève corrige.
- Exercices principaux, exercices similaires et diagnostic utilisent la même
  fonction ; égalité à 10⁻⁶ partout (avant : égalité stricte pour le principal).
- Bilans historiques non recalculés : le tableau relit chaque événement avec la
  règle actuelle et, si elle ne retrouve pas le score enregistré, avec la règle
  antérieure (`bilan_champs_historique`). Le score officiel reste celui enregistré.
- Affichage : espace insécable avant « ? ! ; : » dans l'énoncé (texte stocké inchangé).

## B. Corrections pédagogiques (rédaction seule)

| Modèle | Correction |
|---|---|
| P7-M15 | Q4 : « …répéter entièrement cette scène supplémentaire… » (ambiguïté avec la dernière scène de 22 min) |
| P9-M09 | Plus de « offre gratuitement 0 châssis » ; « Des châssis supplémentaires… », correction sans « + 0 » |
| P8-M05 | Q4 et Q5 sans résultat négatif (somme à garder comparée à l'argent disponible) ; montants décimaux à deux décimales |
| P8-M07 | Q5 : comparaison avec n − 1 puis n robinets au lieu d'une division euclidienne sur un décimal |
| P8-M22 | « L'échelle de la carte reste la même. » ; « 25 000 » |
| P8-M26 | Consigne commune à tous les modèles |
| P7-M01, P7-M06, P8-M02 | Signe moins « − » au lieu du tiret |
| P7-M17, P9-M05, P9-M06 | Résultats négatifs retirés des corrections (on soustrait la plus petite somme de la plus grande) |
| Modèles N9 à lots A/B | « 1 B : 1 × 15 = 15, au moins 13 → 0 A » au lieu de « (13 − 1 × 15) ÷ 7 » |

Les défis dont la stratégie optimale reste identique sont conservés.

## Non-régression

- Comparaison avec la banque du lot 3 (même graine, même tirage) : 11 400 exercices
  (150 banques complètes par niveau). Champs, libellés, unités, options et
  réponses attendues : **0 différence**. Textes modifiés uniquement dans les modèles
  ci-dessus.
- Tests : `python -m unittest discover -p "test_*.py"` → **40 tests OK** (23 anciens + 17 du lot 4),
  dont une comparaison sur les 76 modèles × 6 banques × 4 jeux de saisies :
  même statut, même score et même blocage pour l'exercice principal, l'exercice
  similaire et le diagnostic.
- Audit rapide du kit V2 (30 tirages, 3 séries) : 2280/2280 conformes, 0 modèle en erreur.
- Audit renforcé du kit V2 (300 tirages, 30 séries) : 22 800/22 800 conformes,
  106 200 champs contrôlés, 3 900 réponses recalculées par les oracles, 0 modèle en erreur.

## P9-M12 : bénéfice actuel négatif (décision de l'utilisateur, option A)

Constat : la réponse attendue de Q2 « Bénéfice actuel » était strictement négative
dans ≈ 3,4 % des tirages (34 sur 1 000), par exemple « −17 € ».

Décision du 2/12/2026 : rejeter uniquement les tirages strictement négatifs et
régénérer un tirage complet. Mise en œuvre : `_n9_v2_reviser` lève
« bénéfice actuel négatif » et `_n9_v2_wrap` relance le tirage (80 essais au plus,
graine déterministe). Le bénéfice nul reste admis (correction « 65 − 0 = 65 € »).

Vérifications :
- 5 000 graines de P9-M12 : 4 807 tirages déjà conformes **identiques** (énoncé,
  correction, champs) ; 193 tirages négatifs régénérés ; 5 tirages à 0 € conservés ;
  aucun bénéfice négatif ; Q5 toujours ≤ places libres ; même graine, même tirage.
- 7 600 exercices tirés par le sélecteur (100 banques par niveau) comparés au
  commit précédent : seules 2 occurrences de P9-M12 diffèrent, toutes deux négatives.

## Lot 4 bis — retours du test Streamlit (décision de l'utilisateur, 2/12/2026)

Test de l'utilisateur : « d » bloqué avec le bon message ; « 20.8 kg », « 84€ »,
« 4coffre », « 1,9000 » acceptés. Trois corrections validées :

1. **Saisies ambiguës** : un point suivi d'exactement trois chiffres (« 1.000 »,
   « 7.160 ») est refusé comme ambigu (mille ou décimal ?), sans être compté,
   avec le message « pour mille, écris 1 000 ; pour un nombre décimal, utilise la
   virgule ». « 12.5 », « 0.125 », « 7,160 » restent acceptés.
2. **Unités** : dictionnaire commun `mathicap_unites.py` (singulier, pluriel,
   synonymes) ; unité facultative ; plus aucune forme fabriquée (« cristau »,
   « cristals », « crista » refusés) ; message « l'unité attendue est … » sans
   sanction. Les 82 unités de la banque y figurent (test). P8-M03 Q4 reçoit
   l'unité « pièces » qui lui manquait (réponse attendue inchangée).
3. **Nombres ≥ 1 000** : fonction commune `mathicap_format.py` (`nombre_fr`,
   `montant_fr`) utilisée à la source dans les générateurs (13 modèles :
   P7-M12, P7-M19 à P7-M23, P8-M09, P8-M20, P9-M03, P9-M07, P9-M17, P9-M25 et les
   en-têtes N9). Une lecture par expression régulière de P8-M09 accepte
   désormais « 1 190 ».

Contrôles : 19 000 exercices tirés par le sélecteur (250 banques par niveau)
comparés au commit précédent à graine égale : champs et réponses identiques,
textes identiques à l'espacement des milliers près, plus aucun entier de quatre
chiffres sans espace. Tests : 53/53 (dont 13 du lot 4 bis). Audit renforcé du kit
V2 : 22 800/22 800 conformes. Guide maître V2 : nouveau § 11 et deux cases de
checklist.

## Lot 4 ter — euros entiers et accord après « 1 » (2/12/2026)

Test Streamlit des lots A, B et 4 bis validé par l'utilisateur. Deux retours traités :

1. **Valeurs entières sans « ,00 »** (décision de l'utilisateur) : « 15 € » et non
   « 15,00 € », même dans un calcul avec un prix à centimes ; une valeur non entière
   garde deux décimales. Modèles concernés : P7-M04 (« 1 € par photo », « 16 × 1 = 16 € »),
   P8-M05, P8-M07 (« 1 litre »), P9-M07 (« 3 kg », « 2 kg »). P8-M01 écrit désormais
   « 43,80 € par club » (au lieu de « 43,8 € »). Les relectures internes du chapitre 1
   lisant encore « 3,00 kg », les « ,00 » sont retirés par une passe d'affichage
   finale (`mathicap_format.sans_zeros_inutiles`) ; trois montants affichés avec un
   point décimal dans des branches de réécriture passent par `montant_fr`.
2. **Accord au singulier après « 1 »** : 30 tournures fautives sur 21 modèles
   repérés sur 1 500 tirages complets (« 1 fanions », « 1 énigmes difficiles »,
   « 1 moteurs manquants », « 1 nouvelles photographies seront ajoutées »…).
   Passe commune `mathicap_accord.accorder_un`, appliquée à la sortie de chaque
   générateur et du sélecteur : exercice principal et exercice similaire reçoivent
   le même texte. Noms invariables (colis, fois, châssis) inchangés.

Contrôles : 9 120 exercices (120 banques complètes) comparés au commit précédent à
graine égale : champs, unités, options et réponses attendues identiques ; seuls
les textes ci-dessus changent. Tests : 60/60 (dont 7 du lot 4 ter). Audit renforcé du kit V2 : 22 800/22 800 conformes,
0 modèle en erreur. Guide maître V2 :
§ 11.3 complété et case de checklist mise à jour.

## Limites

Les contrôles structurels et les recalculs ne prouvent pas l'exactitude de tous
les calculs des 76 modèles. Le comportement Streamlit (message de saisie
illisible, enregistrement Supabase) n'a pas été exécuté par Claude : il est à
vérifier lors du test fonctionnel de l'utilisateur.
