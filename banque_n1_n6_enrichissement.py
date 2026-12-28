"""MathiCap - enrichissement des niveaux N1 à N6 du chapitre 1 (5 décembre 2026).

Demande d'Amor : 24 à 25 modèles par niveau, même rythme que les modèles
existants, pas d'exercice artificiel, pas de points à remplir en N4-N5, pas de
sous-question en N6, des raisonnements N6 nouveaux.

Aperçu relu par Amor (docs/production/enrichissement_n1n6_20261205/APERCU.md).
Le 5 décembre 2026, il a demandé de brancher les modèles à l'app de test : à la
fin de ce fichier, ils rejoignent les dictionnaires de banque_n1_n6.py.

Mêmes conventions que banque_n1_n6.py : un gabarit de calcul reçoit le rang
(0 à 3) et renvoie (expression, valeur, correction) ; un problème N6 renvoie
(énoncé, correction en 4 blocs, champs). Les décimaux sont tirés en centièmes
entiers (aucun arrondi flottant).
"""
import random
import sys

from banque_n1_n6 import (MOINS, _c, _champ, _chaine, _correction_division,
                          _dixiemes, _division, _eu, _fr, _pgcd, _t)


def _ppcm(a, b):
    return a * b // _pgcd(a, b)


def _reponses_distinctes(probleme):
    """Retire le problème tant que deux questions ont la même réponse
    (règle du 3/12/2026 : cela trouble l'élève)."""
    def tirage():
        while True:
            enonce, correction, champs = probleme()
            if len({c["attendu"] for c in champs}) == len(champs):
                return enonce, correction, champs
    tirage.__doc__ = probleme.__doc__
    tirage.__name__ = probleme.__name__
    return tirage


# ---------------------------------------------------------------------------
# A. Priorités opératoires
# ---------------------------------------------------------------------------

def pri_n1_g4(rang):
    """a ÷ b + c, division exacte"""
    b = random.randint(2, 5 + rang)
    q = random.randint(2, 6 + rang)
    c = random.randint(2, 10 + 5 * rang)
    expr = f"{b * q} ÷ {b} + {c}"
    return expr, q + c, _chaine(expr, f"{q} + {c}", _fr(q + c))


def pri_n1_g5(rang):
    """a × b − c, avec c < a × b"""
    a = random.randint(3, 6 + rang)
    b = random.randint(3, 6 + rang)
    p = a * b
    c = random.randint(1, p - 1)
    expr = f"{a} × {b} {MOINS} {c}"
    return expr, p - c, _chaine(expr, f"{p} {MOINS} {c}", _fr(p - c))


def pri_n2_g4(rang):
    """a − b ÷ c (piège : la division d'abord)"""
    c = random.randint(2, 5 + rang)
    q = random.randint(2, 6 + rang)
    a = q + random.randint(2, 15 + 5 * rang)
    expr = f"{a} {MOINS} {c * q} ÷ {c}"
    return expr, a - q, _chaine(expr, f"{a} {MOINS} {q}", _fr(a - q))


def pri_n2_g5(rang):
    """a + b × c − d (piège : pas de gauche à droite)"""
    b = random.randint(2, 4 + rang)
    c = random.randint(2, 5 + rang)
    a = random.randint(2, 9 + 3 * rang)
    p = b * c
    d = random.randint(1, a + p - 1)
    expr = f"{a} + {b} × {c} {MOINS} {d}"
    return expr, a + p - d, _chaine(expr, f"{a} + {p} {MOINS} {d}", _fr(a + p - d))


def pri_n3_g4(rang):
    """a × b − c ÷ d, division exacte"""
    a = random.randint(3, 6 + rang)
    b = random.randint(3, 6 + rang)
    d = random.randint(2, 5)
    q = random.randint(2, a * b - 1)
    expr = f"{a} × {b} {MOINS} {d * q} ÷ {d}"
    p = a * b
    return expr, p - q, _chaine(expr, f"{p} {MOINS} {q}", _fr(p - q))


def pri_n3_g5(rang):
    """(a − b) ÷ c + d, division exacte"""
    c = random.randint(2, 5 + rang)
    q = random.randint(2, 6 + rang)
    b = random.randint(2, 10 + 5 * rang)
    a = b + c * q
    d = random.randint(2, 9 + 2 * rang)
    expr = f"({a} {MOINS} {b}) ÷ {c} + {d}"
    return expr, q + d, _chaine(expr, f"{c * q} ÷ {c} + {d}", f"{q} + {d}", _fr(q + d))


def pri_n4_g4(rang):
    """(a + b) × (c − d) ÷ e, division exacte"""
    while True:
        a = random.randint(2, 12 + 3 * rang)
        b = random.randint(2, 12 + 3 * rang)
        d = random.randint(2, 6 + rang)
        c = d + random.randint(2, 6 + rang)
        e = random.choice((2, 3, 4, 5))
        s, m = a + b, c - d
        if (s * m) % e == 0:
            break
    p = s * m
    expr = f"({a} + {b}) × ({c} {MOINS} {d}) ÷ {e}"
    return expr, p // e, _chaine(expr, f"{s} × {m} ÷ {e}", f"{p} ÷ {e}", _fr(p // e))


def pri_n4_g5(rang):
    """a − (b + c) × d + e"""
    b = random.randint(2, 6 + rang)
    c = random.randint(2, 6 + rang)
    d = random.randint(2, 5 + rang)
    s = b + c
    p = s * d
    a = p + random.randint(1, 20 + 5 * rang)
    e = random.randint(2, 15 + 5 * rang)
    v = a - p + e
    expr = f"{a} {MOINS} ({b} + {c}) × {d} + {e}"
    return expr, v, _chaine(expr, f"{a} {MOINS} {s} × {d} + {e}",
                            f"{a} {MOINS} {p} + {e}", _fr(v))


def pri_n5_g4(rang):
    """[a + b × (c − d)] ÷ e, division exacte"""
    while True:
        a = random.randint(2, 20 + 5 * rang)
        b = random.randint(2, 5 + rang)
        d = random.randint(2, 6 + rang)
        m = random.randint(1, 5)
        e = random.choice((2, 3, 4, 5, 6))
        t = a + b * m
        if t % e == 0:
            break
    c = d + m
    expr = f"[{a} + {b} × ({c} {MOINS} {d})] ÷ {e}"
    return expr, t // e, _chaine(expr, f"[{a} + {b} × {m}] ÷ {e}",
                                 f"[{a} + {b * m}] ÷ {e}", f"{t} ÷ {e}", _fr(t // e))


def pri_n5_g5(rang):
    """a × [b − (c + d)] − e"""
    a = random.randint(2, 6 + rang)
    c = random.randint(2, 6 + rang)
    d = random.randint(2, 6 + rang)
    s = c + d
    m = random.randint(2, 8 + 2 * rang)
    b = s + m
    p = a * m
    e = random.randint(1, p - 1)
    expr = f"{a} × [{b} {MOINS} ({c} + {d})] {MOINS} {e}"
    return expr, p - e, _chaine(expr, f"{a} × [{b} {MOINS} {s}] {MOINS} {e}",
                                f"{a} × {m} {MOINS} {e}", f"{p} {MOINS} {e}", _fr(p - e))


# ---------------------------------------------------------------------------
# B. Décimaux (addition, soustraction, multiplication)
# ---------------------------------------------------------------------------

def dec_n1_g4(rang):
    """a + b + c, trois décimaux à 1 chiffre après la virgule"""
    a, b, c = (_dixiemes(11, 79 + 20 * rang) for _ in range(3))
    expr = f"{_t(a)} + {_t(b)} + {_t(c)}"
    return expr, _c(a + b + c), _chaine(expr, f"{_t(a + b)} + {_t(c)}", _t(a + b + c))


def dec_n1_g5(rang):
    """entier − décimal"""
    b = _dixiemes(11, 89 + 20 * rang)
    a = (b // 100 + random.randint(1, 9 + 3 * rang)) * 100
    expr = f"{_t(a)} {MOINS} {_t(b)}"
    return expr, _c(a - b), _chaine(expr, _t(a - b))


def dec_n2_g5(rang):
    """a + b dont la somme est un entier (piège : écrire 6 et non 6,00)"""
    while True:
        a = random.randint(101, 999 + 300 * rang)
        if a % 100 and a % 10:
            break
    b = (random.randint(1, 5 + rang) * 100) + (100 - a % 100)
    expr = f"{_t(a)} + {_t(b)}"
    return expr, _c(a + b), _chaine(expr, _t(a + b))


def dec_n2_g6(rang):
    """décimal × 0,5"""
    a = _dixiemes(11, 99 + 40 * rang)
    expr = f"{_t(a)} × 0,5"
    return expr, _c(a * 50 // 100), _chaine(expr, f"{_t(a)} ÷ 2", _t(a * 50 // 100))


def dec_n3_g4(rang):
    """a − b × k, avec a > b × k"""
    b = _dixiemes(11, 49)
    k = random.randint(2, 5)
    p = b * k
    a = p + _dixiemes(11, 99 + 30 * rang)
    expr = f"{_t(a)} {MOINS} {_t(b)} × {k}"
    return expr, _c(a - p), _chaine(expr, f"{_t(a)} {MOINS} {_t(p)}", _t(a - p))


def dec_n3_g5(rang):
    """(a − b) × k, avec a > b"""
    b = _dixiemes(11, 69)
    a = b + _dixiemes(11, 69 + 20 * rang)
    k = random.randint(2, 5)
    d = a - b
    expr = f"({_t(a)} {MOINS} {_t(b)}) × {k}"
    return expr, _c(d * k), _chaine(expr, f"{_t(d)} × {k}", _t(d * k))


def dec_n4_g4(rang):
    """(a + b) × (c − d) : la somme est entière, c entier, d à 1 décimale"""
    a = _dixiemes(11, 59 + 10 * rang)
    s = (a // 100 + random.randint(1, 4)) * 100
    b = s - a
    d = _dixiemes(11, 49)
    c = (d // 100 + random.randint(1, 5)) * 100
    m = c - d
    p = s * m // 100
    expr = f"({_t(a)} + {_t(b)}) × ({_t(c)} {MOINS} {_t(d)})"
    return expr, _c(p), _chaine(expr, f"{_t(s)} × {_t(m)}", _t(p))


def dec_n4_g5(rang):
    """a × k − (c + d), avec a × k > c + d"""
    a = _dixiemes(21, 89 + 10 * rang)
    k = random.randint(3, 6)
    p = a * k
    c = _dixiemes(11, max(12, p // 30))
    d = _dixiemes(11, max(12, p // 30))
    s = c + d
    expr = f"{_t(a)} × {k} {MOINS} ({_t(c)} + {_t(d)})"
    return expr, _c(p - s), _chaine(expr, f"{_t(p)} {MOINS} {_t(s)}", _t(p - s))


def dec_n5_g4(rang):
    """a × [b + c] − d × k, a entier, b, c et d décimaux"""
    while True:
        a = random.randint(2, 6)
        b, c = _dixiemes(11, 59 + 10 * rang), _dixiemes(11, 59)
        d = _dixiemes(11, 39)
        k = random.randint(2, 5)
        s = b + c
        p1, p2 = a * s, d * k
        if p1 > p2:
            break
    expr = f"{a} × [{_t(b)} + {_t(c)}] {MOINS} {_t(d)} × {k}"
    return expr, _c(p1 - p2), _chaine(expr, f"{a} × {_t(s)} {MOINS} {_t(d)} × {k}",
                                      f"{_t(p1)} {MOINS} {_t(p2)}", _t(p1 - p2))


def dec_n5_g5(rang):
    """(a + b) × k − [c − d × m], décimaux"""
    while True:
        a, b = _dixiemes(11, 59 + 10 * rang), _dixiemes(11, 59)
        k = random.randint(2, 5)
        d = _dixiemes(11, 29)
        m = random.randint(2, 4)
        c = d * m + _dixiemes(11, 49)
        s = a + b
        p = s * k
        crochet = c - d * m
        if p > crochet:
            break
    expr = f"({_t(a)} + {_t(b)}) × {k} {MOINS} [{_t(c)} {MOINS} {_t(d)} × {m}]"
    return expr, _c(p - crochet), _chaine(
        expr, f"{_t(s)} × {k} {MOINS} [{_t(c)} {MOINS} {_t(d * m)}]",
        f"{_t(p)} {MOINS} {_t(crochet)}", _t(p - crochet))


# ---------------------------------------------------------------------------
# C. Division par un nombre décimal
# ---------------------------------------------------------------------------

def div_n1_g4(rang):
    """entier ÷ 2 ou ÷ 5, quotient à 1 décimale"""
    k = random.choice((2, 5))
    while True:
        n = random.randint(3, 40 + 15 * rang)
        if n % k:
            break
    q = n * 100 // k
    expr = f"{n} ÷ {k}"
    return expr, _c(q), _chaine(expr, _t(q))


def div_n1_g5(rang):
    """entier ÷ 4, ÷ 20 ou ÷ 25, quotient à 2 décimales"""
    k = random.choice((4, 20, 25))
    while True:
        n = random.randint(3, 30 + 20 * rang) if k == 4 else random.randint(21, 99 + 50 * rang)
        q = n * 100 // k
        if (n * 100) % k == 0 and q % 10:
            break
    expr = f"{n} ÷ {k}"
    return expr, _c(q), _chaine(expr, _t(q))


def div_n2_g4(rang):
    """entier ÷ 0,2, 0,4, 0,5 ou 0,8 : le quotient est plus grand que le nombre divisé"""
    diviseur = random.choice((20, 40, 50, 80))
    while True:
        n = random.randint(1, 9 + 3 * rang)
        if (n * 10000) % diviseur == 0:
            break
    q = n * 10000 // diviseur
    expr = f"{n} ÷ {_t(diviseur)}"
    return expr, _c(q), _chaine(expr, f"{n * 10} ÷ {_fr(diviseur // 10)}", _t(q))


def div_n3_g4(rang):
    """a ÷ d − b, d décimal, quotient entier"""
    diviseur = random.choice((20, 25, 40, 50))
    q = random.randint(4, 12 + 3 * rang)
    a = diviseur * q
    b = random.randint(1, q - 1)
    expr = f"{_t(a)} ÷ {_t(diviseur)} {MOINS} {b}"
    return expr, q - b, _chaine(expr, f"{q} {MOINS} {b}", _fr(q - b))


def div_n3_g5(rang):
    """(a − b) ÷ d, d décimal"""
    diviseur = random.randint(2, 9) * 10
    q = random.randint(3, 12 + 3 * rang)
    diff = diviseur * q
    b = _dixiemes(11, 59)
    a = diff + b
    expr = f"({_t(a)} {MOINS} {_t(b)}) ÷ {_t(diviseur)}"
    return expr, q, _chaine(expr, f"{_t(diff)} ÷ {_t(diviseur)}", _fr(q))


def div_n4_g4(rang):
    """(a − b) ÷ d × k"""
    diviseur = random.choice((20, 40, 50, 80))
    q = random.randint(3, 9 + 2 * rang)
    diff = diviseur * q
    b = _dixiemes(11, 49)
    a = diff + b
    k = random.randint(2, 5)
    expr = f"({_t(a)} {MOINS} {_t(b)}) ÷ {_t(diviseur)} × {k}"
    return expr, q * k, _chaine(expr, f"{_t(diff)} ÷ {_t(diviseur)} × {k}",
                                f"{q} × {k}", _fr(q * k))


def div_n4_g5(rang):
    """a ÷ (b − c), la différence est décimale"""
    diviseur = random.choice((50, 150, 250, 20, 120))
    c = _dixiemes(11, 49)
    b = diviseur + c
    q = random.randint(2, 12 + 3 * rang)
    a = diviseur * q
    expr = f"{_t(a)} ÷ ({_t(b)} {MOINS} {_t(c)})"
    return expr, q, _chaine(expr, f"{_t(a)} ÷ {_t(diviseur)}", _fr(q))


def div_n5_g4(rang):
    """[a ÷ d + b] × k"""
    diviseur = random.choice((20, 25, 40, 50))
    q = random.randint(3, 10 + 2 * rang)
    a = diviseur * q
    b = random.randint(2, 9)
    k = random.randint(2, 5)
    s = q + b
    expr = f"[{_t(a)} ÷ {_t(diviseur)} + {b}] × {k}"
    return expr, s * k, _chaine(expr, f"[{q} + {b}] × {k}", f"{s} × {k}", _fr(s * k))


def div_n5_g5(rang):
    """(a + b) ÷ [c − d], le crochet est décimal"""
    diviseur = random.choice((50, 150, 250, 120, 40))
    d = _dixiemes(11, 49)
    c = diviseur + d
    while True:
        q = random.randint(2, 10 + 2 * rang)
        total = diviseur * q
        a = _dixiemes(11, max(12, total // 10 - 11))
        b = total - a
        if b > 0:
            break
    expr = f"({_t(a)} + {_t(b)}) ÷ [{_t(c)} {MOINS} {_t(d)}]"
    return expr, q, _chaine(expr, f"{_t(total)} ÷ {_t(diviseur)}", _fr(q))


# ---------------------------------------------------------------------------
# D. Division euclidienne, multiples et diviseurs (reste jamais nul)
# ---------------------------------------------------------------------------

def euc_n1_g4(rang):
    """division euclidienne d'un nombre à 3 chiffres par 10"""
    while True:
        n = random.randint(101, 999)
        if n % 10:
            return _division(n, 10)


def euc_n1_g5(rang):
    """plus petit multiple de 3 ou de 4 plus grand qu'un nombre"""
    k = random.choice((3, 4))
    while True:
        n = random.randint(20, 80 + 20 * rang)
        if n % k:
            break
    m = (n // k + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {_fr(n)}"
    correction = (f"{_fr(m)} = {k} × {_fr(m // k)} : c'est un multiple de {k}, "
                  f"et c'est le premier après {_fr(n)}. Réponse : {_fr(m)}.")
    return expr, m, correction


def euc_n2_g5(rang):
    """le dividende finit par un zéro (piège : le reste n'est pas 0)"""
    while True:
        d = random.randint(3, 9)
        n = random.randint(11, 99) * 10
        if n % d:
            return _division(n, d)


def euc_n3_g4(rang):
    """plus petit chiffre manquant pour être divisible par 3"""
    while True:
        chiffres = [random.randint(1, 9)] + [random.randint(0, 9) for _ in range(2 + rang // 2)]
        place = random.randint(1, len(chiffres) - 1)
        connus = sum(c for i, c in enumerate(chiffres) if i != place)
        if connus % 3:
            break
    x = 3 - connus % 3
    affiche = "".join("■" if i == place else str(c) for i, c in enumerate(chiffres))
    complet = "".join(str(x) if i == place else str(c) for i, c in enumerate(chiffres))
    somme = " + ".join(str(x) if i == place else str(c) for i, c in enumerate(chiffres))
    expr = (f"Le plus petit chiffre à écrire à la place de ■ pour que {affiche} "
            f"soit divisible par 3")
    correction = (f"Avec 0, la somme des chiffres vaut {connus}, qui n'est pas un multiple "
                  f"de 3. Avec {x} : {somme} = {connus + x}, un multiple de 3, donc "
                  f"{_fr(int(complet))} est divisible par 3. Réponse : {x}.")
    if x == 2:
        correction = correction.replace(
            f"Avec {x} :", f"Avec 1, on obtient {connus + 1}, pas un multiple de 3. Avec {x} :")
    return expr, x, correction


def euc_n3_g5(rang):
    """plus petit multiple d'un nombre à deux chiffres plus grand qu'un nombre"""
    k = random.randint(11, 25)
    while True:
        n = random.randint(100, 300 + 100 * rang)
        if n % k:
            break
    m = (n // k + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {_fr(n)}"
    correction = (f"{k} × {_fr(m // k - 1)} = {_fr(m - k)}, trop petit ; "
                  f"{k} × {_fr(m // k)} = {_fr(m)}. Réponse : {_fr(m)}.")
    return expr, m, correction


def euc_n4_g4(rang):
    """division euclidienne d'un nombre à 4 chiffres par 12, 15, 20, 25, 30 ou 50"""
    d = random.choice((12, 15, 20, 25, 30, 50))
    while True:
        n = random.randint(1000, 4999 + 1000 * rang)
        if n % d:
            return _division(n, d)


PAIRES_DIVISIBLES = ((2, 9), (3, 5), (4, 5), (2, 7), (3, 4), (4, 9), (5, 9))


def euc_n4_g5(rang):
    """plus grand nombre plus petit qu'un nombre donné, divisible par a et par b"""
    a, b = random.choice(PAIRES_DIVISIBLES)
    k = a * b
    while True:
        n = random.randint(200, 999 + 500 * rang)
        if n % k:
            break
    m = (n // k) * k
    expr = f"Le plus grand nombre plus petit que {_fr(n)}, divisible par {a} et par {b}"
    correction = (f"Un nombre divisible par {a} et par {b} est un multiple de {k}. "
                  f"{k} × {_fr(m // k)} = {_fr(m)} et {k} × {_fr(m // k + 1)} = "
                  f"{_fr(m + k)}, trop grand. Réponse : {_fr(m)}.")
    return expr, m, correction


def euc_n5_g5(rang):
    """plus petit multiple commun, autre que 0, à trois nombres"""
    while True:
        a, b, c = sorted(random.sample(range(2, 16), 3))
        m = _ppcm(_ppcm(a, b), c)
        # Ni trop grand pour un calcul mental, ni égal au plus grand des trois.
        if m <= 120 and m != c:
            break
    grand = max(a, b, c)
    multiples = ", ".join(_fr(grand * k) for k in range(1, m // grand + 1))
    expr = f"Le plus petit multiple commun, autre que 0, à {a}, {b} et {c}"
    correction = (f"Multiples de {grand} : {multiples}. Le premier qui est aussi "
                  f"un multiple des deux autres nombres est {_fr(m)}. Réponse : {_fr(m)}.")
    return expr, m, correction


# ---------------------------------------------------------------------------
# E. Distributivité simple (nombres seulement, aucun point à remplir)
# ---------------------------------------------------------------------------

def dis_n1_g4(rang):
    """k × 11, k à deux chiffres"""
    k = random.randint(12, 60 + 10 * rang)
    expr = f"{k} × 11"
    return expr, k * 11, _chaine(expr, f"{k} × 10 + {k} × 1", f"{k * 10} + {k}", _fr(k * 11))


def dis_n1_g5(rang):
    """k × 102 ou k × 98"""
    k = random.randint(6, 30 + 10 * rang)
    if random.random() < 0.5:
        expr = f"{k} × 102"
        return expr, k * 102, _chaine(expr, f"{k} × 100 + {k} × 2",
                                      f"{_fr(k * 100)} + {k * 2}", _fr(k * 102))
    expr = f"{k} × 98"
    return expr, k * 98, _chaine(expr, f"{k} × 100 {MOINS} {k} × 2",
                                 f"{_fr(k * 100)} {MOINS} {k * 2}", _fr(k * 98))


def dis_n2_g4(rang):
    """k × 999"""
    k = random.randint(3, 40 + 10 * rang)
    expr = f"{k} × 999"
    return expr, k * 999, _chaine(expr, f"{k} × 1 000 {MOINS} {k} × 1",
                                  f"{_fr(k * 1000)} {MOINS} {k}", _fr(k * 999))


def dis_n2_g5(rang):
    """a × 99 + a (piège : a = a × 1)"""
    a = random.randint(12, 60 + 15 * rang)
    expr = f"{a} × 99 + {a}"
    return expr, a * 100, _chaine(expr, f"{a} × 99 + {a} × 1", f"{a} × (99 + 1)",
                                  f"{a} × 100", _fr(a * 100))


def dis_n3_g4(rang):
    """d × 11, d décimal"""
    d = _dixiemes(11, 99 + 30 * rang)
    expr = f"{_t(d)} × 11"
    return expr, _c(d * 11), _chaine(expr, f"{_t(d)} × 10 + {_t(d)} × 1",
                                     f"{_t(d * 10)} + {_t(d)}", _t(d * 11))


def dis_n3_g5(rang):
    """d × a − d × b avec a − b = 1, d décimal"""
    d = _dixiemes(11, 99 + 20 * rang)
    b = random.randint(2, 12)
    a = b + 1
    expr = f"{_t(d)} × {a} {MOINS} {_t(d)} × {b}"
    return expr, _c(d), _chaine(expr, f"{_t(d)} × ({a} {MOINS} {b})", f"{_t(d)} × 1", _t(d))


def dis_n4_g4(rang):
    """d × a − d × b avec a − b = 10, d décimal"""
    d = _dixiemes(11, 99 + 20 * rang)
    b = random.randint(2, 9)
    a = b + 10
    expr = f"{_t(d)} × {a} {MOINS} {_t(d)} × {b}"
    return expr, _c(d * 10), _chaine(expr, f"{_t(d)} × ({a} {MOINS} {b})",
                                     f"{_t(d)} × 10", _t(d * 10))


def dis_n4_g5(rang):
    """k × a + k × b − k × c avec a + b − c = 10 ou 100"""
    k = random.randint(12, 49 + 10 * rang)
    cible = random.choice((10, 100))
    c = random.randint(2, 9) if cible == 10 else random.randint(5, 30)
    a = random.randint(2, cible + c - 2)
    b = cible + c - a
    expr = f"{k} × {a} + {k} × {b} {MOINS} {k} × {c}"
    return expr, k * cible, _chaine(expr, f"{k} × ({a} + {b} {MOINS} {c})",
                                    f"{k} × {cible}", _fr(k * cible))


def dis_n5_g4(rang):
    """d × a + d × b + d × c avec a + b + c = 10, décimaux"""
    d = _dixiemes(11, 99 + 20 * rang)
    while True:
        a, b = _dixiemes(11, 49), _dixiemes(11, 39)
        c = 1000 - a - b
        if c > 0 and c % 100:
            break
    expr = f"{_t(d)} × {_t(a)} + {_t(d)} × {_t(b)} + {_t(d)} × {_t(c)}"
    return expr, _c(d * 10), _chaine(expr, f"{_t(d)} × ({_t(a)} + {_t(b)} + {_t(c)})",
                                     f"{_t(d)} × 10", _t(d * 10))


def dis_n5_g5(rang):
    """d × a + d × b − d avec a + b − 1 = 10, décimaux"""
    d = _dixiemes(11, 99 + 20 * rang)
    a = _dixiemes(11, 89)
    b = 1100 - a
    expr = f"{_t(d)} × {_t(a)} + {_t(d)} × {_t(b)} {MOINS} {_t(d)}"
    return expr, _c(d * 10), _chaine(expr, f"{_t(d)} × ({_t(a)} + {_t(b)} {MOINS} 1)",
                                     f"{_t(d)} × 10", _t(d * 10))


# ---------------------------------------------------------------------------
# F. Problèmes N6 : raisonnements nouveaux, 4 questions, une case par question
# ---------------------------------------------------------------------------

@_reponses_distinctes
def pri_n6_p4():
    """Tournoi : points des victoires et des nuls, puis points manquants."""
    n = random.randint(10, 20)
    v = random.randint(3, n - 5)
    d = random.randint(2, n - v - 2)
    defaites = n - v - d
    pv = 3 * v
    total = pv + d
    objectif = total + random.randint(2, 12)
    nom = random.choice(("Les Aigles", "Le FC Vallée", "Les Lynx", "L'Étoile du Sud"))
    enonce = (
        f"Dans un championnat, une victoire rapporte 3 points, un match nul 1 point "
        f"et une défaite 0 point. L'équipe « {nom} » a joué {n} matchs : "
        f"{v} victoires, {d} matchs nuls, et des défaites.\n\n"
        f"Pour se qualifier, il faut au moins {objectif} points.\n\n"
        f"1. Combien de matchs l'équipe a-t-elle perdus ?\n"
        f"2. Combien de points les victoires rapportent-elles ?\n"
        f"3. Combien de points l'équipe a-t-elle en tout ?\n"
        f"4. Combien de points lui manque-t-il pour se qualifier ?"
    )
    correction = (
        f"1. Défaites : {n} {MOINS} {v} {MOINS} {d} = {defaites} matchs.\n\n"
        f"2. Points des victoires : 3 × {v} = {pv} points.\n\n"
        f"3. Total : {pv} + {d} = {total} points.\n"
        f"En une seule expression : 3 × {v} + 1 × {d} = {total} points.\n\n"
        f"4. Points manquants : {objectif} {MOINS} {total} = {objectif - total} points."
    )
    champs = [
        _champ(1, "Matchs perdus", defaites, "matchs"),
        _champ(2, "Points des victoires", pv, "points"),
        _champ(3, "Points en tout", total, "points"),
        _champ(4, "Points manquants", objectif - total, "points"),
    ]
    return enonce, correction, champs


@_reponses_distinctes
def pri_n6_p5():
    """Spectacle : recette (adultes et enfants), puis la part reversée."""
    while True:
        pa = random.randint(8, 15)
        pe = random.randint(4, pa - 2)
        na = random.randint(40, 150)
        ne = random.randint(30, 120)
        ra, re_ = na * pa, ne * pe
        total = ra + re_
        if total % 4 == 0:
            break
    enonce = (
        f"Pour son spectacle, une école vend {na} billets adultes à {pa} € "
        f"et {ne} billets enfants à {pe} €.\n\n"
        f"Elle reverse le quart de la recette totale à une association.\n\n"
        f"1. Combien rapportent les billets adultes ?\n"
        f"2. Combien rapportent les billets enfants ?\n"
        f"3. Quelle est la recette totale ?\n"
        f"4. Combien l'école reverse-t-elle à l'association ?"
    )
    correction = (
        f"1. Billets adultes : {na} × {pa} = {_fr(ra)} €.\n\n"
        f"2. Billets enfants : {ne} × {pe} = {_fr(re_)} €.\n\n"
        f"3. Recette totale : {_fr(ra)} + {_fr(re_)} = {_fr(total)} €.\n"
        f"En une seule expression : {na} × {pa} + {ne} × {pe} = {_fr(total)} €.\n\n"
        f"4. Part reversée : {_fr(total)} ÷ 4 = {_fr(total // 4)} €."
    )
    champs = [
        _champ(1, "Recette des billets adultes", ra),
        _champ(2, "Recette des billets enfants", re_),
        _champ(3, "Recette totale", total),
        _champ(4, "Part reversée", total // 4),
    ]
    return enonce, correction, champs


@_reponses_distinctes
def dec_n6_p4():
    """Clôture d'un jardin : demi-périmètre, périmètre, grillage, prix."""
    longueur = _dixiemes(81, 199)
    largeur = _dixiemes(41, longueur // 10 - 10)
    demi = longueur + largeur
    perimetre = 2 * demi
    portail = random.choice((100, 150, 200))
    grillage = perimetre - portail
    prix = random.randint(3, 9)
    cout = grillage * prix
    enonce = (
        f"Un jardin rectangulaire mesure {_t(longueur)} m de long et {_t(largeur)} m "
        f"de large. On veut le clôturer avec du grillage, sauf l'entrée, où l'on met "
        f"un portail de {_t(portail)} m.\n\n"
        f"Le grillage coûte {prix} € le mètre.\n\n"
        f"1. Combien mesurent ensemble la longueur et la largeur ?\n"
        f"2. Quel est le périmètre du jardin ?\n"
        f"3. Quelle longueur de grillage faut-il ?\n"
        f"4. Combien coûte le grillage ?"
    )
    correction = (
        f"1. Longueur + largeur : {_t(longueur)} + {_t(largeur)} = {_t(demi)} m.\n\n"
        f"2. Périmètre : 2 × {_t(demi)} = {_t(perimetre)} m.\n\n"
        f"3. Grillage : {_t(perimetre)} {MOINS} {_t(portail)} = {_t(grillage)} m.\n\n"
        f"4. Prix : {_t(grillage)} × {prix} = {_eu(cout)} €."
    )
    champs = [
        _champ(1, "Longueur et largeur ensemble", _c(demi), "m"),
        _champ(2, "Périmètre", _c(perimetre), "m"),
        _champ(3, "Longueur de grillage", _c(grillage), "m"),
        _champ(4, "Prix du grillage", _c(cout)),
    ]
    return enonce, correction, champs


@_reponses_distinctes
def dec_n6_p5():
    """Plein d'essence : prix d'un plein, du mois, autre station, économie."""
    litres = random.randint(35, 60)
    prix = random.randint(165, 199)
    nb = random.randint(2, 4)
    remise = random.randint(3, 12)
    plein = litres * prix
    mois = nb * plein
    autre = prix - remise
    economie = litres * remise
    enonce = (
        f"Le réservoir de la voiture de Malik contient {litres} L. "
        f"À la station du village, le litre d'essence coûte {_eu(prix)} €. "
        f"Malik fait {nb} pleins par mois.\n\n"
        f"Dans une station plus éloignée, le litre coûte {remise} centimes de moins.\n\n"
        f"1. Combien coûte un plein à la station du village ?\n"
        f"2. Combien Malik dépense-t-il par mois pour ses pleins au village ?\n"
        f"3. Quel est le prix d'un litre dans la station éloignée ?\n"
        f"4. Combien Malik économiserait-il sur un plein dans la station éloignée ?"
    )
    correction = (
        f"1. Un plein : {litres} × {_eu(prix)} = {_eu(plein)} €.\n\n"
        f"2. Par mois : {nb} × {_eu(plein)} = {_eu(mois)} €.\n\n"
        f"3. Prix d'un litre : {_eu(prix)} {MOINS} {_eu(remise)} = {_eu(autre)} €.\n\n"
        f"4. Économie sur un plein : {litres} × {_eu(remise)} = {_eu(economie)} €."
    )
    champs = [
        _champ(1, "Prix d'un plein", _c(plein)),
        _champ(2, "Dépense du mois", _c(mois)),
        _champ(3, "Prix d'un litre, station éloignée", _c(autre)),
        _champ(4, "Économie sur un plein", _c(economie)),
    ]
    return enonce, correction, champs


@_reponses_distinctes
def div_n6_p4():
    """Recette de cuisine : quantités par personne, pour d'autres personnes, nombre de recettes."""
    plat = random.choice(("des crêpes", "des pancakes", "un gâteau", "des gaufres"))
    n = random.choice((4, 5, 8))
    autres = random.choice([k for k in (2, 3, 6, 7, 9, 10) if k != n])
    farine_p = random.randint(1, 6) * 5     # kg par personne, en centièmes
    lait_p = random.randint(2, 8) * 5       # L par personne, en centièmes
    farine = farine_p * n
    lait = lait_p * n
    besoin = autres * farine_p
    fois = random.randint(2, 6)
    sac = fois * farine
    enonce = (
        f"Pour faire {plat} pour {n} personnes, il faut {_t(farine)} kg de farine "
        f"et {_t(lait)} L de lait.\n\n"
        f"1. Quelle quantité de farine faut-il par personne ?\n"
        f"2. Quelle quantité de lait faut-il par personne ?\n"
        f"3. Quelle quantité de farine faut-il pour {autres} personnes ?\n"
        f"4. Avec un sac de {_t(sac)} kg de farine, combien de fois peut-on faire "
        f"la recette pour {n} personnes ?"
    )
    correction = (
        f"1. Farine par personne : {_t(farine)} ÷ {n} = {_t(farine_p)} kg.\n\n"
        f"2. Lait par personne : {_t(lait)} ÷ {n} = {_t(lait_p)} L.\n\n"
        f"3. Farine pour {autres} personnes : {autres} × {_t(farine_p)} = {_t(besoin)} kg.\n\n"
        f"4. Nombre de recettes : {_t(sac)} ÷ {_t(farine)} = {fois} fois."
    )
    champs = [
        _champ(1, "Farine par personne", _c(farine_p), "kg"),
        _champ(2, "Lait par personne", _c(lait_p), "L"),
        _champ(3, f"Farine pour {autres} personnes", _c(besoin), "kg"),
        _champ(4, "Nombre de recettes", fois, ""),
    ]
    return enonce, correction, champs


@_reponses_distinctes
def div_n6_p5():
    """Trajet à vélo : distance en une heure, puis durées d'autres trajets."""
    duree = random.choice((50, 150, 250))           # en centièmes d'heure : 0,5 h, 1,5 h, 2,5 h
    vitesse = random.choice((12, 14, 15, 16, 18, 20))
    distance = vitesse * duree                      # km, en centièmes
    heures = random.randint(2, 4)
    # Jamais le trajet de l'énoncé : sa durée est déjà donnée.
    autre = vitesse * random.choice([t for t in (50, 150, 250, 350, 450) if t != duree])
    t_autre = autre // vitesse
    semaine = random.randint(3, 5)
    enonce = (
        f"Léa parcourt {_t(distance)} km à vélo en {_t(duree)} h, toujours à la même "
        f"allure.\n\n"
        f"1. Quelle distance parcourt-elle en 1 h ?\n"
        f"2. Quelle distance parcourt-elle en {heures} h ?\n"
        f"3. Combien de temps, en heures, lui faut-il pour parcourir {_t(autre)} km ?\n"
        f"4. Elle fait le trajet de {_t(distance)} km {semaine} fois dans la semaine. "
        f"Combien d'heures roule-t-elle en tout ?"
    )
    correction = (
        f"1. Distance en 1 h : {_t(distance)} ÷ {_t(duree)} = {vitesse} km.\n\n"
        f"2. Distance en {heures} h : {heures} × {vitesse} = {heures * vitesse} km.\n\n"
        f"3. Temps : {_t(autre)} ÷ {vitesse} = {_t(t_autre)} h.\n\n"
        f"4. Temps de la semaine : {semaine} × {_t(duree)} = {_t(semaine * duree)} h."
    )
    champs = [
        _champ(1, "Distance en 1 h", vitesse, "km"),
        _champ(2, f"Distance en {heures} h", heures * vitesse, "km"),
        _champ(3, "Temps du trajet", _c(t_autre), "h"),
        _champ(4, "Temps de la semaine", _c(semaine * duree), "h"),
    ]
    return enonce, correction, champs


# ---------------------------------------------------------------------------
# Nouveaux modèles, par partie et par niveau (identifiants à la suite des
# existants). Problèmes N6 : 2 nouveaux en Priorités, Décimaux et Division.
# ---------------------------------------------------------------------------

NOUVEAUX_CALCULS = {
    "PRI": {
        1: {"N1-PRI-G4": pri_n1_g4, "N1-PRI-G5": pri_n1_g5},
        2: {"N2-PRI-G4": pri_n2_g4, "N2-PRI-G5": pri_n2_g5},
        3: {"N3-PRI-G4": pri_n3_g4, "N3-PRI-G5": pri_n3_g5},
        4: {"N4-PRI-G4": pri_n4_g4, "N4-PRI-G5": pri_n4_g5},
        5: {"N5-PRI-G4": pri_n5_g4, "N5-PRI-G5": pri_n5_g5},
    },
    "DEC": {
        1: {"N1-DEC-G4": dec_n1_g4, "N1-DEC-G5": dec_n1_g5},
        2: {"N2-DEC-G5": dec_n2_g5, "N2-DEC-G6": dec_n2_g6},
        3: {"N3-DEC-G4": dec_n3_g4, "N3-DEC-G5": dec_n3_g5},
        4: {"N4-DEC-G4": dec_n4_g4, "N4-DEC-G5": dec_n4_g5},
        5: {"N5-DEC-G4": dec_n5_g4, "N5-DEC-G5": dec_n5_g5},
    },
    "DIV": {
        1: {"N1-DIV-G4": div_n1_g4, "N1-DIV-G5": div_n1_g5},
        2: {"N2-DIV-G4": div_n2_g4},
        3: {"N3-DIV-G4": div_n3_g4, "N3-DIV-G5": div_n3_g5},
        4: {"N4-DIV-G4": div_n4_g4, "N4-DIV-G5": div_n4_g5},
        5: {"N5-DIV-G4": div_n5_g4, "N5-DIV-G5": div_n5_g5},
    },
    "EUC": {
        1: {"N1-EUC-G4": euc_n1_g4, "N1-EUC-G5": euc_n1_g5},
        2: {"N2-EUC-G5": euc_n2_g5},
        3: {"N3-EUC-G4": euc_n3_g4, "N3-EUC-G5": euc_n3_g5},
        4: {"N4-EUC-G4": euc_n4_g4, "N4-EUC-G5": euc_n4_g5},
        5: {"N5-EUC-G5": euc_n5_g5},
    },
    "DIS": {
        1: {"N1-DIS-G4": dis_n1_g4, "N1-DIS-G5": dis_n1_g5},
        2: {"N2-DIS-G4": dis_n2_g4, "N2-DIS-G5": dis_n2_g5},
        3: {"N3-DIS-G4": dis_n3_g4, "N3-DIS-G5": dis_n3_g5},
        4: {"N4-DIS-G4": dis_n4_g4, "N4-DIS-G5": dis_n4_g5},
        5: {"N5-DIS-G4": dis_n5_g4, "N5-DIS-G5": dis_n5_g5},
    },
}

NOUVEAUX_PROBLEMES = {
    "PRI": {"N6-PRI-P4": pri_n6_p4, "N6-PRI-P5": pri_n6_p5},
    "DEC": {"N6-DEC-P4": dec_n6_p4, "N6-DEC-P5": dec_n6_p5},
    "DIV": {"N6-DIV-P4": div_n6_p4, "N6-DIV-P5": div_n6_p5},
}


# Branchement dans banque_n1_n6 (voir _brancher_enrichissement).
import banque_n1_n6 as _banque  # noqa: E402

_banque._brancher_enrichissement(sys.modules[__name__])
