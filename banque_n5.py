"""MathiCap - niveau N5 du chapitre 1 (plan validé par Amor le 18/12/2026).

Sur le modèle du N4, plus difficile :
- chaque exercice de calcul : 2 calculs, 1 question à trou (5 opérations, sous
  les 3 formes du N4, à tour de rôle) et 1 question « erreur à corriger » ou
  « comparer » ;
- hors trou, 5 ou 6 opérations par question, avec des crochets ;
- Distributivité : les 3 modèles plus faciles que le N3 (écart E5) sont
  retirés ; développer deux produits, factoriser, décomposer ;
- Division euclidienne : diviseur commun de nombres plus grands, nombre
  divisible par trois nombres dont deux ont un diviseur commun (bornes
  variées), reste imposé par deux diviseurs à 2 chiffres ayant un diviseur
  commun (bornes variées), grande division.
Les corrections des nouveaux calculs se font une opération à la fois, dans
l'ordre des priorités (crochets et parenthèses, puis × et ÷, puis + et −).
"""
import random
import re
from fractions import Fraction
from math import gcd

from banque_n4 import MOINS, _PRENOMS, _d, _fr, _num, _ok

# ---------------------------------------------------------------------------
# Calcul pas à pas : une opération par étape, dans l'ordre des priorités
# ---------------------------------------------------------------------------
_OUVRANTES = {"(": ")", "[": "]"}


def _jetons(texte):
    t = texte.replace("\u00a0", "").replace("\u202f", "")
    t = re.sub(r"(?<=\d) (?=\d{3})", "", t)
    jetons = []
    for m in re.finditer(r"\d+(?:,\d+)?|[+×÷()\[\]−]", t):
        j = m[0]
        jetons.append(Fraction(j.replace(",", ".")) if j[0].isdigit() else j)
    return jetons


def _ecrire(jetons):
    morceaux = []
    for j in jetons:
        if isinstance(j, Fraction):
            morceaux.append(_fr(j))
        elif j in "([":
            morceaux.append(j)
        elif j in ")]":
            morceaux.append(j)
        else:
            morceaux.append(f" {j} ")
    texte = "".join(morceaux)
    return texte


def _operer(a, op, b):
    return {"+": a + b, MOINS: a - b, "×": a * b, "÷": a / b}[op]


def _une_operation(seq):
    """Fait une opération dans une suite sans groupe (nombre op nombre …)."""
    for groupe in (("×", "÷"), ("+", MOINS)):
        for i in range(1, len(seq), 2):
            if seq[i] in groupe:
                v = _operer(seq[i - 1], seq[i], seq[i + 1])
                return seq[:i - 1] + [v] + seq[i + 2:], v
    raise ValueError(seq)


def etapes(texte):
    """Liste des écritures successives, et valeurs intermédiaires."""
    jetons = _jetons(texte)
    ecritures, valeurs = [_ecrire(jetons)], []
    while len(jetons) > 1:
        fermante = next((i for i, j in enumerate(jetons) if j in (")", "]")), None)
        if fermante is None:
            jetons, v = _une_operation(jetons)
        else:
            ouvrante = max(i for i in range(fermante) if jetons[i] in _OUVRANTES)
            dedans, v = _une_operation(jetons[ouvrante + 1:fermante])
            if len(dedans) == 1:
                jetons = jetons[:ouvrante] + dedans + jetons[fermante + 1:]
            else:
                jetons = jetons[:ouvrante + 1] + dedans + jetons[fermante:]
        valeurs.append(v)
        ecritures.append(_ecrire(jetons))
    return ecritures, valeurs


def valeur(texte):
    return etapes(texte)[1][-1]


def operations(texte):
    return len(re.findall(r"[+−×÷]", texte))


def _valide(texte):
    """Toutes les valeurs intermédiaires positives, au plus 2 décimales."""
    try:
        _, valeurs = etapes(texte)
    except ZeroDivisionError:
        return False
    return bool(valeurs) and _ok(*valeurs)


def _calcul(texte):
    ecritures, valeurs = etapes(texte)
    return texte, _num(valeurs[-1]), " = ".join(ecritures)


def _tirer(fabrique):
    """Tire des nombres jusqu'à un calcul valide (5 ou 6 opérations)."""
    while True:
        texte = fabrique()
        if texte and _valide(texte) and operations(texte) in (5, 6):
            return _calcul(texte)


def _dec1():
    while True:
        n = random.randint(11, 99)
        if n % 10:
            return _fr(Fraction(n, 10))


def _dec2():
    while True:
        n = random.randint(101, 999)
        if n % 10:
            return _fr(Fraction(n, 100))


def _e(a, b):
    return str(random.randint(a, b))


_DIVISEURS = ("0,2", "0,4", "0,5", "0,25", "2,5", "1,5", "0,8")

# ---------------------------------------------------------------------------
# Calculs directs (5 ou 6 opérations, crochets)
# ---------------------------------------------------------------------------


def dec5_g6(rang):
    """a × [b − (c + d)] + e × f"""
    return _tirer(lambda: f"{_e(2, 6)} × [{_e(12, 30)} {MOINS} ({_dec1()} + {_dec1()})] + "
                          f"{_dec1()} × {_e(2, 5)}")


def dec5_g7(rang):
    """[a + b × (c − d)] × e − f"""
    return _tirer(lambda: f"[{_dec1()} + {_e(2, 6)} × ({_e(8, 15)} {MOINS} {_dec1()})] × "
                          f"{_e(2, 4)} {MOINS} {_dec2()}")


def div5_g6(rang):
    """[a ÷ d1 + b] × c − e ÷ d2"""
    def f():
        d1, d2 = random.sample(_DIVISEURS, 2)
        a = _fr(Fraction(d1.replace(",", ".")) * random.randint(3, 20))
        e = _fr(Fraction(d2.replace(",", ".")) * random.randint(2, 12))
        return f"[{a} ÷ {d1} + {_dec1()}] × {_e(2, 5)} {MOINS} {e} ÷ {d2}"
    return _tirer(f)


def div5_g7(rang):
    """(a + b) ÷ d − [c − e ÷ d2]"""
    def f():
        d1, d2 = random.sample(_DIVISEURS, 2)
        s = Fraction(d1.replace(",", ".")) * random.randint(10, 40)
        a = Fraction(random.randint(1, max(1, int(s * 10) - 1)), 10)
        b = s - a
        if b <= 0:
            return None
        e = _fr(Fraction(d2.replace(",", ".")) * random.randint(2, 10))
        return f"({_fr(a)} + {_fr(b)}) ÷ {d1} {MOINS} [{_e(20, 40)} {MOINS} {e} ÷ {d2}]"
    return _tirer(f)


def pri5_g6(rang):
    """a − [b × (c + d) − e ÷ f]"""
    def f():
        g = random.randint(2, 6)
        return (f"{_e(40, 99)} {MOINS} [{_e(2, 6)} × ({_e(2, 9)} + {_e(2, 9)}) {MOINS} "
                f"{g * random.randint(2, 9)} ÷ {g}]")
    return _tirer(f)


def pri5_g7(rang):
    """[a + b × (c − d)] ÷ e + f"""
    def f():
        e = random.randint(2, 5)
        b, c, d = random.randint(2, 6), random.randint(8, 15), random.randint(1, 6)
        reste = (b * (c - d)) % e
        a = e * random.randint(1, 8) + (e - reste) % e
        return f"[{a} + {b} × ({c} {MOINS} {d})] ÷ {e} + {_e(2, 20)}"
    return _tirer(f)


def pri5_g8(rang):
    """a × [b + (c − d) × e] − f × g (6 opérations)"""
    return _tirer(lambda: f"{_e(2, 5)} × [{_e(3, 15)} + ({_e(9, 15)} {MOINS} {_e(2, 8)}) × "
                          f"{_e(2, 5)}] {MOINS} {_e(2, 9)} × {_e(2, 9)}")


def pri5_phrase(rang):
    """phrase à traduire, 5 opérations, avec crochets"""
    while True:
        a, c = random.randint(2, 6), random.randint(2, 5)
        b = random.randint(30, 99)
        d, e = random.randint(2, 6), random.randint(2, 6)
        f = _dec1()
        expr = f"{a} × [{b} {MOINS} {c} × ({d} + {e})] + {f}"
        if d != e and _valide(expr):
            break
    phrase = (f"le produit de {a} par la différence entre {b} et le produit de {c} par la "
              f"somme de {d} et {e}, auquel on ajoute {f}")
    texte, v, chaine = _calcul(expr)
    return (f"Calcule {phrase}", v,
            f"On traduit la phrase en calcul : {expr}. Puis on calcule : {chaine}. "
            f"Réponse : {_fr(Fraction(str(v)))}.")


def dis5_developper(rang):
    """a × (b + c) − d × (e − f), avec des décimaux : on développe (5 opérations)"""
    while True:
        k1 = random.choice(("2,5", "1,5", "0,5", "1,2", "4"))
        k2 = random.choice(("2", "3", "0,5", "1,5"))
        b, c = random.randint(4, 20), _dec1()
        e, f = random.randint(4, 12), _dec1()
        expr = f"{k1} × ({b} + {c}) {MOINS} {k2} × ({e} {MOINS} {f})"
        if _valide(expr):
            break
    developpe = f"{k1} × {b} + {k1} × {c} {MOINS} ({k2} × {e} {MOINS} {k2} × {f})"
    v1 = valeur(f"{k1} × ({b} + {c})")
    v2 = valeur(f"{k2} × ({e} {MOINS} {f})")
    v = v1 - v2
    return expr, _num(v), (f"On développe chaque produit : {expr} = {developpe} = "
                           f"{_fr(valeur(f'{k1} × {b}'))} + {_fr(valeur(f'{k1} × {c}'))} {MOINS} "
                           f"({_fr(valeur(f'{k2} × {e}'))} {MOINS} {_fr(valeur(f'{k2} × {f}'))}) = "
                           f"{_fr(v1)} {MOINS} {_fr(v2)} = {_fr(v)}")


def dis5_factoriser(rang):
    """k × a + k × b − k × c + d avec a + b − c = 10 ou 100 (6 opérations)"""
    while True:
        k = _dec1()
        total = random.choice((10, 100))
        c = random.randint(2, total // 2)
        a = random.randint(2, total - 2)
        b = total + c - a
        d = random.randint(2, 30)
        if b > 1 and len({a, b, c}) == 3:
            break
    expr = f"{k} × {a} + {k} × {b} {MOINS} {k} × {c} + {d}"
    kk = Fraction(k.replace(",", "."))
    v = kk * total + d
    return expr, _num(v), (f"On met {k} en facteur : {expr} = {k} × ({a} + {b} {MOINS} {c}) + {d} "
                           f"= {k} × {total} + {d} = {_fr(kk * total)} + {d} = {_fr(v)}")


def dis5_decomposer(rang):
    """a × 9,9 + b × 10,1 − c × 0,99 : décomposer trois facteurs (5 opérations)"""
    import banque_n4 as n4
    while True:
        a, b, c = random.sample(range(12, 90), 3)
        f1, f2, f3 = (Fraction(99, 10), Fraction(101, 10), Fraction(99, 100))
        v = a * f1 + b * f2 - c * f3
        if _ok(v, a * f1 + b * f2 - c * f3):
            break
    expr = f"{a} × {_fr(f1)} + {b} × {_fr(f2)} {MOINS} {c} × {_fr(f3)}"
    d1, c1 = n4._decomposer(a, f1)
    d2, c2 = n4._decomposer(b, f2)
    d3, c3 = n4._decomposer(c, f3)
    return expr, _num(v), (f"On décompose chaque facteur décimal : {expr} = {d1} + {d2} {MOINS} "
                           f"({d3}) = {c1} + {c2} {MOINS} ({c3}) = {_fr(a * f1)} + {_fr(b * f2)} "
                           f"{MOINS} {_fr(c * f3)} = {_fr(v)}")


# ---------------------------------------------------------------------------
# Styles B (erreur à corriger) et C (comparer), 5 opérations, crochets
# ---------------------------------------------------------------------------

def _erreur(expr, faux_texte, explication):
    """`faux_texte` : le calcul fait par l'élève fictif ; la correction le
    montre étape par étape (relecture externe du 19/12/2026, choix d'Amor)."""
    prenom = random.choice(_PRENOMS)
    _, bon, chaine = _calcul(expr)
    faux = valeur(faux_texte)
    return (f"{prenom} a calculé {expr} et a trouvé {_fr(faux)}. Quel est le bon résultat ?",
            bon, f"{prenom} {explication} Son calcul : {_calcul(faux_texte)[2]}. "
                 f"Le bon calcul : {chaine}. Réponse : {_fr(valeur(expr))}.")


def _erreur_gauche_droite(nombres):
    """a + b × [c − (d + e)] − f ; erreur : (a + b) × […] − f"""
    while True:
        a, b, c, d, e, f = nombres()
        expr = f"{a} + {b} × [{c} {MOINS} ({d} + {e})] {MOINS} {f}"
        faux_texte = f"({a} + {b}) × [{c} {MOINS} ({d} + {e})] {MOINS} {f}"
        if _valide(expr) and _valide(faux_texte) and valeur(expr) != valeur(faux_texte):
            # Le calcul de l'élève est montré avec le crochet déjà calculé,
            # comme le dit l'explication.
            crochet = _fr(valeur(f"{c} {MOINS} ({d} + {e})"))
            return _erreur(expr, f"({a} + {b}) × {crochet} {MOINS} {f}",
                           "a bien calculé le crochet, puis a fait l'addition avant la "
                           "multiplication.")


def erreur5_dec(rang):
    return _erreur_gauche_droite(lambda: (_dec1(), _e(2, 5), _e(12, 25), _dec1(), _dec1(), _dec1()))


def erreur5_pri(rang):
    return _erreur_gauche_droite(lambda: (_e(5, 30), _e(2, 6), _e(15, 30), _e(2, 6), _e(2, 6),
                                          _e(2, 20)))


def erreur5_div(rang):
    """a + b ÷ [c − (d − e)] × f ; erreur : multiplier par le crochet au lieu de diviser"""
    while True:
        dd = random.choice(("0,2", "0,4", "0,5", "2,5"))
        b = _fr(Fraction(dd.replace(",", ".")) * random.randint(3, 20))
        d, e = random.randint(3, 9), random.randint(1, 2)
        c = Fraction(dd.replace(",", ".")) + d - e
        expr = f"{_e(2, 20)} + {b} ÷ [{_fr(c)} {MOINS} ({d} {MOINS} {e})] × {_e(2, 4)}"
        faux_texte = expr.replace(f"{b} ÷ [", f"{b} × [")
        if (c > 0 and _valide(expr) and _valide(faux_texte)
                and valeur(expr) != valeur(faux_texte)):
            return _erreur(expr, faux_texte,
                           f"a multiplié par le crochet au lieu de diviser. Diviser par {dd} "
                           f"donne un résultat plus grand.")


def erreur5_dis(rang):
    """k × (a + b) − m × (c − d) ; erreur : n'a multiplié que le premier terme"""
    while True:
        k, m = random.choice(("2,5", "1,5", "4", "3")), random.choice(("2", "0,5", "1,5"))
        a, b, c, d = _e(4, 15), _dec1(), _e(8, 20), _dec1()
        expr = f"{k} × ({a} + {b}) {MOINS} {m} × ({c} {MOINS} {d})"
        faux_texte = f"{k} × {a} + {b} {MOINS} ({m} × {c} {MOINS} {d})"
        if _valide(expr) and _valide(faux_texte) and valeur(expr) != valeur(faux_texte):
            return _erreur(expr, faux_texte,
                           "a oublié de multiplier le deuxième terme de chaque parenthèse : il "
                           "faut multiplier chaque terme.")


def _comparer(e1, e2):
    v1, v2 = valeur(e1), valeur(e2)
    if random.random() < 0.5:
        e1, e2, v1, v2 = e2, e1, v2, v1
    grand = max(v1, v2)
    return (f"Écris le plus grand résultat : {e1} ou {e2}", _num(grand),
            f"{_calcul(e1)[2]} et {_calcul(e2)[2]}. Le plus grand résultat est {_fr(grand)}. "
            f"Réponse : {_fr(grand)}.")


def _comparer_crochets(nombres):
    """(a + b) × c − d × e + f  ou  a + b × (c − d) × e + f (mêmes nombres).
    Parenthèses et non crochets : rien n'est emboîté (accord d'Amor, 24/12)."""
    while True:
        a, b, c, d, e, f = nombres()
        e1 = f"({a} + {b}) × {c} {MOINS} {d} × {e} + {f}"
        e2 = f"{a} + {b} × ({c} {MOINS} {d}) × {e} + {f}"
        if _valide(e1) and _valide(e2) and valeur(e1) != valeur(e2):
            return _comparer(e1, e2)


def comparer5_dec(rang):
    return _comparer_crochets(lambda: (_dec1(), _dec1(), _e(4, 9), _e(2, 3), _dec1(), _dec1()))


def comparer5_pri(rang):
    return _comparer_crochets(lambda: (_e(3, 20), _e(2, 9), _e(5, 12), _e(2, 4), _e(2, 6), _e(2, 20)))


def comparer5_div(rang):
    while True:
        dd = random.choice(("0,2", "0,4", "0,5", "2,5"))
        a, b = _e(2, 20), _fr(Fraction(dd.replace(",", ".")) * random.randint(4, 30))
        c, f, g = _e(2, 5), _e(1, 9), _e(1, 9)
        e1 = f"({a} + {b}) ÷ {dd} {MOINS} {c} × {f} + {g}"
        e2 = f"{a} + {b} ÷ {dd} {MOINS} {c} × ({f} + {g})"
        if _valide(e1) and _valide(e2) and valeur(e1) != valeur(e2):
            return _comparer(e1, e2)


def comparer5_dis(rang):
    while True:
        k, a, b = random.choice(("2,5", "1,5", "0,5", "4")), _e(4, 20), _dec1()
        c, d = _e(2, 9), _e(2, 6)
        e1 = f"{k} × ({a} + {b}) {MOINS} {c} × {d}"
        e2 = f"{k} × {a} + {b} {MOINS} {c} × {d}"
        e1 += f" + {d}"
        e2 += f" + {d}"
        if _valide(e1) and _valide(e2) and valeur(e1) != valeur(e2) and operations(e2) >= 5:
            return _comparer(e1, e2)


# ---------------------------------------------------------------------------
# Division euclidienne N5
# ---------------------------------------------------------------------------

def _diviseurs(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def euc5_diviseur_commun(rang):
    """plus grand diviseur commun de deux nombres de 2 ou 3 chiffres (≤ 200)"""
    while True:
        g = random.randint(6, 40)
        m, k = random.sample(range(2, 9), 2)
        a, b = sorted((g * m, g * k))
        if gcd(m, k) == 1 and a >= 40 and b <= 200:
            break
    da = _diviseurs(a)
    communs = [d for d in da if b % d == 0]
    return (f"Le plus grand diviseur commun à {a} et {b}", g,
            f"Diviseurs de {a} : {', '.join(map(str, da))}. Parmi eux, ceux qui divisent aussi "
            f"{b} : {', '.join(map(str, communs))}. Le plus grand est {g}. Réponse : {g}.")


# Triplets dont deux nombres ont un diviseur commun (demande d'Amor du
# 18/12/2026 : on ne peut pas multiplier les trois nombres).
TRIPLETS_LIES = ((4, 6, 9), (4, 6, 5), (6, 8, 9), (6, 9, 10), (8, 12, 5), (6, 8, 5),
                 (9, 12, 8), (10, 15, 4), (6, 15, 4), (4, 10, 9), (12, 18, 5), (10, 12, 7),
                 (14, 21, 4), (6, 10, 7), (9, 15, 4), (8, 10, 3), (12, 15, 7), (6, 14, 5))
# Trois nombres sans diviseur commun deux à deux (test d'Amor du 18/12/2026 :
# les nombres liés ne sortent que « parfois », une fois sur deux).
TRIPLETS_PREMIERS = ((4, 5, 9), (3, 7, 8), (5, 8, 9), (4, 7, 9), (5, 7, 8), (3, 5, 11),
                     (4, 9, 11), (2, 9, 13), (5, 7, 9), (3, 8, 13))


def _plus_petit_commun(nombres):
    m = 1
    for n in nombres:
        m = m * n // gcd(m, n)
    return m


def _multiple_commun_deux(x, y):
    """Plus petit multiple commun de deux nombres et le texte de sa recherche."""
    petit, grand = sorted((x, y))
    m = x * y // gcd(x, y)
    if gcd(x, y) == 1:
        return m, f"{x} et {y} n'ont aucun diviseur commun autre que 1 : {x} × {y} = {_fr(m)}"
    if grand % petit == 0:
        return m, (f"{grand} est divisible par {petit}, donc tout multiple de {grand} l'est aussi : "
                   f"on garde {grand}")
    multiples = ", ".join(_fr(grand * i) for i in range(1, m // grand + 1))
    return m, (f"multiples de {grand} : {multiples} ; le premier divisible par {petit} est "
               f"{_fr(m)}")


def explication_multiple_commun(nombres):
    """Texte de la recherche du plus petit multiple commun, sans le mot PPCM.
    Deux nombres liés (diviseur commun) : on cherche d'abord leur multiple
    commun, puis on ajoute le troisième nombre."""
    m = _plus_petit_commun(nombres)
    produit = 1
    for n in nombres:
        produit *= n
    if m == produit:
        noms = ", ".join(map(str, nombres[:-1])) + f" et {nombres[-1]}"
        tous = "les deux" if len(nombres) == 2 else "les trois"
        return m, (f"{noms} n'ont aucun diviseur commun autre que 1 : un nombre divisible par "
                   f"{tous} est un multiple de {' × '.join(map(str, nombres))} = {_fr(m)}. ")
    if len(nombres) == 2:
        _, texte = _multiple_commun_deux(*nombres)
        return m, f"On cherche le plus petit multiple commun : {texte}. "
    x, y = next((x, y) for i, x in enumerate(nombres) for y in nombres[i + 1:] if gcd(x, y) > 1)
    z = next(n for n in nombres if n not in (x, y))
    m1, texte1 = _multiple_commun_deux(x, y)
    m2, texte2 = _multiple_commun_deux(m1, z)
    suite = f"Puis {texte2}" if gcd(m1, z) == 1 else f"Puis pour {_fr(m1)} et {z}, {texte2}"
    return m, (f"{x} et {y} ont {gcd(x, y)} comme diviseur commun : on ne peut pas simplement "
               f"multiplier les trois nombres. Pour {x} et {y}, {texte1}. {suite}. "
               f"Un nombre divisible par les trois est donc un multiple de {_fr(m2)}. ")


def euc5_trois_lies(rang):
    """nombre divisible par trois nombres, dont parfois deux ont un diviseur
    commun ; bornes variées (plus petit, plus grand, entre deux nombres)"""
    nombres = list(random.choice(TRIPLETS_LIES if random.random() < 0.5 else TRIPLETS_PREMIERS))
    random.shuffle(nombres)
    a, b, c = nombres
    m, rappel = explication_multiple_commun(nombres)
    par = f"à la fois par {a}, par {b} et par {c}"
    forme = random.randint(0, 4)
    if forme == 0:
        borne = 1000
        q, r = divmod(borne, m)
        n = borne if r == 0 else (q + 1) * m
        expr = f"Le plus petit nombre à quatre chiffres divisible {par}"
        # « 280 × 4 = 1 120 » écrit en entier (test d'Amor du 18/12/2026)
        produit = f"{_fr(m)} × {q + 1} = " if r else ""
        fin = f"{_fr(borne)} = {_fr(m)} × {q} + {r}, donc le nombre cherché est {produit}{_fr(n)}."
    elif forme == 1:
        borne = random.choice((999, 9999))
        q, r = divmod(borne, m)
        n = q * m
        chiffres = "trois" if borne == 999 else "quatre"
        expr = f"Le plus grand nombre à {chiffres} chiffres divisible {par}"
        fin = f"{_fr(borne)} = {_fr(m)} × {q} + {r}, donc le nombre cherché est {_fr(m)} × {q} = {_fr(n)}."
    elif forme in (2, 3):
        while True:
            borne = random.randint(max(200, 2 * m), 2000)
            if borne % m:
                break
        q, r = divmod(borne, m)
        if forme == 2:
            n = (q + 1) * m
            expr = f"Le plus petit nombre supérieur à {_fr(borne)} divisible {par}"
        else:
            n = q * m
            expr = f"Le plus grand nombre inférieur à {_fr(borne)} divisible {par}"
        fin = (f"{_fr(borne)} = {_fr(m)} × {q} + {r}, donc le nombre cherché est "
               f"{_fr(m)} × {q + 1 if forme == 2 else q} = {_fr(n)}.")
    else:
        # entre deux nombres : un seul multiple dans l'intervalle
        k = random.randint(4, 20)
        n = k * m
        bas = n - random.randint(1, m - 1)
        haut = bas + m - 1
        if haut <= n:
            haut = n + 1
        expr = f"Le nombre compris entre {_fr(bas)} et {_fr(haut)} divisible {par}"
        q, r = divmod(bas, m)
        fin = (f"{_fr(bas)} = {_fr(m)} × {q} + {r} : le multiple suivant est {_fr(m)} × {q + 1} = "
               f"{_fr(n)}, et le suivant, {_fr(n + m)}, dépasse {_fr(haut)}.")
    return expr, n, f"{rappel}{fin} Réponse : {_fr(n)}."


def euc5_reste_commun(rang):
    """plus petit nombre (plus grand que r) qui, divisé par a et par b, donne le reste r"""
    while True:
        a, b = sorted(random.sample(range(3, 16), 2))
        r = random.randint(1, a - 1)
        m = a * b // gcd(a, b)
        if m <= 150 and b % a:
            break
    n = m + r
    m_, rappel = explication_multiple_commun([a, b])
    return ((f"Le plus petit nombre plus grand que {r} qui, divisé par {a} et par {b}, donne "
             f"chaque fois un reste de {r}"), n,
            (f"Si on enlève {r}, on trouve un nombre divisible par {a} et par {b}. "
             f"{rappel}Le nombre cherché est {_fr(m)} + {r} = {_fr(n)}. Vérification : "
             f"{_fr(n)} = {a} × {n // a} + {r} et {_fr(n)} = {b} × {n // b} + {r}. "
             f"Réponse : {_fr(n)}."))


def euc5_reste_commun_grand(rang):
    """reste imposé par deux diviseurs à 2 chiffres ayant un diviseur commun,
    nombres plus grands, bornes variées (demande d'Amor du 18/12/2026 : la
    version facile est passée au N4, celle-ci est sa version N5)"""
    forme = random.randint(0, 3)  # tirée d'abord : les 4 bornes sortent autant
    while True:
        a, b = sorted(random.sample(range(10, 41), 2))
        m = a * b // gcd(a, b)
        if not (gcd(a, b) > 1 and b % a and 30 <= m <= 180 and m // b <= 6):
            continue
        r = random.randint(2, a - 1)
        if forme == 0:
            borne, cible = 100, 100 - r
            expr = "Le plus petit nombre à trois chiffres"
            condition = f"au moins égal à 100 − {r} = {cible}"
        elif forme == 1:
            borne, cible = 999, 999 - r
            expr = "Le plus grand nombre à trois chiffres"
            condition = f"au plus égal à 999 − {r} = {_fr(cible)}"
        elif forme == 2:
            borne = random.randrange(200, 1001, 50)
            cible = borne - r
            expr = f"Le plus grand nombre inférieur à {_fr(borne)}"
            condition = f"inférieur à {_fr(borne)} − {r} = {_fr(cible)}"
        else:
            borne = random.randrange(150, 951, 50)
            cible = borne - r
            expr = f"Le plus petit nombre supérieur à {_fr(borne)}"
            condition = f"supérieur à {_fr(borne)} − {r} = {_fr(cible)}"
        q, s = divmod(cible, m)
        k = q if forme in (1, 2) else q + 1
        if s and k >= 2:
            break
    n = m * k + r
    _, rappel = explication_multiple_commun([a, b])
    return ((f"{expr} qui, divisé par {a} et par {b}, donne chaque fois un reste de {r}"), n,
            (f"Si on enlève {r} au nombre cherché, on trouve un nombre divisible par {a} et par "
             f"{b}. {rappel}Le nombre cherché moins {r} est donc un multiple de {_fr(m)} "
             f"{condition}. "
             f"{_fr(cible)} = {_fr(m)} × {q} + {s}, donc on prend {_fr(m)} × {k} = {_fr(m * k)}. "
             f"Le nombre cherché est {_fr(m)} × {k} + {r} = {_fr(n)}. Vérification : "
             f"{_fr(n)} = {a} × {n // a} + {r} et {_fr(n)} = {b} × {n // b} + {r}. "
             f"Réponse : {_fr(n)}."))


def euc5_multiple_commun(rang):
    """plus petit multiple commun à deux nombres de 2 chiffres qui ont un
    diviseur commun ; le plus grand dépasse 20, donc jamais une paire du N4
    (test d'Amor du 18/12/2026 : « 15 et 20 » déjà vu en N4)"""
    while True:
        a, b = sorted(random.sample(range(12, 61), 2))
        p = a * b // gcd(a, b)
        if gcd(a, b) > 1 and b % a and b > 20 and p <= 400 and 3 <= p // b <= 8:
            break
    _, texte = _multiple_commun_deux(a, b)
    return (f"Le plus petit multiple commun à {a} et {b}, autre que 0", p,
            f"{a} et {b} ont {gcd(a, b)} comme diviseur commun : {a} × {b} ne convient pas. "
            f"On cherche parmi les {texte}. Vérification : {_fr(p)} = {a} × {p // a} = "
            f"{b} × {p // b}. Réponse : {_fr(p)}.")


def euc5_diviseur_trois(rang):
    """plus grand diviseur commun à trois nombres (sans le mot PGCD)"""
    while True:
        g = random.randint(3, 20)
        m = sorted(random.sample(range(2, 10), 3))
        nombres = [g * k for k in m]
        if gcd(gcd(*m[:2]), m[2]) == 1 and nombres[0] >= 12 and nombres[2] <= 200:
            break
    a, b, c = nombres
    da = _diviseurs(a)
    communs = [d for d in da if b % d == 0 and c % d == 0]
    return (f"Le plus grand diviseur commun à {a}, {b} et {c}", g,
            f"Diviseurs de {a}, le plus petit des trois : {', '.join(map(str, da))}. Ceux qui "
            f"divisent aussi {b} et {c} : {', '.join(map(str, communs))}. Le plus grand est {g}. "
            f"Réponse : {g}.")


def euc5_devinette(rang):
    """nombre d'un intervalle, divisible par a, avec un reste imposé par b"""
    while True:
        a = random.randint(6, 15)
        b = random.choice([k for k in range(4, 13) if k != a])
        r = random.randint(1, b - 1)
        bas = random.randint(10, 80) * 10
        haut = bas + random.randint(4, 10) * 10
        multiples = [x for x in range(bas + 1, haut) if x % a == 0]
        ok = [x for x in multiples if x % b == r]
        if len(ok) == 1 and 3 <= len(multiples) <= 12:
            break
    n = ok[0]
    return ((f"Un nombre compris entre {_fr(bas)} et {_fr(haut)} est divisible par {a} ; divisé "
             f"par {b}, il donne un reste de {r}. Quel est ce nombre ?"), n,
            (f"Multiples de {a} compris entre {_fr(bas)} et {_fr(haut)} : "
             f"{', '.join(_fr(x) for x in multiples)}. On divise chacun par {b} : seul {_fr(n)} "
             f"donne un reste de {r} ({_fr(n)} = {b} × {n // b} + {r}). Réponse : {_fr(n)}."))


# ---------------------------------------------------------------------------
# Registre N5 et tirage
# ---------------------------------------------------------------------------
CONSIGNE_STYLES = "Calcule, complète ou réponds :"


def _anciens(nom_dico, idents):
    import banque_n1_n6 as b
    dico = getattr(b, nom_dico)[5]
    return {i: dico[i] for i in idents}


def registre(sac=None):
    import banque_n1_n6 as b
    import banque_trous
    trous = banque_trous.trous_par_partie(5, sac)
    return {
        b.PARTIE_DECIMAUX: {
            "code": "DEC",
            "directs": {**_anciens("GABARITS_CALCUL_DECIMAUX", ("N5-DEC-G1", "N5-DEC-G2", "N5-DEC-G5")),
                        "N5-DEC-G6": dec5_g6, "N5-DEC-G7": dec5_g7},
            "trou": trous[b.PARTIE_DECIMAUX],
            "styles": {"N5-DEC-B": erreur5_dec, "N5-DEC-C": comparer5_dec},
        },
        b.PARTIE_DIVISION_DECIMAL: {
            "code": "DIV",
            "directs": {**_anciens("GABARITS_CALCUL_DIVISION_DECIMAL", ("N5-DIV-G1", "N5-DIV-G3")),
                        "N5-DIV-G6": div5_g6, "N5-DIV-G7": div5_g7},
            "trou": trous[b.PARTIE_DIVISION_DECIMAL],
            "styles": {"N5-DIV-B": erreur5_div, "N5-DIV-C": comparer5_div},
        },
        b.PARTIE_PRIORITES: {
            "code": "PRI",
            "directs": {"N5-PRI-G6": pri5_g6, "N5-PRI-G7": pri5_g7, "N5-PRI-G8": pri5_g8,
                        "N5-PRI-G9": pri5_phrase},
            "trou": trous[b.PARTIE_PRIORITES],
            "styles": {"N5-PRI-B": erreur5_pri, "N5-PRI-C": comparer5_pri},
        },
        b.PARTIE_DISTRIBUTIVITE: {
            "code": "DIS",
            # N5-DIS-G1 à G3 retirés (écart E5 : plus faciles que le N3).
            "directs": {**_anciens("GABARITS_CALCUL_DISTRIBUTIVITE", ("N5-DIS-G4",)),
                        "N5-DIS-G6": dis5_developper, "N5-DIS-G7": dis5_factoriser,
                        "N5-DIS-G8": dis5_decomposer},
            "trou": trous[b.PARTIE_DISTRIBUTIVITE],
            "styles": {"N5-DIS-B": erreur5_dis, "N5-DIS-C": comparer5_dis},
        },
        b.PARTIE_DIVISION_EUCLIDIENNE: {
            "code": "EUC",
            # N5-EUC-G4 (petits nombres, comme au N4) remplacé par G9 (test
            # d'Amor du 18/12/2026) ; 7 modèles pour que chacun revienne moins souvent.
            "directs": {**_anciens("GABARITS_CALCUL_EUCLIDIENNE", ("N5-EUC-G3",)),
                        # N5-EUC-G8 (reste imposé, petits nombres) déplacé tel quel en
                        # N4 (N4-EUC-G14, demande d'Amor du 18/12/2026).
                        "N5-EUC-G6": euc5_diviseur_commun, "N5-EUC-G7": euc5_trois_lies,
                        "N5-EUC-G9": euc5_multiple_commun,
                        "N5-EUC-G10": euc5_diviseur_trois, "N5-EUC-G11": euc5_devinette,
                        # version N5 du reste imposé (demande d'Amor du 18/12/2026)
                        "N5-EUC-G12": euc5_reste_commun_grand},
            "trou": None,
            "styles": {},
        },
    }


def generer_partie(partie, sac=None):
    """Exercice N5 de 4 questions : 2 calculs, 1 trou et 1 question « erreur »
    ou « comparer » ; Division euclidienne : 4 modèles. Tirage à tour de rôle."""
    import banque_n1_n6 as b
    from banque_n2_competences import SAC_PAR_DEFAUT
    sac = SAC_PAR_DEFAUT if sac is None else sac
    entree = registre(sac).get(partie)
    if entree is None:
        return None
    code = entree["code"]
    directs, styles = entree["directs"], entree["styles"]
    if styles:
        choix = (b.piocher(sac, f"N5 directs {code}", list(directs), 2)
                 + b.piocher(sac, f"N5 styles {code}", list(styles), 1))
        gabarits = {i: directs.get(i) or styles[i] for i in choix}
        consigne = CONSIGNE_STYLES
    else:
        choix = b.piocher(sac, f"N5 directs {code}", list(directs), 4)
        gabarits = {i: directs[i] for i in choix}
        consigne = b.CONSIGNE_EUCLIDIENNE
    exercice = b._exercice_calcul(5, gabarits, consigne, f"N5-{code}", trou=entree["trou"])
    exercice["mathicap_partie"] = partie
    return exercice
