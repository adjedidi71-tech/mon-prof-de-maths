"""MathiCap - N3, partie « Division euclidienne, multiples et diviseurs »
(lot N3, plan validé par Amor le 17/12/2026).

Objectif du N3 (docs/referentiel/pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) :
une difficulté de plus que le N2. Ici, la nouveauté est d'utiliser deux règles
à la fois, ou des nombres plus grands :
- division euclidienne par un nombre à 2 chiffres, dividende à 3 chiffres ;
- le chiffre manquant pour être divisible par deux nombres à la fois
  (2 et 9, 4 et 9, 5 et 9, 3 et 4), avec toujours une seule réponse
  (demande d'Amor) ;
- plus grand ou plus petit multiple d'un nombre de 26 à 50 (le N2 va de 11 à
  25), trouvé par la division euclidienne.
Chaque correction rappelle la règle du cours.

Remplace les anciens N3-EUC-G1, G3 et G5 (G3 et G5 refaisaient le N2).
"""
import random

from mathicap_format import nombre_fr as _fr


def _division(n, d):
    # Import tardif : banque_n1_n6 importe ce module pendant son chargement.
    from banque_n1_n6 import _division as division
    return division(n, d)

_REGLES = {
    2: "le chiffre des unités doit être 0, 2, 4, 6 ou 8",
    3: "la somme des chiffres doit être divisible par 3",
    4: "le nombre formé par les deux derniers chiffres doit être divisible par 4",
    5: "le chiffre des unités doit être 0 ou 5",
    9: "la somme des chiffres doit être divisible par 9",
}
# Paires de critères (Amor : « divisible par 2 et 3 au même temps », une seule
# réponse). Avec 2 et 3, une seule réponse n'arrive que si c'est 4 (et avec
# 3 et 5, que si c'est 5) : l'élève devinerait. On garde donc les paires où
# la réponse unique varie.
PAIRES_PAIR = ((2, 9), (4, 9))
PAIRES_AUTRES = ((5, 9), (3, 4))


def division_deux_chiffres(rang):
    """division euclidienne par un nombre à 2 chiffres, dividende à 3 chiffres"""
    while True:
        d = random.randint(11, 40)
        q = random.randint(4, 999 // d)
        r = random.randint(1, d - 1)
        n = d * q + r
        if 100 <= n <= 999:
            return _division(n, d)


def _chiffre_manquant(paires):
    while True:
        a, b = random.choice(paires)
        chiffres = [random.randint(1, 9), random.randint(0, 9), random.randint(0, 9)]
        place = random.randint(0, 2)
        possibles = []
        for x in range(10):
            if place == 0 and x == 0:
                continue
            essai = chiffres[:]
            essai[place] = x
            n = int("".join(map(str, essai)))
            if n % a == 0 and n % b == 0:
                possibles.append((x, n))
        if len(possibles) == 1 and possibles[0][0]:  # une seule réponse, jamais 0 (Amor, 17/12)
            break
    x, n = possibles[0]
    affiche = "".join("■" if i == place else str(c) for i, c in enumerate(chiffres))
    return a, b, affiche, place, x, n


def _detail(k, n):
    chiffres = [int(c) for c in str(n)]
    if k in (3, 9):
        return f"{' + '.join(map(str, chiffres))} = {sum(chiffres)}, divisible par {k}"
    if k == 4:
        return f"{n % 100} = 4 × {(n % 100) // 4}"
    return f"chiffre des unités {chiffres[-1]}"


def _correction_chiffre(a, b, x, n):
    return (f"Pour être divisible par {a}, {_REGLES[a]}. Pour être divisible par {b}, "
            f"{_REGLES[b]}. On essaie les chiffres de 0 à 9 : seul {x} respecte les deux "
            f"règles. Avec {x} : {_detail(a, n)} ; {_detail(b, n)}. Donc {n} est divisible "
            f"par {a} et par {b}. Réponse : {x}.")


def chiffre_pair_et_9(rang):
    """chiffre manquant pour être divisible par 2 et 9, ou 4 et 9 (une seule réponse)"""
    a, b, affiche, _place, x, n = _chiffre_manquant(PAIRES_PAIR)
    expr = f"Le chiffre à écrire à la place de ■ pour que {affiche} soit divisible par {a} et par {b}"
    return expr, x, _correction_chiffre(a, b, x, n)


def chiffre_deux_criteres(rang):
    """chiffre manquant pour être divisible par 5 et 9, ou 3 et 4 (une seule réponse)"""
    a, b, affiche, _place, x, n = _chiffre_manquant(PAIRES_AUTRES)
    expr = f"Le chiffre à écrire à la place de ■ pour que {affiche} soit divisible par {a} et par {b}"
    return expr, x, _correction_chiffre(a, b, x, n)


def plus_grand_multiple(rang):
    """plus grand multiple d'un nombre de 26 à 50 plus petit qu'un nombre à 3 chiffres"""
    k = random.randint(26, 50)
    while True:
        n = random.randint(150, 999)
        if n % k:
            break
    q, r = divmod(n, k)
    m = q * k
    expr = f"Le plus grand multiple de {k} plus petit que {n}"
    return expr, m, (f"{n} = {k} × {q} + {r}, donc le plus grand multiple de {k} plus petit "
                     f"que {n} est {k} × {q} = {m}. Réponse : {m}.")


def plus_petit_multiple(rang):
    """plus petit multiple d'un nombre de 26 à 50 plus grand qu'un nombre à 3 chiffres"""
    k = random.randint(26, 50)
    while True:
        n = random.randint(100, 950)
        if n % k:
            break
    q, r = divmod(n, k)
    m = (q + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {n}"
    return expr, m, (f"{n} = {k} × {q} + {r}, donc {n} n'est pas un multiple de {k}. "
                     f"Le multiple suivant est {k} × {q + 1} = {_fr(m)}. Réponse : {_fr(m)}.")


GABARITS_N3 = {
    "N3-EUC-G1": division_deux_chiffres,
    "N3-EUC-G2": chiffre_pair_et_9,
    "N3-EUC-G3": chiffre_deux_criteres,
    "N3-EUC-G4": plus_grand_multiple,
    "N3-EUC-G5": plus_petit_multiple,
}
