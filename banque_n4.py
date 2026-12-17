"""MathiCap - niveau N4 du chapitre 1 (lot N4, plan validé par Amor le 17/12/2026).

Le N4 doit être nettement plus difficile que le N3 (il ne reste que le N5) :
- calculs composés de 3 ou 4 opérations, avec parenthèses et décimaux ;
- de nouveaux styles de questions (Amor, 17/12/2026) : dans chaque exercice
  de calcul, 2 questions « Calcule » et 2 questions d'un autre style, tirées
  parmi A (calcul à trou), B (trouver le bon résultat après une erreur) et
  C (comparer deux calculs). A et B ont au moins 3 opérations, avec des
  décimaux ou des parenthèses (« ajoute une opération ou une difficulté ») ;
- Division euclidienne : raisonner à l'envers (retrouver le diviseur, reste le
  plus grand possible, reste imposé, trois critères à la fois) et une grande
  division ;
- Division par un décimal : 3 ou 4 opérations ;
- Distributivité : un seul modèle avec facteur commun, les autres variés
  (développer, décomposer 98 ou 102, regrouper, « sachant que »).
Chaque correction explique la méthode. Tirage à tour de rôle (piocher).

Les anciens dictionnaires N4 de banque_n1_n6.py restent en place mais ne sont
plus tirés (voir banque_n1_n6.generer).
"""
import random
import re
from fractions import Fraction

from mathicap_format import nombre_fr

MOINS = "−"


# ---------------------------------------------------------------------------
# Outils : écriture et calcul exact sur le texte affiché
# ---------------------------------------------------------------------------

def _fr(valeur):
    """Fraction ou entier -> texte français (au plus 2 décimales, vérifié)."""
    f = Fraction(valeur)
    if f.denominator == 1:
        return nombre_fr(int(f))
    centiemes = f * 100
    if centiemes.denominator != 1:
        raise ValueError(f"plus de 2 décimales : {f}")
    return nombre_fr(round(float(f), 2))


def _num(valeur):
    """Valeur numérique attendue : int si entier, sinon float à 2 décimales."""
    f = Fraction(valeur)
    return int(f) if f.denominator == 1 else round(float(f), 2)


def _d(centiemes):
    """Décimal donné en centièmes."""
    return Fraction(centiemes, 100)


def evaluer(texte):
    """Valeur exacte d'un calcul écrit à la française (× ÷ − [ ] virgule)."""
    t = (texte.replace("×", "*").replace("÷", "/").replace(MOINS, "-")
         .replace("[", "(").replace("]", ")").replace("\u00a0", "").replace("\u202f", ""))
    t = re.sub(r"(?<=\d) (?=\d{3})", "", t)
    t = re.sub(r"\d+(?:,\d+)?", lambda m: f"Fraction('{m[0].replace(',', '.')}')", t)
    if not re.fullmatch(r"[Fraction('\d.)+\-*/ ]+", t):
        raise ValueError(texte)
    return eval(t, {"__builtins__": {}, "Fraction": Fraction})  # noqa: S307 - texte contrôlé


def _ok(*valeurs):
    """Toutes positives (strictement) et au plus 2 décimales."""
    return all(v > 0 and (Fraction(v) * 100).denominator == 1 for v in valeurs)


def _chaine(*etapes):
    return " = ".join(etapes)


# ---------------------------------------------------------------------------
# Style A : calcul à trou (3 opérations), on remonte le calcul
# ---------------------------------------------------------------------------

def _trou(expr_x, x, valeur_x, remontee):
    """expr_x : texte avec « … » ; remontee : étapes « donc … »."""
    resultat = evaluer(expr_x.replace("…", _fr(x)))
    question = f"{expr_x} = {_fr(resultat)}"
    correction = (f"On remonte le calcul en faisant les opérations inverses : "
                  f"{remontee(resultat)}. Vérification : {expr_x.replace('…', _fr(x))} = "
                  f"{_fr(resultat)}.")
    return question, _num(valeur_x), correction


def trou_dec(rang):
    while True:
        x = _d(random.randint(11, 99) * 10)
        a = _d(random.randint(101, 999))
        k = random.randint(2, 9)
        c = _d(random.randint(11, 99) * 10)
        if random.random() < 0.5:
            expr = f"(… + {_fr(a)}) × {k} {MOINS} {_fr(c)}"
            r = (x + a) * k - c
            if not _ok(r):
                continue

            def remontee(r, a=a, k=k, c=c):
                s1 = r + c
                return (f"(… + {_fr(a)}) × {k} = {_fr(r)} + {_fr(c)} = {_fr(s1)}, donc "
                        f"… + {_fr(a)} = {_fr(s1)} ÷ {k} = {_fr(s1 / k)}, donc "
                        f"… = {_fr(s1 / k)} {MOINS} {_fr(a)} = {_fr(s1 / k - a)}")
        else:
            x = x + a + _d(random.randint(1, 9) * 10)  # x > a
            expr = f"{k} × (… {MOINS} {_fr(a)}) + {_fr(c)}"
            r = k * (x - a) + c
            if not _ok(r, x):
                continue

            def remontee(r, a=a, k=k, c=c):
                s1 = r - c
                return (f"{k} × (… {MOINS} {_fr(a)}) = {_fr(r)} {MOINS} {_fr(c)} = {_fr(s1)}, donc "
                        f"… {MOINS} {_fr(a)} = {_fr(s1)} ÷ {k} = {_fr(s1 / k)}, donc "
                        f"… = {_fr(s1 / k)} + {_fr(a)} = {_fr(s1 / k + a)}")
        if _ok(x):
            return _trou(expr, x, x, remontee)


_DIVISEURS = (Fraction(2, 10), Fraction(4, 10), Fraction(5, 10), Fraction(8, 10),
              Fraction(12, 10), Fraction(15, 10), Fraction(25, 10))


def trou_div(rang):
    while True:
        d = random.choice(_DIVISEURS)
        q = Fraction(random.randint(11, 99), 10) if random.random() < 0.5 else random.randint(3, 30)
        c = _d(random.randint(11, 99) * 10)
        if random.random() < 0.5:
            x = q * d
            k = random.randint(2, 5)
            expr = f"(… ÷ {_fr(d)} + {_fr(c)}) × {k}"

            def remontee(r, d=d, c=c, k=k):
                s1 = r / k
                s2 = s1 - c
                return (f"… ÷ {_fr(d)} + {_fr(c)} = {_fr(r)} ÷ {k} = {_fr(s1)}, donc "
                        f"… ÷ {_fr(d)} = {_fr(s1)} {MOINS} {_fr(c)} = {_fr(s2)}, donc "
                        f"… = {_fr(s2)} × {_fr(d)} = {_fr(s2 * d)}")
        else:
            s = q * d
            a = _d(random.randint(1, 9) * 10)
            x = s - a
            expr = f"(… + {_fr(a)}) ÷ {_fr(d)} {MOINS} {_fr(c)}"
            if q <= c:
                continue

            def remontee(r, d=d, c=c, a=a):
                s1 = r + c
                return (f"(… + {_fr(a)}) ÷ {_fr(d)} = {_fr(r)} + {_fr(c)} = {_fr(s1)}, donc "
                        f"… + {_fr(a)} = {_fr(s1)} × {_fr(d)} = {_fr(s1 * d)}, donc "
                        f"… = {_fr(s1 * d)} {MOINS} {_fr(a)} = {_fr(s1 * d - a)}")
        if _ok(x, q) and _ok(evaluer(expr.replace("…", _fr(x)))):
            return _trou(expr, x, x, remontee)


def trou_pri(rang):
    while True:
        x = random.randint(3, 15)
        if random.random() < 0.5:
            a, c = random.randint(3, 9), random.randint(2, 6)
            b = c * random.randint(2, 9)
            expr = f"{a} × … {MOINS} {b} ÷ {c}"

            def remontee(r, a=a, b=b, c=c):
                s1 = r + b // c
                return (f"{b} ÷ {c} = {b // c}, donc {a} × … = {_fr(r)} + {b // c} = {s1}, "
                        f"donc … = {s1} ÷ {a} = {s1 // a}")
        else:
            b, c = random.randint(2, 9), random.randint(2, 6)
            d, e = random.randint(2, 9), random.randint(2, 9)
            expr = f"(… + {b}) × {c} {MOINS} {d} × {e}"

            def remontee(r, b=b, c=c, d=d, e=e):
                s1 = r + d * e
                return (f"{d} × {e} = {d * e}, donc (… + {b}) × {c} = {_fr(r)} + {d * e} = {s1}, "
                        f"donc … + {b} = {s1} ÷ {c} = {s1 // c}, donc … = {s1 // c} {MOINS} {b} "
                        f"= {s1 // c - b}")
        if _ok(evaluer(expr.replace("…", str(x)))):
            return _trou(expr, x, x, remontee)


def trou_dis(rang):
    if random.random() < 0.5:
        # k × … + k × b = R  (développer à l'envers), k décimal
        while True:
            k = random.choice((Fraction(25, 10), Fraction(15, 10), Fraction(5, 10), Fraction(12, 10)))
            x = random.randint(3, 20)
            b = _d(random.randint(1, 9) * 10)
            r = k * x + k * b
            if _ok(r, k * b):
                break
        expr = f"{_fr(k)} × … + {_fr(k)} × {_fr(b)}"
        q = f"{expr} = {_fr(r)}"
        return q, x, (f"{expr} = {_fr(k)} × (… + {_fr(b)}). Donc … + {_fr(b)} = {_fr(r)} ÷ {_fr(k)} "
                      f"= {_fr(r / k)}, et … = {_fr(r / k)} {MOINS} {_fr(b)} = {x}. "
                      f"Vérification : {_fr(k)} × {x} + {_fr(k)} × {_fr(b)} = {_fr(r)}.")
    # d × 98 = d × 100 − …  ou  d × 102 = d × 100 + …
    d = _d(random.randint(101, 999))
    n = random.choice((98, 102, 97, 103))
    ecart = abs(100 - n)
    signe = MOINS if n < 100 else "+"
    q = f"{_fr(d)} × {n} = {_fr(d)} × 100 {signe} …"
    return q, _num(d * ecart), (f"{n} = 100 {signe} {ecart}, donc {_fr(d)} × {n} = {_fr(d)} × 100 "
                                f"{signe} {_fr(d)} × {ecart}. Le nombre manquant est "
                                f"{_fr(d)} × {ecart} = {_fr(d * ecart)}.")


# ---------------------------------------------------------------------------
# Style B : trouver le bon résultat après une erreur fréquente
# ---------------------------------------------------------------------------
_PRENOMS = ("Sami", "Léa", "Tom", "Inès", "Nolan", "Lina", "Yanis", "Chloé", "Adam", "Jade")


def _gauche_droite(nombres, operations):
    """Calcul de gauche à droite (erreur fréquente), avec ses étapes."""
    v = Fraction(nombres[0])
    etapes = []
    for op, n in zip(operations, nombres[1:]):
        v = {"+": v + n, MOINS: v - n, "×": v * n, "÷": v / n}[op]
        etapes.append(v)
    return v, etapes


def _erreur(prenom, expr, faux, explication, bon_chaine, bon):
    question = f"{prenom} a calculé {expr} et a trouvé {_fr(faux)}. Quel est le bon résultat ?"
    return question, _num(bon), f"{explication} Le bon calcul : {bon_chaine}. Réponse : {_fr(bon)}."


def erreur_dec(rang):
    prenom = random.choice(_PRENOMS)
    while True:
        a = _d(random.randint(11, 99) * 10)
        b = _d(random.randint(101, 999))
        k = random.randint(2, 6)
        c = _d(random.randint(11, 99) * 10)
        expr = f"{_fr(a)} + {_fr(b)} × {k} {MOINS} {_fr(c)}"
        bon = a + b * k - c
        faux, etapes = _gauche_droite([a, b, k, c], ["+", "×", MOINS])
        if _ok(bon, faux, *etapes) and faux != bon:
            break
    return _erreur(prenom, expr, faux,
                   f"{prenom} a calculé de gauche à droite, sans faire la multiplication d'abord.",
                   _chaine(expr, f"{_fr(a)} + {_fr(b * k)} {MOINS} {_fr(c)}", _fr(a + b * k) + f" {MOINS} {_fr(c)}", _fr(bon)),
                   bon)


def erreur_div(rang):
    prenom = random.choice(_PRENOMS)
    while True:
        d = random.choice((Fraction(2, 10), Fraction(4, 10), Fraction(5, 10)))
        q = random.randint(6, 40)
        s = q * d
        a = _d(random.randint(1, int(s * 100) - 1)) if s > Fraction(1, 100) else None
        if a is None or (a * 100) % 10:
            continue
        b = s - a
        c = random.randint(1, 5)
        expr = f"({_fr(a)} + {_fr(b)}) ÷ {_fr(d)} {MOINS} {c}"
        bon = s / d - c
        faux = s * d - c if s * d > c else None
        if faux is not None and _ok(bon, faux, a, b) and faux != bon:
            break
    return _erreur(prenom, expr, faux,
                   f"{prenom} a multiplié par {_fr(d)} au lieu de diviser. Diviser par {_fr(d)} "
                   f"donne un résultat plus grand.",
                   _chaine(expr, f"{_fr(s)} ÷ {_fr(d)} {MOINS} {c}", f"{_fr(s / d)} {MOINS} {c}", _fr(bon)),
                   bon)


def erreur_pri(rang):
    prenom = random.choice(_PRENOMS)
    while True:
        a, b = random.randint(10, 40), random.randint(2, 9)
        c, d = random.randint(6, 12), random.randint(1, 5)
        f = random.randint(2, 5)
        e = f * random.randint(2, 9)
        expr = f"{a} + {b} × ({c} {MOINS} {d}) {MOINS} {e} ÷ {f}"
        bon = a + b * (c - d) - e // f
        faux, etapes = _gauche_droite([a, b, c - d, e, f], ["+", "×", MOINS, "÷"])
        if bon > 0 and faux != bon and faux.denominator == 1 and all(x > 0 for x in etapes):
            break
    return _erreur(prenom, expr, faux,
                   f"{prenom} a bien calculé la parenthèse, puis a calculé de gauche à droite, "
                   f"sans faire la multiplication et la division d'abord.",
                   _chaine(expr, f"{a} + {b} × {c - d} {MOINS} {e} ÷ {f}",
                           f"{a} + {b * (c - d)} {MOINS} {e // f}", _fr(bon)),
                   bon)


def erreur_dis(rang):
    prenom = random.choice(_PRENOMS)
    while True:
        k = random.choice((Fraction(25, 10), Fraction(15, 10), Fraction(5, 10), Fraction(12, 10), 3, 4))
        a = random.randint(4, 20)
        b = _d(random.randint(1, 9) * 10)
        c = random.randint(1, 6)
        expr = f"{_fr(k)} × ({a} + {_fr(b)}) {MOINS} {c}"
        bon = k * (a + b) - c
        faux = k * a + b - c
        if _ok(bon, faux, k * b) and faux != bon:
            break
    return _erreur(prenom, expr, faux,
                   f"{prenom} a oublié de multiplier {_fr(b)} par {_fr(k)} : il faut multiplier "
                   f"chaque terme de la parenthèse.",
                   _chaine(expr, f"{_fr(k)} × {a} + {_fr(k)} × {_fr(b)} {MOINS} {c}",
                           f"{_fr(k * a)} + {_fr(k * b)} {MOINS} {c}", _fr(bon)),
                   bon)


# ---------------------------------------------------------------------------
# Style C : comparer deux calculs (même nombres, parenthèses différentes)
# ---------------------------------------------------------------------------

def _comparer(e1, e2, chaine1, chaine2):
    v1, v2 = evaluer(e1), evaluer(e2)
    if random.random() < 0.5:
        e1, e2, v1, v2, chaine1, chaine2 = e2, e1, v2, v1, chaine2, chaine1
    grand = max(v1, v2)
    question = f"Écris le plus grand résultat : {e1} ou {e2}"
    return question, _num(grand), (f"{chaine1} et {chaine2}. Le plus grand résultat est "
                                   f"{_fr(grand)}. Réponse : {_fr(grand)}.")


def comparer_dec(rang):
    while True:
        a, b = _d(random.randint(11, 99) * 10), _d(random.randint(101, 999))
        k, c = random.randint(2, 6), _d(random.randint(11, 59) * 10)
        e1 = f"({_fr(a)} + {_fr(b)}) × {k} {MOINS} {_fr(c)}"
        e2 = f"{_fr(a)} + {_fr(b)} × ({k} {MOINS} {_fr(c)})"
        v1, v2 = evaluer(e1), evaluer(e2)
        if _ok(v1, v2, k - c) and v1 != v2:
            return _comparer(e1, e2,
                             _chaine(e1, f"{_fr(a + b)} × {k} {MOINS} {_fr(c)}", _fr(v1)),
                             _chaine(e2, f"{_fr(a)} + {_fr(b)} × {_fr(k - c)}", _fr(v2)))


def comparer_div(rang):
    while True:
        d = random.choice(_DIVISEURS)
        a = random.randint(2, 30)
        b = d * random.randint(2, 20)
        c = random.randint(1, 5)
        e1 = f"({a} + {_fr(b)}) ÷ {_fr(d)} {MOINS} {c}"
        e2 = f"{a} + {_fr(b)} ÷ {_fr(d)} {MOINS} {c}"
        v1, v2 = evaluer(e1), evaluer(e2)
        if _ok(v1, v2, (a + b) / d, b) and v1 != v2:
            return _comparer(e1, e2,
                             _chaine(e1, f"{_fr(a + b)} ÷ {_fr(d)} {MOINS} {c}", _fr(v1)),
                             _chaine(e2, f"{a} + {_fr(b / d)} {MOINS} {c}", _fr(v2)))


def comparer_pri(rang):
    while True:
        a, b, c, d = (random.randint(2, 12) for _ in range(4))
        e1 = f"{a} × {b} {MOINS} {c} + {d}"
        premiere = random.random() < 0.5
        e2 = (f"{a} × ({b} {MOINS} {c}) + {d}" if premiere
              else f"{a} × {b} {MOINS} ({c} + {d})")
        v1, v2 = evaluer(e1), evaluer(e2)
        if b > c and a * b > c + d and _ok(v1, v2) and v1 != v2:
            ch2 = (_chaine(e2, f"{a} × {b - c} + {d}", _fr(v2)) if premiere
                   else _chaine(e2, f"{a * b} {MOINS} {c + d}", _fr(v2)))
            return _comparer(e1, e2, _chaine(e1, f"{a * b} {MOINS} {c} + {d}", _fr(v1)), ch2)


def comparer_dis(rang):
    while True:
        k = random.choice((Fraction(5, 10), Fraction(25, 10), Fraction(15, 10), 3, 4))
        a = random.randint(4, 20)
        b = _d(random.randint(1, 9) * 10)
        e1 = f"{_fr(k)} × ({a} + {_fr(b)})"
        e2 = f"{_fr(k)} × {a} + {_fr(b)}"
        v1, v2 = evaluer(e1), evaluer(e2)
        if _ok(v1, v2) and v1 != v2:
            return _comparer(e1, e2,
                             _chaine(e1, f"{_fr(k)} × {a} + {_fr(k)} × {_fr(b)}",
                                     f"{_fr(k * a)} + {_fr(k * b)}", _fr(v1)),
                             _chaine(e2, f"{_fr(k * a)} + {_fr(b)}", _fr(v2)))


# ---------------------------------------------------------------------------
# Calculs directs nouveaux : Division par un décimal (3 ou 4 opérations) et
# Distributivité variée
# ---------------------------------------------------------------------------

def div_direct_1(rang):
    """(a ÷ d + b) × k, d décimal, k décimal (3 opérations)"""
    while True:
        d = random.choice(_DIVISEURS)
        q = random.randint(2, 15)
        a = q * d
        b = _d(random.randint(1, 9) * 50)
        k = random.choice((Fraction(4, 10), Fraction(2, 10), Fraction(5, 10), 2, 3))
        v = (q + b) * k
        if _ok(a, v):
            expr = f"({_fr(a)} ÷ {_fr(d)} + {_fr(b)}) × {_fr(k)}"
            return expr, _num(v), _chaine(expr, f"({q} + {_fr(b)}) × {_fr(k)}",
                                          f"{_fr(q + b)} × {_fr(k)}", _fr(v))


def div_direct_2(rang):
    """a ÷ (b + c) − e × f (4 opérations), b + c décimal"""
    while True:
        s = random.choice(_DIVISEURS + (Fraction(24, 10), Fraction(3, 10)))
        b = _d(random.randint(1, int(s * 10) - 1) * 10) if s > Fraction(1, 10) else None
        if b is None:
            continue
        c = s - b
        q = random.randint(3, 20)
        a = q * s
        e = _d(random.randint(1, 9) * 10)
        f = random.randint(2, 5)
        v = q - e * f
        if _ok(a, b, c, v) and b != c:
            expr = f"{_fr(a)} ÷ ({_fr(b)} + {_fr(c)}) {MOINS} {_fr(e)} × {f}"
            return expr, _num(v), _chaine(expr, f"{_fr(a)} ÷ {_fr(s)} {MOINS} {_fr(e)} × {f}",
                                          f"{q} {MOINS} {_fr(e * f)}", _fr(v))


def div_direct_3(rang):
    """(a + b) ÷ d − c, d décimal supérieur à 1 (3 opérations)"""
    while True:
        d = random.choice((Fraction(12, 10), Fraction(15, 10), Fraction(25, 10), Fraction(16, 10)))
        q = random.randint(3, 20)
        s = q * d
        a = _d(random.randint(1, max(2, int(s * 10) - 1)) * 10)
        b = s - a
        c = _d(random.randint(1, 9) * 10)
        v = q - c
        if _ok(a, b, v):
            expr = f"({_fr(a)} + {_fr(b)}) ÷ {_fr(d)} {MOINS} {_fr(c)}"
            return expr, _num(v), _chaine(expr, f"{_fr(s)} ÷ {_fr(d)} {MOINS} {_fr(c)}",
                                          f"{q} {MOINS} {_fr(c)}", _fr(v))


def dis_developper(rang):
    """développer avec des décimaux : k × (a + b) ou k × (a − b), puis + c"""
    while True:
        k = random.choice((Fraction(25, 10), Fraction(15, 10), Fraction(5, 10), Fraction(12, 10)))
        a = random.randint(4, 20)
        b = _d(random.randint(1, 9) * 10)
        c = _d(random.randint(1, 9) * 10)
        signe = random.choice(("+", MOINS))
        v = k * (a + b) + c if signe == "+" else k * (a - b) + c
        if _ok(v, k * b, a - b):
            expr = f"{_fr(k)} × ({a} {signe} {_fr(b)}) + {_fr(c)}"
            return expr, _num(v), _chaine(
                expr, f"{_fr(k)} × {a} {signe} {_fr(k)} × {_fr(b)} + {_fr(c)}",
                f"{_fr(k * a)} {signe} {_fr(k * b)} + {_fr(c)}", _fr(v))


def dis_decomposer(rang):
    """décomposer 98, 102, 99 ou 101 avec un décimal à 2 chiffres, puis − c"""
    while True:
        d = _d(random.randint(101, 999))
        n = random.choice((98, 102, 99, 101))
        ecart = abs(100 - n)
        signe = MOINS if n < 100 else "+"
        c = random.randint(1, 50)
        v = d * n - c
        if _ok(v):
            expr = f"{_fr(d)} × {n} {MOINS} {c}"
            return expr, _num(v), _chaine(
                expr, f"{_fr(d)} × 100 {signe} {_fr(d)} × {ecart} {MOINS} {c}",
                f"{_fr(d * 100)} {signe} {_fr(d * ecart)} {MOINS} {c}", _fr(v))


def dis_regrouper(rang):
    """regrouper pour simplifier : 2,5 × n × 4, 0,5 × n × 20, 1,25 × n × 8"""
    k, m = random.choice(((Fraction(25, 10), 4), (Fraction(5, 10), 20),
                          (Fraction(125, 100), 8), (Fraction(25, 100), 40)))
    n = random.randint(13, 99)
    expr = f"{_fr(k)} × {n} × {m}"
    v = k * n * m
    return expr, _num(v), (f"On regroupe {_fr(k)} × {m} = {_fr(k * m)} : "
                           f"{_chaine(expr, f'{_fr(k * m)} × {n}', _fr(v))}.")


# ---------------------------------------------------------------------------
# Division euclidienne : raisonner à l'envers
# ---------------------------------------------------------------------------

def euc_diviseur(rang):
    """retrouver le diviseur à partir du dividende, du quotient et du reste"""
    while True:
        d = random.randint(12, 40)
        q = random.randint(11, 40)
        r = random.randint(1, d - 1)
        n = d * q + r
        if n <= 1500 and r < q:  # r < q : le diviseur est le seul possible
            break
    expr = (f"On divise {_fr(n)} par un nombre : le quotient est {q} et le reste est {r}. "
            f"Quel est ce nombre ?")
    return expr, d, (f"{_fr(n)} = ce nombre × {q} + {r}, donc ce nombre × {q} = {_fr(n)} {MOINS} {r} "
                     f"= {_fr(n - r)}, et ce nombre = {_fr(n - r)} ÷ {q} = {d}. Le reste {r} est bien "
                     f"plus petit que {d}. Réponse : {d}.")


def euc_reste_max(rang):
    """dividende quand le reste est le plus grand possible"""
    d = random.randint(12, 40)
    q = random.randint(12, 60)
    n = d * q + d - 1
    expr = (f"Dans une division euclidienne, le diviseur est {d}, le quotient {q}, et le reste "
            f"est le plus grand possible. Quel est le dividende ?")
    return expr, n, (f"Le reste est toujours plus petit que le diviseur : le plus grand reste "
                     f"possible est {d - 1}. Dividende = {d} × {q} + {d - 1} = {_fr(d * q)} + {d - 1} "
                     f"= {_fr(n)}. Réponse : {_fr(n)}.")


def euc_reste_impose(rang):
    """plus grand nombre à 3 chiffres qui, divisé par k, donne un reste r"""
    k = random.randint(7, 25)
    q0, r0 = divmod(999, k)
    r = random.choice([x for x in range(1, k) if x != r0])  # jamais 999 lui-même
    n = q0 * k + r if r <= r0 else (q0 - 1) * k + r
    expr = (f"Le plus grand nombre à trois chiffres qui, divisé par {k}, donne un reste "
            f"de {r}")
    if r <= r0:
        detail = (f"999 = {k} × {q0} + {r0}. Le nombre cherché est {k} × {q0} + {r} = {n}, "
                  f"qui est bien plus petit que 1 000.")
    else:
        detail = (f"999 = {k} × {q0} + {r0}. {k} × {q0} + {r} = {_fr(q0 * k + r)} a quatre "
                  f"chiffres, donc on prend {k} × {q0 - 1} + {r} = {n}.")
    return expr, n, f"{detail} Réponse : {n}."


_TRIPLES = ((2, 3, 5), (2, 5, 9), (3, 4, 5), (4, 5, 9), (2, 3, 7), (3, 5, 7))


def euc_trois_criteres(rang):
    """plus petit nombre à 4 chiffres (ou plus grand à 3 chiffres) divisible par 3 nombres"""
    a, b, c = random.choice(_TRIPLES)
    m = a * b * c
    if random.random() < 0.5:
        q, r = divmod(1000, m)
        n = 1000 if r == 0 else (q + 1) * m
        expr = f"Le plus petit nombre à quatre chiffres divisible à la fois par {a}, par {b} et par {c}"
        return expr, n, (f"{a}, {b} et {c} n'ont aucun diviseur commun autre que 1 : un nombre "
                         f"divisible par les trois est un multiple de {a} × {b} × {c} = {m}. "
                         f"1 000 = {m} × {q} + {r}, donc le premier multiple de {m} à quatre "
                         f"chiffres est {m} × {q + 1} = {_fr(n)}. Réponse : {_fr(n)}.")
    q, r = divmod(999, m)
    n = q * m
    expr = f"Le plus grand nombre à trois chiffres divisible à la fois par {a}, par {b} et par {c}"
    return expr, n, (f"{a}, {b} et {c} n'ont aucun diviseur commun autre que 1 : un nombre "
                     f"divisible par les trois est un multiple de {a} × {b} × {c} = {m}. "
                     f"999 = {m} × {q} + {r}, donc le nombre cherché est {m} × {q} = {n}. "
                     f"Réponse : {n}.")


def euc_grande_division(rang):
    """division d'un nombre à 4 chiffres par un nombre à 2 chiffres"""
    from banque_n1_n6 import _division
    d = random.randint(13, 60)
    while True:
        q = random.randint(1000 // d + 1, 9999 // d)
        r = random.randint(1, d - 1)
        n = d * q + r
        if 1000 <= n <= 9999:
            return _division(n, d)


# ---------------------------------------------------------------------------
# Registre N4
# ---------------------------------------------------------------------------
CONSIGNE_STYLES = "Calcule, complète ou réponds :"


def _directs_anciens(nom_dico, idents):
    import banque_n1_n6 as b
    dico = getattr(b, nom_dico)[4]
    return {i: dico[i] for i in idents}


def registre():
    """Parties du N4 : modèles « Calcule » (directs) et autres styles."""
    import banque_n1_n6 as b
    return {
        b.PARTIE_DECIMAUX: {
            "code": "DEC",
            "directs": dict(b.GABARITS_CALCUL_DECIMAUX[4]),
            "styles": {"N4-DEC-A": trou_dec, "N4-DEC-B": erreur_dec, "N4-DEC-C": comparer_dec},
        },
        b.PARTIE_DIVISION_DECIMAL: {
            "code": "DIV",
            "directs": {**_directs_anciens("GABARITS_CALCUL_DIVISION_DECIMAL",
                                           ("N4-DIV-G1", "N4-DIV-G4")),
                        "N4-DIV-G6": div_direct_1, "N4-DIV-G7": div_direct_2,
                        "N4-DIV-G8": div_direct_3},
            "styles": {"N4-DIV-A": trou_div, "N4-DIV-B": erreur_div, "N4-DIV-C": comparer_div},
        },
        b.PARTIE_PRIORITES: {
            "code": "PRI",
            "directs": dict(b.GABARITS_CALCUL_PRIORITES[4]),
            "styles": {"N4-PRI-A": trou_pri, "N4-PRI-B": erreur_pri, "N4-PRI-C": comparer_pri},
        },
        b.PARTIE_DISTRIBUTIVITE: {
            "code": "DIS",
            "directs": {**_directs_anciens("GABARITS_CALCUL_DISTRIBUTIVITE",
                                           ("N4-DIS-G1", "N4-DIS-G5")),
                        "N4-DIS-G6": dis_developper, "N4-DIS-G7": dis_decomposer,
                        "N4-DIS-G8": dis_regrouper},
            "styles": {"N4-DIS-A": trou_dis, "N4-DIS-B": erreur_dis, "N4-DIS-C": comparer_dis},
        },
        b.PARTIE_DIVISION_EUCLIDIENNE: {
            "code": "EUC",
            "directs": {"N4-EUC-G6": euc_diviseur, "N4-EUC-G7": euc_reste_max,
                        "N4-EUC-G8": euc_reste_impose, "N4-EUC-G9": euc_trois_criteres,
                        "N4-EUC-G10": euc_grande_division},
            "styles": {},
        },
    }


def generer_partie(partie, sac=None):
    """Exercice N4 de 4 questions. Parties de calcul : 2 « Calcule » + 2 autres
    styles (tirés à tour de rôle) ; Division euclidienne : 4 modèles."""
    import banque_n1_n6 as b
    from banque_n2_competences import SAC_PAR_DEFAUT
    sac = SAC_PAR_DEFAUT if sac is None else sac
    entree = registre().get(partie)
    if entree is None:
        return None
    code = entree["code"]
    directs, styles = entree["directs"], entree["styles"]
    if styles:
        choix = (b.piocher(sac, f"N4 directs {code}", list(directs), 2)
                 + b.piocher(sac, f"N4 styles {code}", list(styles), 2))
        gabarits = {i: directs.get(i) or styles[i] for i in choix}
        consigne = CONSIGNE_STYLES
    else:
        choix = b.piocher(sac, f"N4 directs {code}", list(directs), 4)
        gabarits = {i: directs[i] for i in choix}
        consigne = b.CONSIGNE_EUCLIDIENNE
    exercice = b._exercice_calcul(4, gabarits, consigne, f"N4-{code}")
    exercice["mathicap_partie"] = partie
    return exercice
