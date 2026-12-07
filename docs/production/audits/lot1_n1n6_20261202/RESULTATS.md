# Audit lot 1 — Priorités opératoires, N1 à N6 (2 décembre 2026)

1000 tirages par gabarit, graines 0 à 999. Oracle : chaque réponse est recalculée à partir du texte affiché.

| Gabarit | Tirages | Énoncés différents | Réponse min | Réponse max | Erreurs d'oracle | Défauts d'écriture |
| --- | --- | --- | --- | --- | --- | --- |
| N1-PRI-G1 | 1000 | 528 | 6 | 89 | 0 | 0 |
| N1-PRI-G2 | 1000 | 511 | 1 | 25 | 0 | 0 |
| N1-PRI-G3 | 1000 | 493 | 10 | 91 | 0 | 0 |
| N1-PRI-G4 | 1000 | 577 | 4 | 34 | 0 | 0 |
| N1-PRI-G5 | 1000 | 551 | 1 | 68 | 0 | 0 |
| N2-PRI-G1 | 1000 | 625 | 8 | 259 | 0 | 0 |
| N2-PRI-G2 | 1000 | 453 | 2 | 77 | 0 | 0 |
| N2-PRI-G3 | 1000 | 538 | 4 | 32 | 0 | 0 |
| N2-PRI-G4 | 1000 | 626 | 2 | 30 | 0 | 0 |
| N2-PRI-G5 | 1000 | 917 | 1 | 62 | 0 | 0 |
| N3-PRI-G1 | 1000 | 774 | 1 | 25 | 0 | 0 |
| N3-PRI-G2 | 1000 | 784 | 4 | 138 | 0 | 0 |
| N3-PRI-G3 | 1000 | 593 | 6 | 63 | 0 | 0 |
| N3-PRI-G4 | 1000 | 829 | 1 | 65 | 0 | 0 |
| N3-PRI-G5 | 1000 | 938 | 4 | 24 | 0 | 0 |
| N4-PRI-G1 | 1000 | 993 | 9 | 113 | 0 | 0 |
| N4-PRI-G2 | 1000 | 1000 | 1 | 120 | 0 | 0 |
| N4-PRI-G3 | 1000 | 982 | 0.5 | 99.6 | 0 | 0 |
| N4-PRI-G4 | 1000 | 983 | 3 | 162 | 0 | 0 |
| N4-PRI-G5 | 1000 | 991 | 3 | 63 | 0 | 0 |
| N5-PRI-G1 | 1000 | 1000 | 18 | 151 | 0 | 0 |
| N5-PRI-G2 | 1000 | 909 | 10 | 252 | 0 | 0 |
| N5-PRI-G3 | 1000 | 1000 | 0.5 | 78.6 | 0 | 0 |
| N5-PRI-G4 | 1000 | 941 | 1 | 37 | 0 | 0 |
| N5-PRI-G5 | 1000 | 984 | 1 | 102 | 0 | 0 |
| N6-PRI-P1 | 1000 | 902 | 6 | 540 | 0 | 0 |
| N6-PRI-P2 | 1000 | 988 | 1 | 642 | 0 | 0 |
| N6-PRI-P3 | 1000 | 625 | 1 | 54 | 0 | 0 |
| N6-PRI-P4 | 1000 | 955 | 2 | 48 | 0 | 0 |
| N6-PRI-P5 | 1000 | 995 | 120 | 3504 | 0 | 0 |

**Total des anomalies : 0.**

## Un exemple par niveau (graine 1)

### N1 — N1-PRI

```
Calcule en respectant les priorités opératoires :

1. 3 × 3 + 3 × 4

2. 15 ÷ 5 + 3

3. 6 × 3 − 13

4. 15 + 6 × 8

Correction :
1. 3 × 3 + 3 × 4 = 9 + 12 = 21

2. 15 ÷ 5 + 3 = 3 + 3 = 6

3. 6 × 3 − 13 = 18 − 13 = 5

4. 15 + 6 × 8 = 15 + 48 = 63
```

### N2 — N2-PRI

```
Calcule en respectant les priorités opératoires :

1. 9 + 25 ÷ 5

2. 8 − 15 ÷ 5

3. 15 + 5 × 2 − 13

4. (15 + 2) × 7

Correction :
1. 9 + 25 ÷ 5 = 9 + 5 = 14

2. 8 − 15 ÷ 5 = 8 − 3 = 5

3. 15 + 5 × 2 − 13 = 15 + 10 − 13 = 12

4. (15 + 2) × 7 = 17 × 7 = 119
```

### N3 — N3-PRI

```
Calcule en respectant les priorités opératoires :

1. 15 ÷ 3 + 3 × 5

2. 4 × 3 − 10 ÷ 5

3. (27 − 2) ÷ 5 + 13

4. 63 − 5 × (4 + 7)

Correction :
1. 15 ÷ 3 + 3 × 5 = 5 + 15 = 20

2. 4 × 3 − 10 ÷ 5 = 12 − 2 = 10

3. (27 − 2) ÷ 5 + 13 = 25 ÷ 5 + 13 = 5 + 13 = 18

4. 63 − 5 × (4 + 7) = 63 − 5 × 11 = 63 − 55 = 8
```

### N4 — N4-PRI

```
Calcule en respectant les priorités opératoires :

1. 3,5 × (5 + 5) − 33,8

2. (11 + 3) × (6 − 4) ÷ 2

3. 55 − (2 + 7) × 6 + 14

4. 101 − 7 × (4 + 5) + 7 × 2

Correction :
1. 3,5 × (5 + 5) − 33,8 = 3,5 × 10 − 33,8 = 35 − 33,8 = 1,2

2. (11 + 3) × (6 − 4) ÷ 2 = 14 × 2 ÷ 2 = 28 ÷ 2 = 14

3. 55 − (2 + 7) × 6 + 14 = 55 − 9 × 6 + 14 = 55 − 54 + 14 = 15

4. 101 − 7 × (4 + 5) + 7 × 2 = 101 − 7 × 9 + 7 × 2 = 101 − 63 + 14 = 52
```

### N5 — N5-PRI

```
Calcule en respectant les priorités opératoires :

1. (4,2 + 3,9) × 3 − 103 ÷ 5

2. [8 + 2 × (6 − 5)] ÷ 5

3. 5 × [16 − (6 + 8)] − 8

4. 80 − [5 × (7 + 8) − 18 ÷ 3] + 2 × (4 + 2)

Correction :
1. (4,2 + 3,9) × 3 − 103 ÷ 5 = 8,1 × 3 − 103 ÷ 5 = 24,3 − 20,6 = 3,7

2. [8 + 2 × (6 − 5)] ÷ 5 = [8 + 2 × 1] ÷ 5 = [8 + 2] ÷ 5 = 10 ÷ 5 = 2

3. 5 × [16 − (6 + 8)] − 8 = 5 × [16 − 14] − 8 = 5 × 2 − 8 = 10 − 8 = 2

4. 80 − [5 × (7 + 8) − 18 ÷ 3] + 2 × (4 + 2) = 80 − [5 × 15 − 18 ÷ 3] + 2 × 6 = 80 − [75 − 6] + 12 = 80 − 69 + 12 = 23
```

### N6 — N6-PRI-P2

```
Un club de handball dispose d'un budget de 350 € pour s'équiper.

Il achète 7 ballons à 10 € l'un et 12 maillots à 15 € l'un.

1. Combien coûtent les ballons ?
2. Combien coûtent les maillots ?
3. Quelle est la dépense totale ?
4. Combien d'argent reste-t-il au club ?

Correction :
1. Ballons : 7 × 10 = 70 €.

2. Maillots : 12 × 15 = 180 €.

3. Dépense totale : 70 + 180 = 250 €.

4. Argent restant : 350 − 250 = 100 €.
En une seule expression : 350 − (7 × 10 + 12 × 15) = 100 €.
```
