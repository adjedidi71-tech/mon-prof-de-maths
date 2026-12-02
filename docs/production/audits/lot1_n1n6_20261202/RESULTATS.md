# Audit lot 1 — Priorités opératoires, N1 à N6 (2 décembre 2026)

1000 tirages par gabarit, graines 0 à 999. Oracle : chaque réponse est recalculée à partir du texte affiché.

| Gabarit | Tirages | Énoncés différents | Réponse min | Réponse max | Erreurs d'oracle | Défauts d'écriture |
| --- | --- | --- | --- | --- | --- | --- |
| N1-PRI-G1 | 1000 | 528 | 6 | 89 | 0 | 0 |
| N1-PRI-G2 | 1000 | 511 | 1 | 25 | 0 | 0 |
| N1-PRI-G3 | 1000 | 496 | 8 | 91 | 0 | 0 |
| N2-PRI-G1 | 1000 | 625 | 8 | 259 | 0 | 0 |
| N2-PRI-G2 | 1000 | 453 | 2 | 77 | 0 | 0 |
| N2-PRI-G3 | 1000 | 538 | 4 | 32 | 0 | 0 |
| N3-PRI-G1 | 1000 | 774 | 1 | 25 | 0 | 0 |
| N3-PRI-G2 | 1000 | 784 | 4 | 138 | 0 | 0 |
| N3-PRI-G3 | 1000 | 593 | 6 | 63 | 0 | 0 |
| N4-PRI-G1 | 1000 | 993 | 9 | 113 | 0 | 0 |
| N4-PRI-G2 | 1000 | 1000 | 1 | 120 | 0 | 0 |
| N4-PRI-G3 | 1000 | 982 | 0.5 | 99.6 | 0 | 0 |
| N5-PRI-G1 | 1000 | 1000 | 18 | 151 | 0 | 0 |
| N5-PRI-G2 | 1000 | 909 | 10 | 252 | 0 | 0 |
| N5-PRI-G3 | 1000 | 1000 | 0.5 | 78.6 | 0 | 0 |
| N6-PRI-P1 | 1000 | 902 | 6 | 540 | 0 | 0 |
| N6-PRI-P2 | 1000 | 988 | 1 | 642 | 0 | 0 |
| N6-PRI-P3 | 1000 | 625 | 1 | 54 | 0 | 0 |

**Total des anomalies : 0.**

## Un exemple par niveau (graine 1)

### N1 — N1-PRI

```
Calcule en respectant les priorités opératoires :

1. 18 − 2 × 5

2. 5 × 5 + 3 × 2

3. 17 + 2 × 5

4. 5 × 6 + 2 × 7

Correction :
1. 18 − 2 × 5 = 18 − 10 = 8

2. 5 × 5 + 3 × 2 = 25 + 6 = 31

3. 17 + 2 × 5 = 17 + 10 = 27

4. 5 × 6 + 2 × 7 = 30 + 14 = 44
```

### N2 — N2-PRI

```
Calcule en respectant les priorités opératoires :

1. 2 × (9 − 5)

2. 14 + 25 ÷ 5

3. (5 + 3) × 5

4. 14 + 16 ÷ 2

Correction :
1. 2 × (9 − 5) = 2 × 4 = 8

2. 14 + 25 ÷ 5 = 14 + 5 = 19

3. (5 + 3) × 5 = 8 × 5 = 40

4. 14 + 16 ÷ 2 = 14 + 8 = 22
```

### N3 — N3-PRI

```
Calcule en respectant les priorités opératoires :

1. (2 + 5) × (7 − 5)

2. 15 ÷ 5 + 2 × 5

3. 40 − 2 × (5 + 5)

4. 14 ÷ 2 + 5 × 4

Correction :
1. (2 + 5) × (7 − 5) = 7 × 2 = 14

2. 15 ÷ 5 + 2 × 5 = 3 + 10 = 13

3. 40 − 2 × (5 + 5) = 40 − 2 × 10 = 40 − 20 = 20

4. 14 ÷ 2 + 5 × 4 = 7 + 20 = 27
```

### N4 — N4-PRI

```
Calcule en respectant les priorités opératoires :

1. 35 ÷ (2 + 5) + 5 × (5 + 3) − 3

2. 3,5 × (2 + 5) − 11,5

3. 67 − 6 × (3 + 5) + 4 × 7

4. 4,5 × (3 + 7) − 2

Correction :
1. 35 ÷ (2 + 5) + 5 × (5 + 3) − 3 = 35 ÷ 7 + 5 × 8 − 3 = 5 + 40 − 3 = 42

2. 3,5 × (2 + 5) − 11,5 = 3,5 × 7 − 11,5 = 24,5 − 11,5 = 13

3. 67 − 6 × (3 + 5) + 4 × 7 = 67 − 6 × 8 + 4 × 7 = 67 − 48 + 28 = 47

4. 4,5 × (3 + 7) − 2 = 4,5 × 10 − 2 = 45 − 2 = 43
```

### N5 — N5-PRI

```
Calcule en respectant les priorités opératoires :

1. 2 × [9 + 3 × (9 − 5)]

2. (2,4 + 1,7) × 5 − 20,8 ÷ 2

3. 74 − [6 × (6 + 2) − 20 ÷ 5] + 3 × (6 + 2)

4. (1,4 + 1,3) × 2 − 5,8 ÷ 2

Correction :
1. 2 × [9 + 3 × (9 − 5)] = 2 × [9 + 3 × 4] = 2 × [9 + 12] = 2 × 21 = 42

2. (2,4 + 1,7) × 5 − 20,8 ÷ 2 = 4,1 × 5 − 20,8 ÷ 2 = 20,5 − 10,4 = 10,1

3. 74 − [6 × (6 + 2) − 20 ÷ 5] + 3 × (6 + 2) = 74 − [6 × 8 − 20 ÷ 5] + 3 × 8 = 74 − [48 − 4] + 24 = 74 − 44 + 24 = 54

4. (1,4 + 1,3) × 2 − 5,8 ÷ 2 = 2,7 × 2 − 5,8 ÷ 2 = 5,4 − 2,9 = 2,5
```

### N6 — N6-PRI-P1

```
Une classe de 27 élèves prépare une sortie au musée.

Un billet d'entrée coûte 5 € par élève. Le car coûte 108 € pour tout le groupe. La classe dispose d'un budget de 270 €.

1. Quel est le prix de tous les billets ?
2. Quelle est la dépense totale de la sortie ?
3. Combien d'argent reste-t-il sur le budget ?
4. On partage la dépense totale entre les 27 élèves. Combien chaque élève paie-t-il ?

Correction :
1. Billets : 27 × 5 = 135 €.

2. Dépense totale : 135 + 108 = 243 €.

3. Argent restant : 270 − 243 = 27 €.
En une seule expression : 270 − (27 × 5 + 108) = 27 €.

4. Part de chaque élève : 243 ÷ 27 = 9 €.
```
