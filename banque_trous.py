"""MathiCap - questions à trou du chapitre 1 (décision d'Amor du 17/12/2026).

Une question à trou par exercice de calcul, de N1 à N4, avec un nombre
d'opérations qui augmente d'un niveau à l'autre :
- N1 : 1 opération (« … + 3,4 = 7,1 ») : c'est l'automatisme du programme de
  5e (opérations à trou résolues par l'opération inverse) ;
- N2 : 2 opérations (« … + 4,75 + 12,6 = 30 ») ;
- N3 : programme de calcul de 3 étapes à remonter (manuel Nathan 5e, ex. 90
  p. 26 ; choix d'Amor : la forme « programme de calcul » plutôt qu'une
  égalité qui ressemble à une équation) ;
- N4 : programme de calcul de 4 étapes.
Distributivité : le trou se résout avec la distributivité (forme d'égalité).
Priorités N1 : pas de trou (une question de Priorités a déjà 2 opérations).
Division euclidienne, divisibilité, multiples, diviseurs : pas de trou ajouté
(le « chiffre manquant » y joue déjà ce rôle).

La règle du nombre d'opérations (3 ou 4 en N4, 5 ou 6 en N5) ne concerne pas
les questions à trou (précision d'Amor du 17/12/2026).

Chaque fonction renvoie (question, valeur attendue, correction), comme les
autres gabarits. Chaque correction remonte le calcul et se termine par une
vérification.
"""
import random
from fractions import Fraction

from banque_n4 import MOINS, _d, _fr, _num, _ok


def _verif(expr, resultat):
    return f"Vérification : {expr} = {_fr(resultat)}."


# ---------------------------------------------------------------------------
# N1 : une opération (nombres du N1 : entiers < 100, décimaux à 1 chiffre)
# ---------------------------------------------------------------------------

def _dec1(minimum=11, maximum=99):
    """Décimal à 1 chiffre après la virgule (en dixièmes), jamais entier."""
    while True:
        n = random.randint(minimum, maximum)
        if n % 10:
            return Fraction(n, 10)


def n1_add(rang):
    a, x = _dec1(), _dec1()
    s = a + x
    expr = f"… + {_fr(a)}" if random.random() < 0.5 else f"{_fr(a)} + …"
    return (f"{expr} = {_fr(s)}", _num(x),
            f"Le nombre manquant d'une addition s'obtient par une soustraction : "
            f"{_fr(s)} {MOINS} {_fr(a)} = {_fr(x)}. "
            + _verif(expr.replace("…", _fr(x)), s))


def n1_sou(rang):
    if random.random() < 0.5:
        x, r = _dec1(), _dec1()
        a = x + r
        expr = f"{_fr(a)} {MOINS} …"
        expl = (f"On cherche ce qu'il faut enlever à {_fr(a)} pour obtenir {_fr(r)} : "
                f"{_fr(a)} {MOINS} {_fr(r)} = {_fr(x)}. ")
    else:
        a, r = _dec1(), _dec1()
        x = a + r
        expr = f"… {MOINS} {_fr(a)}"
        expl = (f"Le nombre de départ s'obtient par une addition : "
                f"{_fr(r)} + {_fr(a)} = {_fr(x)}. ")
    return f"{expr} = {_fr(r)}", _num(x), expl + _verif(expr.replace("…", _fr(x)), r)


def n1_mul(rang):
    k = random.randint(2, 9)
    x = _dec1(11, 99)
    p = k * x
    expr = f"{k} × …" if random.random() < 0.5 else f"… × {k}"
    return (f"{expr} = {_fr(p)}", _num(x),
            f"Le nombre manquant d'une multiplication s'obtient par une division : "
            f"{_fr(p)} ÷ {k} = {_fr(x)}. " + _verif(expr.replace("…", _fr(x)), p))


def n1_p10(rang):
    p = random.choice((10, 100, 1000))
    forme = random.randint(0, 2)
    if forme == 0:
        # … × 100 = 345 : on divise par 100
        x = _dec1()
        r = x * p
        expr = f"… × {_fr(p)}"
        expl = f"On fait l'opération inverse : {_fr(r)} ÷ {_fr(p)} = {_fr(x)}. "
    elif forme == 1:
        # … ÷ 10 = 4,7 : on multiplie par 10
        r = _dec1()
        x = r * p
        expr = f"… ÷ {_fr(p)}"
        expl = f"On fait l'opération inverse : {_fr(r)} × {_fr(p)} = {_fr(x)}. "
    else:
        # 4,7 × … = 470 : on cherche 10, 100 ou 1 000
        a = _dec1()
        r = a * p
        x = p
        expr = f"{_fr(a)} × …"
        rangs = len(str(p)) - 1
        expl = (f"Pour passer de {_fr(a)} à {_fr(r)}, chaque chiffre s'est décalé de {rangs} "
                f"rang{'s' if rangs > 1 else ''} vers la gauche, donc {_fr(a)} a été multiplié "
                f"par {_fr(p)}. ")
    return f"{expr} = {_fr(r)}", _num(x), expl + _verif(expr.replace("…", _fr(x)), r)


def n1_div(rang):
    k = random.randint(2, 9)
    q = _dec1(11, 99) if random.random() < 0.5 else Fraction(random.randint(3, 12))
    a = q * k
    if random.random() < 0.5:
        expr, x = f"… ÷ {k}", a
        expl = f"Le nombre de départ s'obtient par une multiplication : {_fr(q)} × {k} = {_fr(a)}. "
    else:
        expr, x = f"{_fr(a)} ÷ …", k
        expl = f"On cherche par combien diviser : {_fr(a)} ÷ {_fr(q)} = {k}. "
    return f"{expr} = {_fr(q)}", _num(x), expl + _verif(expr.replace("…", _fr(x)), q)


TROUS_N1 = {
    "N1-ADD": ("N1-ADD-T", n1_add),
    "N1-SOU": ("N1-SOU-T", n1_sou),
    "N1-MUL": ("N1-MUL-T", n1_mul),
    "N1-P10": ("N1-P10-T", n1_p10),
    "N1-DIV": ("N1-DIV-T", n1_div),
}


# ---------------------------------------------------------------------------
# N2 : deux opérations (décimaux à 2 chiffres, un piège)
# ---------------------------------------------------------------------------

def _dec2():
    """Décimal à 1 ou 2 chiffres après la virgule, de 1,01 à 49,99."""
    while True:
        n = random.randint(101, 4999)
        if n % 100:
            return Fraction(n, 100)


def n2_add(rang):
    a, b, x = _dec2(), _dec2(), _dec2()
    s = a + b + x
    expr = f"… + {_fr(a)} + {_fr(b)}"
    return (f"{expr} = {_fr(s)}", _num(x),
            f"On additionne d'abord les nombres connus : {_fr(a)} + {_fr(b)} = {_fr(a + b)}. "
            f"Puis le nombre manquant s'obtient par une soustraction : "
            f"{_fr(s)} {MOINS} {_fr(a + b)} = {_fr(x)}. " + _verif(expr.replace("…", _fr(x)), s))


def n2_sou(rang):
    x, b, r = _dec2(), _dec2(), _dec2()
    a = x + b + r
    expr = f"{_fr(a)} {MOINS} … {MOINS} {_fr(b)}"
    return (f"{expr} = {_fr(r)}", _num(x),
            f"On remonte le calcul : {_fr(a)} {MOINS} … = {_fr(r)} + {_fr(b)} = {_fr(r + b)}, "
            f"donc … = {_fr(a)} {MOINS} {_fr(r + b)} = {_fr(x)}. "
            + _verif(expr.replace("…", _fr(x)), r))


_PAIRES_PRODUIT = ((Fraction(25, 10), 4), (Fraction(5, 10), 20), (Fraction(125, 100), 8),
                   (Fraction(25, 100), 40), (Fraction(5, 10), 4), (Fraction(25, 10), 2))


def n2_mul(rang):
    while True:
        a, b = random.choice(_PAIRES_PRODUIT)
        x = Fraction(random.randint(11, 99), 10)
        p = a * x * b
        if _ok(p):
            break
    expr = f"{_fr(a)} × … × {_fr(b)}"
    return (f"{expr} = {_fr(p)}", _num(x),
            f"On regroupe les nombres connus : {_fr(a)} × {_fr(b)} = {_fr(a * b)}. "
            f"Donc {_fr(a * b)} × … = {_fr(p)}, et … = {_fr(p)} ÷ {_fr(a * b)} = {_fr(x)}. "
            + _verif(expr.replace("…", _fr(x)), p))


def n2_p10(rang):
    if random.random() < 0.5:
        # … × 100 = a × 10
        p, q = random.choice(((100, 10), (1000, 10), (1000, 100)))
        a = Fraction(random.randint(11, 999), 10)
        x = a * q / p
        if not _ok(x):
            return n2_p10(rang)
        expr, droite = f"… × {_fr(p)}", f"{_fr(a)} × {_fr(q)}"
        valeur = a * q
        expl = (f"{droite} = {_fr(valeur)}, donc … × {_fr(p)} = {_fr(valeur)}, "
                f"et … = {_fr(valeur)} ÷ {_fr(p)} = {_fr(x)}. ")
    else:
        # … ÷ 10 = a × 100 ... ou … ÷ 100 = a ÷ 10
        p, q = random.choice(((10, 100), (100, 10)))
        a = Fraction(random.randint(11, 999), 100)
        if p == 10:
            valeur = a * q
            droite = f"{_fr(a)} × {_fr(q)}"
        else:
            a = Fraction(random.randint(11, 999), 10)
            valeur = a / q
            droite = f"{_fr(a)} ÷ {_fr(q)}"
        x = valeur * p
        if not _ok(x, valeur):
            return n2_p10(rang)
        expr = f"… ÷ {_fr(p)}"
        expl = (f"{droite} = {_fr(valeur)}, donc … ÷ {_fr(p)} = {_fr(valeur)}, "
                f"et … = {_fr(valeur)} × {_fr(p)} = {_fr(x)}. ")
    return (f"{expr} = {droite}", _num(x),
            expl + f"Vérification : {_fr(x)} {expr[2:]} = {_fr(valeur)}.")


_DIVISEURS_N2 = (Fraction(2, 10), Fraction(4, 10), Fraction(5, 10), Fraction(25, 100),
                 Fraction(25, 10), Fraction(8, 10))


def n2_div(rang):
    while True:
        d = random.choice(_DIVISEURS_N2)
        q = random.randint(4, 40)
        x = q * d
        c = random.randint(2, 30)
        if random.random() < 0.5:
            expr, r = f"… ÷ {_fr(d)} + {c}", q + c
            etape = f"… ÷ {_fr(d)} = {r} {MOINS} {c} = {q}"
        else:
            if q <= c:
                continue
            expr, r = f"… ÷ {_fr(d)} {MOINS} {c}", q - c
            etape = f"… ÷ {_fr(d)} = {r} + {c} = {q}"
        if _ok(x):
            break
    return (f"{expr} = {r}", _num(x),
            f"On remonte le calcul : {etape}, donc … = {q} × {_fr(d)} = {_fr(x)}. "
            + _verif(expr.replace("…", _fr(x)), r))


def n2_pri(rang):
    while True:
        x = random.randint(2, 15)
        a, b = random.randint(2, 9), random.randint(2, 9)
        if random.random() < 0.5:
            expr = f"… + {a} × {b}"
            r = x + a * b
            expl = (f"La multiplication se calcule d'abord : {a} × {b} = {a * b}. "
                    f"Donc … + {a * b} = {r}, et … = {r} {MOINS} {a * b} = {x}. ")
        else:
            c = random.randint(30, 99)
            r = c - b * x
            expr = f"{c} {MOINS} {b} × …"
            expl = (f"{b} × … est calculé avant la soustraction : {b} × … = {c} {MOINS} {r} "
                    f"= {b * x}, donc … = {b * x} ÷ {b} = {x}. ")
        if r > 0:
            return f"{expr} = {r}", x, expl + _verif(expr.replace("…", str(x)), r)


def n2_dis(rang):
    k = random.randint(12, 99)
    n = random.choice((97, 98, 102, 103))
    ecart = abs(100 - n)
    signe = MOINS if n < 100 else "+"
    return (f"{k} × {n} = {k} × 100 {signe} …", k * ecart,
            f"{n} = 100 {signe} {ecart}, donc {k} × {n} = {k} × 100 {signe} {k} × {ecart} "
            f"= {_fr(k * 100)} {signe} {k * ecart}. Le nombre manquant est {k} × {ecart} "
            f"= {k * ecart}.")


TROUS_N2 = {
    "N2-ADD": ("N2-ADD-T", n2_add),
    "N2-SOU": ("N2-SOU-T", n2_sou),
    "N2-MUL": ("N2-MUL-T", n2_mul),
    "N2-P10": ("N2-P10-T", n2_p10),
    "N2-DIV": ("N2-DIV-T", n2_div),
    "N2-PRI": ("N2-PRI-T", n2_pri),
    "N2-DIS": ("N2-DIS-T", n2_dis),
}


# ---------------------------------------------------------------------------
# N3 et N4 : programme de calcul à remonter (3 puis 4 étapes)
# ---------------------------------------------------------------------------

_VERBES = {"+": "ajouter {}", MOINS: "soustraire {}", "×": "multiplier par {}",
           "÷": "diviser par {}"}
_INVERSE = {"+": MOINS, MOINS: "+", "×": "÷", "÷": "×"}


def _appliquer(v, op, n):
    return {"+": v + n, MOINS: v - n, "×": v * n, "÷": v / n}[op]


def _programme_valide(x, etapes):
    """Valeurs successives si tout reste positif avec au plus 2 décimales."""
    valeurs = [Fraction(x)]
    for op, n in etapes:
        valeurs.append(_appliquer(valeurs[-1], op, n))
    return valeurs if _ok(*valeurs) else None


_GERONDIFS_PREMIER = {"+": "Si on lui ajoute {}", MOINS: "Si on lui soustrait {}",
                      "×": "Si on le multiplie par {}", "÷": "Si on le divise par {}"}
_GERONDIFS = {"+": "qu'on ajoute {}", MOINS: "qu'on soustrait {}",
              "×": "qu'on multiplie par {}", "÷": "qu'on divise par {}"}


def _remontee(etapes, valeurs):
    return " ; ".join(f"{_fr(avant)} {_INVERSE[op]} {_fr(n)} = {_fr(apres)}"
                      for (op, n), avant, apres in zip(reversed(etapes), reversed(valeurs[1:]),
                                                       reversed(valeurs[:-1])))


def _egalite(etapes):
    """Écriture en ligne du calcul, avec les parenthèses nécessaires : (… + 2,5) × 3 − 1."""
    expr, additif = "…", False
    for op, n in etapes:
        if op in "×÷" and additif:
            expr = f"({expr})"
        expr = f"{expr} {op} {_fr(n)}"
        additif = op in ("+", MOINS)
    return expr


def _programme(x, etapes, valeurs, forme="programme"):
    """Question à trou en N3-N4, sous 3 formes (choix d'Amor du 18/12/2026) :
    programme de calcul, « X pense à un nombre », égalité à trou."""
    resultat = valeurs[-1]
    if forme == "egalite":
        expr = _egalite(etapes)
        question = f"{expr} = {_fr(resultat)}"
        correction = (f"On remonte le calcul, de la dernière opération à la première, avec les "
                      f"opérations inverses : {_remontee(etapes, valeurs)}. Donc … = {_fr(x)}. "
                      f"Vérification : {expr.replace('…', _fr(x))} = {_fr(resultat)}.")
        return question, _num(x), correction
    verification = " ; ".join(f"{_fr(a)} {op} {_fr(n)} = {_fr(b)}"
                              for (op, n), a, b in zip(etapes, valeurs, valeurs[1:]))
    if forme == "pense":
        from banque_n4 import _PRENOMS
        prenom = random.choice(_PRENOMS)
        (op0, n0), *milieu, (opf, nf) = etapes
        morceaux = [_GERONDIFS_PREMIER[op0].format(_fr(n0))]
        morceaux += [_GERONDIFS[op].format(_fr(n)) for op, n in milieu]
        texte = ", ".join(morceaux) + f", puis {_GERONDIFS[opf].format(_fr(nf))}"
        question = (f"{prenom} pense à un nombre. {texte}, on obtient {_fr(resultat)}. "
                    f"Quel est ce nombre ?")
        correction = (f"On part du résultat et on fait les opérations inverses, dans l'ordre "
                      f"inverse : {_remontee(etapes, valeurs)}. Le nombre est {_fr(x)}. "
                      f"Vérification : {verification}.")
        return question, _num(x), correction
    texte = ", ".join(_VERBES[op].format(_fr(n)) for op, n in etapes[:-1])
    op, n = etapes[-1]
    texte = f"choisir un nombre, {texte}, puis {_VERBES[op].format(_fr(n))}"
    question = (f"Programme de calcul : {texte}. Le résultat est {_fr(resultat)}. "
                f"Quel est le nombre choisi ?")
    correction = (f"On remonte le programme en partant de la fin, avec les opérations "
                  f"inverses : {_remontee(etapes, valeurs)}. Le nombre choisi est {_fr(x)}. "
                  f"Vérification : {verification}.")
    return question, _num(x), correction


def _tirer_programme(nombre_etapes, depart, operations, obligatoire, entiers=False,
                     forme="programme"):
    """Tire un programme : pas deux fois de suite la même opération ;
    `obligatoire` doit apparaître au moins une fois."""
    while True:
        ops = []
        while len(ops) < nombre_etapes:
            op = random.choice(list(operations))
            if not ops or op != ops[-1]:
                ops.append(op)
        # Au moins la moitié des étapes sont des × ou ÷ (sinon le programme
        # se réduit à des additions faciles à remonter).
        if obligatoire not in ops or sum(op in "×÷" for op in ops) < nombre_etapes // 2:
            continue
        x = depart()
        etapes = [(op, operations[op]()) for op in ops]
        # Pas d'étape annulée par la suivante (« × 4 » puis « ÷ 4 »).
        if any(n1 == n2 and o2 == _INVERSE[o1] for (o1, n1), (o2, n2) in zip(etapes, etapes[1:])):
            continue
        valeurs = _programme_valide(x, etapes)
        if entiers and valeurs and any(v.denominator != 1 for v in valeurs):
            continue
        if valeurs and valeurs[-1] != x:
            return _programme(x, etapes, valeurs, forme)


def _ajout(centiemes_max, pas):
    return lambda: _d(random.randint(1, centiemes_max // pas) * pas)


def _operations_dec(niveau):
    pas = 10 if niveau == 3 else 1
    return {
        "+": _ajout(1500, pas), MOINS: _ajout(900, pas),
        "×": lambda: random.choice((2, 3, 4, 5, Fraction(5, 10), Fraction(15, 10))),
    }


def _operations_div(niveau):
    ops = _operations_dec(niveau)
    ops["÷"] = lambda: random.choice((Fraction(2, 10), Fraction(4, 10), Fraction(5, 10),
                                      Fraction(25, 10), Fraction(8, 10)))
    return ops


def _operations_pri():
    return {"+": lambda: random.randint(2, 30), MOINS: lambda: random.randint(2, 20),
            "×": lambda: random.randint(2, 9), "÷": lambda: random.randint(2, 6)}


def programme_dec(niveau, forme="programme"):
    depart = ((lambda: Fraction(random.randint(11, 99), 10)) if niveau == 3
              else (lambda: _d(random.randint(101, 1999))))
    return lambda rang: _tirer_programme(niveau, depart, _operations_dec(niveau), "×",
                                         forme=forme)


def programme_div(niveau, forme="programme"):
    depart = ((lambda: Fraction(random.randint(11, 99), 10)) if niveau == 3
              else (lambda: _d(random.randint(101, 1999))))
    return lambda rang: _tirer_programme(niveau, depart, _operations_div(niveau), "÷",
                                         forme=forme)


def programme_pri(niveau, forme="programme"):
    return lambda rang: _tirer_programme(niveau, lambda: Fraction(random.randint(2, 30)),
                                         _operations_pri(), "×", entiers=True, forme=forme)


def dis_n3(rang):
    """k × … + k × b = R : on factorise (3 opérations)."""
    k = random.randint(3, 25)
    total = random.choice((10, 20, 100))
    b = random.choice([v for v in range(2, total - 1) if v != k])
    x = total - b
    r = k * total
    expr = f"{k} × … + {k} × {b}"
    return (f"{expr} = {_fr(r)}", x,
            f"{expr} = {k} × (… + {b}). Donc … + {b} = {_fr(r)} ÷ {k} = {total}, "
            f"et … = {total} {MOINS} {b} = {x}. " + _verif(expr.replace("…", str(x)), r))


def dis_n4(rang):
    """k × … + k × b − c = R, k décimal : on factorise (4 opérations)."""
    while True:
        k = random.choice((Fraction(25, 10), Fraction(15, 10), Fraction(5, 10), Fraction(12, 10)))
        x = random.randint(3, 20)
        b = _d(random.randint(1, 9) * 10)
        c = random.randint(2, 9)
        r = k * (x + b) - c
        if _ok(r, k * b):
            break
    expr = f"{_fr(k)} × … + {_fr(k)} × {_fr(b)} {MOINS} {c}"
    return (f"{expr} = {_fr(r)}", x,
            f"On remonte d'abord la soustraction : {_fr(k)} × … + {_fr(k)} × {_fr(b)} = "
            f"{_fr(r)} + {c} = {_fr(r + c)}. Puis on factorise : {_fr(k)} × (… + {_fr(b)}) = "
            f"{_fr(r + c)}, donc … + {_fr(b)} = {_fr(r + c)} ÷ {_fr(k)} = {_fr((r + c) / k)}, "
            f"et … = {_fr((r + c) / k)} {MOINS} {_fr(b)} = {x}. "
            + _verif(expr.replace("…", str(x)), r))


# Formes du trou en N3-N4 (choix d'Amor du 18/12/2026 : le programme de calcul
# revenait trop souvent) : T1 programme de calcul, T2 « X pense à un nombre »,
# T3 égalité à trou. Elles sortent à tour de rôle (sac de l'élève).
FORMES = {"T1": "programme", "T2": "pense", "T3": "egalite"}
SAC_PAR_DEFAUT = {}


def dis_n5(rang):
    """k × … + k × b − c × d = R, k décimal : 5 opérations (lot N5)."""
    while True:
        k = random.choice((Fraction(25, 10), Fraction(15, 10), Fraction(5, 10), Fraction(12, 10)))
        x = random.randint(3, 30)
        b = _d(random.randint(1, 9) * 10)
        c, d = random.randint(2, 9), random.randint(2, 9)
        r = k * (x + b) - c * d
        if _ok(r, k * b):
            break
    expr = f"{_fr(k)} × … + {_fr(k)} × {_fr(b)} {MOINS} {c} × {d}"
    s1 = r + c * d
    return (f"{expr} = {_fr(r)}", x,
            f"{c} × {d} = {c * d}, donc {_fr(k)} × … + {_fr(k)} × {_fr(b)} = {_fr(r)} + {c * d} = "
            f"{_fr(s1)}. On factorise : {_fr(k)} × (… + {_fr(b)}) = {_fr(s1)}, donc … + {_fr(b)} = "
            f"{_fr(s1)} ÷ {_fr(k)} = {_fr(s1 / k)}, et … = {_fr(s1 / k)} {MOINS} {_fr(b)} = {x}. "
            + _verif(expr.replace("…", str(x)), r))


def trous_par_partie(niveau, sac=None):
    """{partie: (identifiant, gabarit)} pour N3, N4 et N5 ; la forme du trou des
    Décimaux, de la Division par un décimal et des Priorités est tirée à tour
    de rôle. Distributivité : égalité à trou (factorisation)."""
    import banque_n1_n6 as b
    sac = SAC_PAR_DEFAUT if sac is None else sac
    n = f"N{niveau}"
    trous = {}
    for partie, code, fabrique in ((b.PARTIE_DECIMAUX, "DEC", programme_dec),
                                   (b.PARTIE_DIVISION_DECIMAL, "DIV", programme_div),
                                   (b.PARTIE_PRIORITES, "PRI", programme_pri)):
        suffixe = b.piocher(sac, f"forme trou {n} {code}", list(FORMES), 1)[0]
        trous[partie] = (f"{n}-{code}-{suffixe}", fabrique(niveau, FORMES[suffixe]))
    trous[b.PARTIE_DISTRIBUTIVITE] = (f"{n}-DIS-T", {3: dis_n3, 4: dis_n4, 5: dis_n5}[niveau])
    return trous


def consigne_avec_trou(consigne):
    """« Calcule : » -> « Calcule, ou complète : » (N1 et N2)."""
    if "complète" in consigne:
        return consigne
    return consigne.rstrip(" :") + ", ou complète :"
