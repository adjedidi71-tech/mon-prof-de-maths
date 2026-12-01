# MathiCap — Rapport des lots 1 et 2 (1er décembre 2026)

Branche `claude/project-thread-ik8gmh`, PR #2. Référence de départ : `main` à `b145ff9` (= `9f6d812` + documents de passation).
`banque_priorites.py` n'est pas modifié : blob `af69779534c74baf2b7a314fc3b178dbd0754a2a`, SHA-256 `af1647d51623c4868fa435d7627149eea5b1a49840eaf941ef8b490c8f1bf740`.

## Lot 1 — Maintenance

| Contrôle | Résultat |
|---|---|
| `py_compile` des modules et tests | OK |
| `unittest` (9 tests) | 9/9 OK ; avant : 55 sous-tests en échec sur P8-M10 (assertion périmée) |
| Audit rapide V2 (30 tirages, 3 séries, `--app`) | 2 280/2 280 conformes ; 390 réponses recalculées (3 modèles) ; 9 banques, 9 séries, 0 répétition évitable ; registre 76/76 |

## Lot 2 — Corrections fonctionnelles

### Constats reproduits avant correction

1. **Annotations de compétences : 0 modèle sur 76 annoté en pratique.** Les 31 entrées de `CODES_PAR_MODELE` décrivent les schémas de champs antérieurs à l'audit final (nombre de questions, identifiants, champs `texte_libre`, libellés). Aucun exercice produit par la banque actuelle ne les satisfait : `competences_par_question` renvoyait `{}` pour les 76 modèles, donc aucun type de tâche dans le bilan.
2. **Historique des reclassés.** `_mathicap_id_modele_priorites` filtrait par préfixe : P9-M01/M13 étaient ignorés dans l'historique N8, P8-M03/M05/M06 dans l'historique N9. Toujours vus comme « inédits », ils étaient prioritaires à chaque série. Simulation de 10 séries de 5 exercices : avec l'ancienne règle, P9-M13 apparaît 8 fois, P9-M01 7 fois, P8-M05 8 fois, P8-M03 et P8-M06 6 fois ; avec la correction, 2 à 3 fois.

### Modifications

- `mathicap_competences.py` : nouveau registre `ANNOTATIONS_BANQUE_20261201` (76 modèles, un type de tâche par question, schéma exact et libellés observés sur 1 500 tirages par modèle). Le registre historique reste consulté en premier, sans changement, pour les séries enregistrées avec les anciens énoncés. Toute divergence de schéma ou de libellé donne toujours `{}` : aucune annotation n'est inventée.
- `mathicap_historique.py` (nouveau, sans Streamlit) : `id_modele_pour_niveau` rattache chaque ID à son niveau réel, reclassements compris ; alias historiques « P7-01 »… conservés.
- `app.py` : `_mathicap_id_modele_priorites` délègue à cette fonction (+1 import). Aucune autre ligne de `app.py` modifiée.
- `mathicap_adaptatif.py` : commentaire mis à jour uniquement.
- `test_competences_historique.py` : 9 tests (couverture 76/76 sur 3 × 40 banques complètes, passage par `questions_pedagogiques`, cohérence du registre, non-régression des annotations historiques, refus des schémas inconnus, niveau réel des 76 IDs, alias, absence de répétition évitable des reclassés).

### Tests du lot 2

| Contrôle | Résultat |
|---|---|
| `unittest` (18 tests) | 18/18 OK |
| Audit renforcé V2 : `--draws 1000 --series 30 --app --baseline` (banque de `main`) | **76 000/76 000** tirages conformes ; 354 000 champs contrôlés structurellement ; 2 280 comparaisons exactes avec la banque de référence ; 760 variantes ; 90 banques et 90 séries, 0 répétition évitable ; registre `_MC_SIM_MODELES` 76/76 ; statut `CONTROLES_EXECUTES_OK` |
| Choix binaires (1 000 tirages) | P7-M04 503 A / 497 B ; P7-M19 503 B / 497 C ; P8-M10 492 A / 508 B ; aucune égalité |
| Recalculs indépendants par oracle | 13 000 réponses, **3 modèles seulement** (P7-M04, P7-M19, P8-M10) ; plus 3 × 100 tirages dans `unittest` (P7-M08, P8-M10, P9-M02) |

**Portée.** Les 354 000 champs sont un contrôle de structure, pas un recalcul mathématique. 73 modèles n'ont pas d'oracle indépendant. Aucun test Streamlit ni Supabase n'a été exécuté : le bilan par compétences et la sélection avec historique réel restent à tester avec un compte de test (création de trois séries N8 et N9, puis consultation du bilan).

### Annotations existantes (31 modèles historiques)

Elles ne s'appliquent qu'aux anciens schémas et sont conservées telles quelles pour ne pas modifier le bilan des séries déjà enregistrées. Points relevés, **non modifiés** :
- P7-M09 (ancien schéma) : « Pièces dépensées ou perdues » codé `B` (coûts et budgets) alors que l'unité est la pièce de jeu ; `Q` serait plus juste.
- Convention différente : l'ancien registre code en `B` un argent restant (P7-M01, P7-M06), le nouveau en `R` (restes et écarts). Le nouveau registre applique une règle explicite et ordonnée, documentée dans le module.

### Points pédagogiques observés dans la banque validée (non modifiés)

- **P8-M24, Q5** : « Quel est l'écart **signé** entre la durée réservée et la durée du tournoi (positif s'il reste du temps, négatif sinon) ? ». Le guide V2 (§0, règle 2) proscrit « signé » dans une question. Le contrôle automatique du kit ne détecte que « différence/variation/solde signé ». À arbitrer.
- **P7-M09, Q4** (une branche sur deux) : « Peut-il acheter l'équipement ? Combien de pièces lui manque-t-il ? » : deux questions pour un seul champ noté (guide V2, §0, règle 3). À arbitrer.

## Annotations proposées pour validation

> Mise à jour du 1/12/2026 (lot 3) : à la suite de l'arbitrage de l'utilisateur, P8-M03 passe à `R R R C R` et P8-M15 à `L L L R B` ; le libellé R5 de P8-M24 devient « Minutes restantes ou manquantes ». La table ci-dessous conserve les propositions initiales.

Codes : B coûts et budgets ; C comparaisons et décisions ; D durées et distances ; L lots, capacités et partages ; Q quantités et totaux ; R restes et écarts. Règles appliquées dans l'ordre : C (choix ou optimum), R (reste, manque, écart, économie, dépassement), L (lots, contenants, groupes complets, capacité), D (durée ou distance), B (montant en euros), Q (autre quantité).

| Modèle | Niveau | Titre | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|---|---|
| P7-M01 | N7 | L'atelier de sciences | Q — Piles nécessaires | R — Piles supplémentaires nécessaires | L — Paquets à acheter | R — Budget restant |  |
| P7-M02 | N7 | Le stand de pâtisserie | Q — Biscuits disponibles | L — Sachets complets | R — Biscuits hors des sachets | B — Bénéfice du club |  |
| P7-M03 | N7 | Le tournoi d'énigmes | Q — Score de l'équipe A | Q — Score de l'équipe B | R — Écart de points | L — Énigmes faciles à résoudre |  |
| P7-M04 | N7 | L'exposition de photos | B — Coût de l'offre A | B — Coût de l'offre B | C — Offre la moins chère | R — Économie réalisée |  |
| P7-M05 | N7 | Le rallye à vélo | D — Aller-retour d'un cycliste | D — Distance cumulée du groupe | R — Distance manquante du groupe | L — Petits tours par cycliste |  |
| P7-M06 | N7 | La fête du collège | B — Recettes totales | B — Dépenses totales | R — Argent restant | C — Le club atteint-il son objectif ? |  |
| P7-M07 | N7 | Une collection de cartes | Q — Cartes achetées | Q — Cartes ajoutées à l'album | R — Emplacements encore vides | L — Lots supplémentaires nécessaires |  |
| P7-M08 | N7 | Le tournoi de badminton | Q — Volants achetés | Q — Volants utilisables | Q — Volants nécessaires | R — Nombre de volants manquants |  |
| P7-M09 | N7 | Une aventure en jeu vidéo | Q — Total des pièces gagnées | Q — Pièces dépensées ou perdues | R — Pièces restantes avant l'achat | R — Pièces manquantes |  |
| P7-M10 | N7 | L'atelier de dessin | Q — Feuilles achetées | Q — Feuilles utilisées | R — Feuilles restantes après l'atelier | R — Feuilles manquantes |  |
| P7-M11 | N7 | Les tables de dessin | Q — Feuilles pour les élèves d'une table | Q — Feuilles nécessaires par table | Q — Feuilles nécessaires au total | R — Feuilles restantes |  |
| P7-M12 | N7 | La sortie au planétarium | Q — Participants | L — Cars nécessaires | B — Coût des billets | R — Écart avec le budget |  |
| P7-M13 | N7 | Le club de robotique | Q — Moteurs utilisables | Q — Batteries utilisables | L — Robots réalisables | R — Moteurs ou batteries manquants |  |
| P7-M14 | N7 | La collecte solidaire | Q — Vêtements collectés | Q — Vêtements utilisables | L — Cartons nécessaires | L — Trajets de camionnette |  |
| P7-M15 | N7 | Les répétitions de théâtre | D — Durée des scènes | D — Durée des pauses | D — Durée utilisée | L — Répétitions supplémentaires |  |
| P7-M16 | N7 | Les plantations du collège | Q — Graines à semer | Q — Graines disponibles | R — Graines restantes | L — Planches supplémentaires |  |
| P7-M17 | N7 | Le tournoi d'échecs | Q — Adversaires par joueur | Q — Parties distinctes | B — Recettes des inscriptions | R — Montant restant ou manquant après dépenses |  |
| P7-M18 | N7 | La fresque du préau | Q — Surface totale | Q — Surface pour deux couches | L — Pots nécessaires | R — Budget restant après achat |  |
| P7-M19 | N7 | Les carnets de transport | B — Coût du choix A | B — Coût du choix B | B — Coût du choix C | C — Choix le moins cher |  |
| P7-M20 | N7 | La course solidaire du collège | Q — Tours parcourus | D — Distance cumulée | B — Somme des parrainages | R — Dépassement de l'objectif |  |
| P7-M21 | N7 | Le refuge des lapins | Q — Granulés par jour | Q — Stock disponible | L — Jours complets | R — Granulés manquants |  |
| P7-M22 | N7 | Le défi de lecture | Q — Pages déjà lues | Q — Pages prévues | Q — Total prévu | L — Pages du groupe par jour |  |
| P7-M23 | N7 | Les fanions du club de couture | Q — Ruban par fanion | Q — Ruban total | L — Rouleaux nécessaires | L — Nœuds du dernier rouleau |  |
| P7-M24 | N7 | Les casiers du gymnase | Q — Élèves le matin | Q — Élèves l'après-midi | Q — Casiers utilisables | L — Équipes supplémentaires |  |
| P7-M25 | N7 | La carte du parcours d'orientation | D — Distance du sentier A | D — Distance du sentier B | D — Retour A avec détour | D — Distance totale |  |
| P7-M26 | N7 | L'aquarium du collège | R — Eau restante | R — Eau à ajouter | L — Bidons nécessaires | R — Montant restant ou manquant selon le cas |  |
| P8-M01 | N8 | La fête des clubs du collège | B — Recettes totales | B — Dépenses totales | B — Bénéfice avant mise en réserve | R — Somme totale à partager entre les clubs | R — Recettes complémentaires nécessaires |
| P8-M02 | N8 | Le club manga | Q — Nouveaux dessins réalisés | Q — Dessins pouvant être exposés | L — Panneaux entièrement remplis | R — Dessins sur le dernier panneau | L — Panneaux pour tous les dessins |
| P8-M04 | N8 | Le club de robotique | Q — Batteries nécessaires au total | Q — Batteries utilisables | L — Boîtes supplémentaires nécessaires | B — Coût des boîtes supplémentaires | C — Coût minimal des batteries après changement |
| P8-M07 | N8 | Le défi des économies d'eau | D — Durée totale d'utilisation | Q — Consommation avec les anciens équipements | Q — Consommation avec les nouveaux équipements | R — Quantité d'eau économisée | L — Robinets supplémentaires |
| P8-M08 | N8 | Le parcours nature du collège | D — Distance d'un tour | D — Distance totale | D — Durée de marche | D — Durée totale avec les pauses | C — Sentier respectant la durée maximale |
| P8-M09 | N8 | L'atelier de boissons du collège | Q — Volume d'une préparation | Q — Volume total | L — Bouteilles entièrement remplies | R — Volume de la dernière bouteille | L — Lots de bouteilles à acheter |
| P8-M10 | N8 | Le transport du matériel | D — Distance totale | B — Coût de l'entreprise A | B — Coût de l'entreprise B | C — Entreprise la moins chère | R — Écart de prix |
| P8-M11 | N8 | Les badges du salon des sciences | Q — Badges nécessaires | Q — Badges utilisables | R — Badges manquants | L — Boîtes initiales | L — Boîtes supplémentaires |
| P8-M12 | N8 | Les navettes du musée | L — Navettes A | B — Coût A | B — Coût B | C — Coût initial minimal | C — Coût final minimal |
| P8-M13 | N8 | Les cadres de l’exposition | Q — Besoin en cadres | Q — Cadres utilisables | R — Cadres manquants | B — Coût initial | L — Boîtes supplémentaires |
| P8-M14 | N8 | La réserve de mangas du CDI | Q — Mangas après réception | R — Mangas disponibles | R — Mangas manquants | B — Coût des lots A | C — Coût minimal |
| P8-M15 | N8 | Les robots de l’atelier numérique | L — Capacité moteurs | L — Capacité batteries | L — Robots réalisables | R — Batteries manquantes | C — Coût des composants |
| P8-M16 | N8 | Les deux tarifs du cinéma | B — Prix A | B — Prix B | C — Prix minimal initial | R — Écart de prix | C — Prix minimal final |
| P8-M17 | N8 | Les fanions du tournoi de lecture | Q — Ruban par fanion | L — Fanions par rouleau | L — Rouleaux initiaux | R — Chute dernier rouleau | L — Nouveaux rouleaux |
| P8-M18 | N8 | Le sentier et les pauses | D — Distance initiale | D — Durée de marche | D — Durée des pauses | D — Durée initiale | C — Durée maximale respectée |
| P8-M19 | N8 | La campagne d’économie d’eau | Q — Économie d’un A | Q — Économie totale | R — Économie manquante | L — Nombre de A supplémentaires | C — Coût des nouveaux économiseurs à acheter |
| P8-M20 | N8 | La sortie au planétarium | Q — Participants | B — Coût des entrées | L — Cars A | B — Budget avec A | C — Budget minimal |
| P8-M22 | N8 | La carte du rallye d’orientation | D — Distance A | D — Distance B | D — Distance A modifiée | C — Sentier le plus court | R — Écart de distance |
| P8-M23 | N8 | Le compost du potager | Q — Besoin de compost | R — Compost manquant | L — Sacs A | B — Coût A | C — Coût minimal |
| P8-M24 | N8 | Le tournoi sur plusieurs terrains | Q — Nombre de rencontres | L — Matchs simultanés | L — Séries de matchs | D — Durée du tournoi | R — Écart de temps |
| P8-M25 | N8 | La collecte pour la cantine solidaire | Q — Portions reçues | Q — Portions utilisables | R — Portions manquantes | B — Coût A | C — Coût minimal |
| P8-M26 | N8 | Les deux portails du jeu vidéo | Q — Cristaux gagnés | Q — Cristaux après le piège | R — Cristaux restants | R — Cristaux manquants | C — Portail qui atteint l’objectif |
| P9-M01 | N8 | Le potager du collège | Q — Plants pour le projet A | Q — Plants pour le projet B | B — Coût du projet A | B — Coût du projet B | L — Parcelles supplémentaires |
| P9-M13 | N8 | Les fournisseurs du laboratoire robotique | L — Robots selon moteurs | L — Robots selon batteries | L — Robots complets | R — Batteries manquantes | C — Achats au coût minimal |
| P8-M03 | N9 | Une aventure en jeu vidéo | Q — Pièces après missions et potions | Q — Solde final du chemin A | Q — Solde final du chemin B | C — Budget maximal pour un équipement (pièces) | R — Avantage du chemin choisi |
| P8-M05 | N9 | Le jeu de piste — budget et souvenirs | Q — Nombre d'enveloppes | B — Dépenses obligatoires | R — Argent disponible après les achats | R — Montant restant ou manquant | C — Budget supplémentaire nécessaire |
| P8-M06 | N9 | Le jeu de piste — kits de matériel | B — Prix d'un kit | B — Prix de tous les kits | B — Montant total à payer | C — Budget suffisant ? | C — Budget supplémentaire nécessaire |
| P9-M02 | N9 | Le tournoi de jeux vidéo — stratégies et bénéfices | B — Recettes totales | B — Bénéfice de A | B — Bénéfice de B | R — Écart entre les bénéfices | C — Bénéfice maximal parmi quatre stratégies |
| P9-M03 | N9 | Une sortie au festival du manga | Q — Nombre de participants | B — Entrées et repas | B — Coût global avec A | B — Coût global avec B | R — Écart de coût après nouvelles inscriptions |
| P9-M04 | N9 | Les cristaux du jeu vidéo — équipement des aventuriers | Q — Cristaux gagnés | Q — Cristaux disponibles avant achat | L — Équipements pour l’équipe | R — Cristaux restants après achats | L — Missions minimales |
| P9-M05 | N9 | La bibliothèque de mangas — commande de colis | Q — Mangas reçus en colis | Q — Mangas prêtés | R — Nombre de mangas gagnés ou perdus | Q — Stock initial de mangas | C — Coût minimal de commande |
| P9-M06 | N9 | Le spectacle solidaire — bénéfice et capacité de la salle | Q — Billets vendus | B — Recettes | B — Dépenses | B — Bénéfice | R — Places libres ou manquantes |
| P9-M07 | N9 | La collecte pour le recyclage | Q — Masse totale avant le tri | R — Masse après le tri | B — Coût total de l'offre A | B — Coût total de l'offre B | C — Coût minimal du stockage |
| P9-M08 | N9 | La projection de cinéma — extension des salles | Q — Participants | L — Places de la salle A | B — Coût total de la salle A | B — Coût total de la salle B | C — Financement minimal de la projection élargie |
| P9-M09 | N9 | L'atelier de mini-drones | Q — Hélices utilisables | Q — Batteries utilisables | L — Drones complets possibles | R — Hélices restantes | C — Coût minimal pour tous les composants |
| P9-M10 | N9 | La mosaïque du collège — agrandissement | Q — Carreaux nécessaires | B — Coût total de A | B — Coût total de B | R — Économie réalisée | C — Coût minimal de la mosaïque agrandie |
| P9-M11 | N9 | La réserve de bandes dessinées — choix des colis | R — Stock disponible | R — BD à acquérir | B — Coût A seul | B — Coût B seul | C — Coût minimal de la commande |
| P9-M12 | N9 | Le spectacle solidaire — derniers billets disponibles | L — Places vendables | B — Bénéfice actuel | R — Places restantes | R — Bénéfice manquant | L — Billets supplémentaires nécessaires |
| P9-M14 | N9 | Le championnat et les terrains à louer | Q — Nombre de matchs | L — Séries initiales | D — Durée initiale | R — Minutes à gagner | C — Coût minimal de location |
| P9-M15 | N9 | Les missions du jeu vidéo — réserve d’énergie | R — Cristaux restants | R — Cristaux à gagner | L — Missions ordinaires sans limite | Q — Énergie pour les rares | C — Minimum de missions faisables |
| P9-M16 | N9 | La grande mosaïque — commande de boîtes | Q — Carreaux de mosaïque | Q — Carreaux nécessaires | B — Coût lots A | B — Coût lots B | C — Coût minimal de la grande mosaïque |
| P9-M17 | N9 | Le transport du festival scolaire | L — Navettes A seules | B — Prix A seul | L — Capacité des B | R — Participants non couverts | C — Coût minimal |
| P9-M18 | N9 | Les accessoires du concours cosplay | L — Paquets A seuls | B — Prix A seul | L — Paquets B seuls | B — Prix B livré | C — Coût minimal des accessoires |
| P9-M19 | N9 | L’engrais du jardin pédagogique | L — A pour azote | L — A pour potassium | B — Coût A seul | B — Coût B seul | C — Coût minimal de l’engrais |
| P9-M20 | N9 | Les colis de la collecte solidaire | L — Trajets A | B — Coût A seul | L — Capacité de trois B | R — Cartons restants | C — Coût optimal |
| P9-M21 | N9 | La manche chronométrée des énigmes | R — Écart initial | L — Faciles possibles | L — Difficiles possibles | Q — Points faciles seuls | C — Maximum de points |
| P9-M22 | N9 | Les tirages photographiques et les chutes | Q — Besoin minimal | Q — Stock maximal | L — Lots A sans limite | L — Lots B sans limite | C — Coût admissible minimal |
| P9-M23 | N9 | Les coffres du jeu vidéo — carburant et bouclier | L — A pour carburant | L — B pour bouclier | B — Prix A seul | Q — Bouclier maximal avec B | C — Coût optimal |
| P9-M24 | N9 | La soirée cinéma — nouvelles inscriptions | Q — Spectateurs initiaux | L — Capacité A étendue | B — Coût A initial | B — Coût B initial | C — Financement après inscriptions |
| P9-M25 | N9 | La coupe des rubans pour les fanions | Q — Ruban par fanion | L — Capacité A | L — Capacité B | B — Coût A seul | C — Coût minimal des rouleaux |
