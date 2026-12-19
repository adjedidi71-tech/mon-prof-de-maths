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


_DIVISEURS = (Fraction(2, 10), Fraction(4, 10), Fraction(5, 10), Fraction(8, 10),
              Fraction(12, 10), Fraction(15, 10), Fraction(25, 10))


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


def _erreur(prenom, expr, faux, explication, bon_chaine, bon, faux_texte):
    """`faux_texte` : le calcul fait par l'élève fictif, écrit avec des
    parenthèses ; la correction le montre étape par étape (relecture externe
    du 19/12/2026, choix d'Amor : rendre le diagnostic vérifiable)."""
    from banque_n5 import etapes
    ecritures, valeurs = etapes(faux_texte)
    assert valeurs[-1] == faux, (faux_texte, faux)
    question = f"{prenom} a calculé {expr} et a trouvé {_fr(faux)}. Quel est le bon résultat ?"
    return question, _num(bon), (f"{explication} Son calcul : {' = '.join(ecritures)}. "
                                 f"Le bon calcul : {bon_chaine}. Réponse : {_fr(bon)}.")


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
                   bon, f"({_fr(a)} + {_fr(b)}) × {k} {MOINS} {_fr(c)}")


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
                   bon, f"({_fr(a)} + {_fr(b)}) × {_fr(d)} {MOINS} {c}")


def erreur_pri(rang):
    prenom = random.choice(_PRENOMS)
    while True:
        a, b = random.randint(10, 40), random.randint(2, 9)
        c, d = random.randint(6, 12), random.randint(1, 5)
        e = random.randint(2, 30)
        expr = f"{a} + {b} × ({c} {MOINS} {d}) {MOINS} {e}"
        bon = a + b * (c - d) - e
        faux, etapes = _gauche_droite([a, b, c - d, e], ["+", "×", MOINS])
        if bon > 0 and faux != bon and all(x > 0 for x in etapes):
            break
    return _erreur(prenom, expr, faux,
                   f"{prenom} a bien calculé la parenthèse, puis a calculé de gauche à droite, "
                   f"sans faire la multiplication d'abord.",
                   _chaine(expr, f"{a} + {b} × {c - d} {MOINS} {e}",
                           f"{a} + {b * (c - d)} {MOINS} {e}", _fr(bon)),
                   bon, f"({a} + {b}) × {c - d} {MOINS} {e}")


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
                   bon, f"{_fr(k)} × {a} + {_fr(b)} {MOINS} {c}")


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
        c = random.randint(1, 5)
        e1 = f"{_fr(k)} × ({a} + {_fr(b)}) {MOINS} {c}"
        e2 = f"{_fr(k)} × {a} + {_fr(b)} {MOINS} {c}"
        v1, v2 = evaluer(e1), evaluer(e2)
        if _ok(v1, v2, k * a + b) and v1 != v2:
            return _comparer(e1, e2,
                             _chaine(e1, f"{_fr(k)} × {a} + {_fr(k)} × {_fr(b)} {MOINS} {c}",
                                     f"{_fr(k * a)} + {_fr(k * b)} {MOINS} {c}", _fr(v1)),
                             _chaine(e2, f"{_fr(k * a)} + {_fr(b)} {MOINS} {c}", _fr(v2)))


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


def _decomposer(a, facteur):
    """a × 9,9 = a × 10 − a × 0,1, etc. Renvoie (étape décomposée, étape calculée)."""
    base, ecart, signe = {
        Fraction(99, 10): (10, Fraction(1, 10), MOINS),
        Fraction(101, 10): (10, Fraction(1, 10), "+"),
        Fraction(99, 100): (1, Fraction(1, 100), MOINS),
        Fraction(101, 100): (1, Fraction(1, 100), "+"),
    }[facteur]
    return (f"{a} × {base} {signe} {a} × {_fr(ecart)}",
            f"{_fr(a * base)} {signe} {_fr(a * ecart)}")


def dis_decomposer(rang):
    """a × 9,9 + b × 1,01 (ou 10,1, 0,99) : décomposer un facteur décimal,
    3 opérations (test d'Amor du 17/12 : « 8,28 × 102 − 50 » trop simple)."""
    while True:
        f1, f2 = random.sample((Fraction(99, 10), Fraction(101, 10),
                                Fraction(99, 100), Fraction(101, 100)), 2)
        a, b = random.randint(12, 89), random.randint(12, 89)
        v = a * f1 + b * f2
        if _ok(v) and a != b:
            break
    expr = f"{a} × {_fr(f1)} + {b} × {_fr(f2)}"
    d1, c1 = _decomposer(a, f1)
    d2, c2 = _decomposer(b, f2)
    return expr, _num(v), (f"On décompose chaque facteur décimal : "
                           f"{_chaine(expr, f'{d1} + {d2}', f'{c1} + {c2}', f'{_fr(a * f1)} + {_fr(b * f2)}', _fr(v))}.")


def dis_sachant_trois(rang):
    """Sachant k × a, k × b, k × c, calculer k × abc (manuel Nathan, ex. 84 p. 27)."""
    k = random.choice([v for v in range(12, 50) if v % 10])
    a, b, c = random.sample(range(1, 10), 3)
    n = 100 * a + 10 * b + c
    donnes = sorted((a, b, c))
    expr = (f"Sachant que {', '.join(f'{k} × {x} = {k * x}' for x in donnes[:2])} et "
            f"{k} × {donnes[2]} = {k * donnes[2]}, calcule {k} × {n}")
    v = k * n
    return expr, v, (f"{n} = {100 * a} + {10 * b} + {c}, donc {k} × {n} = {k} × {a} × 100 + "
                     f"{k} × {b} × 10 + {k} × {c} = {_fr(k * a * 100)} + {_fr(k * b * 10)} + "
                     f"{k * c} = {_fr(v)}.")


def dis_facteur_commun(rang):
    """k × a + k × b − c avec a + b = 100 (4 opérations ; remplace
    « 42 × 48 + 42 × 60 − 42 × 8 », qui en avait 5)."""
    while True:
        k = random.randint(12, 99)
        a = random.randint(11, 89)
        b = 100 - a
        c = random.randint(10, 99)
        if a != b:
            break
    expr = f"{k} × {a} + {k} × {b} {MOINS} {c}"
    v = k * 100 - c
    return expr, v, ("On met " + str(k) + " en facteur : "
                     + _chaine(expr, f"{k} × ({a} + {b}) {MOINS} {c}", f"{k} × 100 {MOINS} {c}",
                               f"{_fr(k * 100)} {MOINS} {c}", _fr(v)) + ".")


def pri_direct_1(rang):
    """a − b × (c + d) + e (4 opérations ; remplace N4-PRI-G1, qui en avait 5)."""
    while True:
        b, c, d = random.randint(2, 9), random.randint(3, 9), random.randint(2, 8)
        p = b * (c + d)
        a = p + random.randint(5, 40)
        e = random.randint(2, 30)
        v = a - p + e
        expr = f"{a} {MOINS} {b} × ({c} + {d}) + {e}"
        return expr, v, _chaine(expr, f"{a} {MOINS} {b} × {c + d} + {e}",
                                f"{a} {MOINS} {p} + {e}", f"{a - p} + {e}", _fr(v))


def pri_direct_2(rang):
    """N ÷ (a + b) + c × d (4 opérations ; remplace N4-PRI-G2, qui en avait 6)."""
    a, b = random.randint(2, 9), random.randint(2, 9)
    q = random.randint(2, 9)
    n = (a + b) * q
    c, d = random.randint(2, 9), random.randint(2, 12)
    v = q + c * d
    expr = f"{n} ÷ ({a} + {b}) + {c} × {d}"
    return expr, v, _chaine(expr, f"{n} ÷ {a + b} + {c} × {d}", f"{q} + {c * d}", _fr(v))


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


_TRIPLES = ((2, 3, 5), (2, 5, 9), (3, 4, 5), (4, 5, 9), (2, 3, 7), (3, 5, 7),
            (2, 5, 7), (3, 4, 7), (2, 7, 9))


# Triples dont deux nombres ont un diviseur commun (demande d'Amor du
# 18/12/2026 : « fais parfois que x et y soient divisibles entre eux »).
_TRIPLES_LIES = ((2, 4, 5), (2, 4, 9), (3, 6, 5), (3, 6, 7), (4, 6, 5), (6, 9, 5),
                 (4, 10, 3), (2, 6, 7), (6, 4, 7), (10, 4, 9))


def euc_trois_criteres(rang):
    """nombre divisible par 3 nombres, avec 4 bornes possibles (test d'Amor du
    18/12/2026 : ne pas se limiter au plus grand nombre à trois chiffres) ;
    une fois sur deux, deux des trois nombres ont un diviseur commun."""
    from banque_n5 import explication_multiple_commun
    nombres = list(random.choice(_TRIPLES if random.random() < 0.5 else _TRIPLES_LIES))
    random.shuffle(nombres)
    a, b, c = nombres
    m, rappel = explication_multiple_commun(nombres)
    forme = random.randint(0, 3)
    if forme == 0:
        borne, sens = 1000, "petit"
        expr = f"Le plus petit nombre à quatre chiffres divisible à la fois par {a}, par {b} et par {c}"
    elif forme == 1:
        borne, sens = 999, "grand"
        expr = f"Le plus grand nombre à trois chiffres divisible à la fois par {a}, par {b} et par {c}"
    else:
        while True:
            borne = random.randint(max(150, 2 * m), 950)
            if borne % m:
                break
        sens = "petit" if forme == 2 else "grand"
        mot = "supérieur à" if sens == "petit" else "inférieur à"
        expr = (f"Le plus {sens} nombre {mot} {borne} divisible à la fois par {a}, par {b} "
                f"et par {c}")
    q, r = divmod(borne, m)
    if sens == "grand":
        n = q * m
        fin = f"donc le nombre cherché est {_fr(m)} × {q} = {_fr(n)}."
    elif forme == 0 and r == 0:
        n = borne
        fin = f"donc le nombre cherché est {_fr(n)}."
    else:
        n = (q + 1) * m
        fin = f"donc le nombre cherché est {_fr(m)} × {q + 1} = {_fr(n)}."
    return expr, n, (f"{rappel}{_fr(borne)} = {_fr(m)} × {q} + {r}, {fin} Réponse : {_fr(n)}.")


def _diviseurs(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def euc_diviseur_commun(rang):
    """plus grand diviseur commun à deux nombres (manuel, ex. 72 ; sans le mot PGCD)"""
    from math import gcd
    while True:
        g = random.randint(2, 15)
        m, k = random.sample(range(2, 8), 2)
        a, b = sorted((g * m, g * k))
        # Deux nombres d'au moins 2 chiffres (test d'Amor du 18/12/2026 : « 6 et 10 » trop simple)
        if gcd(m, k) == 1 and b <= 100 and a >= 12 and a != g:
            break
    communs = [d for d in _diviseurs(a) if b % d == 0]
    expr = f"Le plus grand diviseur commun à {a} et {b}"
    return expr, g, (f"Diviseurs de {a} : {', '.join(map(str, _diviseurs(a)))}. Parmi eux, ceux "
                     f"qui divisent aussi {b} : {', '.join(map(str, communs))}. Le plus grand est "
                     f"{g}. Réponse : {g}.")


def euc_multiple_commun(rang):
    """plus petit multiple commun à deux nombres, autre que 0 (manuel, ex. 73 ;
    sans le mot PPCM)"""
    from math import gcd
    while True:
        a, b = sorted(random.sample(range(4, 21), 2))
        p = a * b // gcd(a, b)
        if b % a and p <= 8 * b:  # pas un multiple de l'autre, liste courte
            break
    multiples = [str(b * i) for i in range(1, p // b + 1)]
    expr = f"Le plus petit multiple commun à {a} et {b}, autre que 0"
    return expr, p, (f"On écrit les multiples de {b} : {', '.join(multiples)}. Le premier qui est "
                     f"aussi un multiple de {a} est {_fr(p)} ({_fr(p)} = {a} × {p // a}). "
                     f"Réponse : {_fr(p)}.")


def euc_reste_commun(rang):
    """plus petit nombre qui, divisé par a et par b, donne le même reste
    (modèle du N5 déplacé tel quel en N4 : demande d'Amor du 18/12/2026)"""
    from banque_n5 import euc5_reste_commun
    return euc5_reste_commun(rang)


def euc_frise(rang):
    """place dans un motif qui se répète, grâce au reste (manuel, ex. 78-79)"""
    k = random.randint(4, 9)
    while True:
        n = random.randint(40, 250)
        q, r = divmod(n, k)
        if r:
            break
    objet = random.choice(("perles", "carrés", "drapeaux", "tuiles"))
    expr = (f"Un motif de {k} {objet} se répète sans fin. À quelle place du motif (de 1 à {k}) "
            f"se trouve le {n}e élément ?")
    return expr, r, (f"{n} = {k} × {q} + {r} : on a {q} motifs complets, puis le {n}e élément "
                     f"est le {'1er' if r == 1 else f'{r}e'} du motif suivant. Réponse : {r}.")


def div_quotient_donne(rang):
    """« On donne 612 ÷ 34 = 18. Calcule 6,12 ÷ 0,34 » (manuel, ex. 35 et 40)"""
    while True:
        q, d = random.randint(12, 60), random.randint(12, 60)
        n = q * d
        if d % 10 == 0 or n % 10 == 0:
            continue
        i, j = random.choice(((-2, -2), (-1, -1), (-1, -2), (-2, -1), (0, -1), (-1, 0)))
        a, b = Fraction(n) * Fraction(10) ** i, Fraction(d) * Fraction(10) ** j
        v = a / b
        if _ok(a, b, v):
            break
    puissance = 10 ** (-j)
    a2 = a * puissance
    expr = f"On donne {_fr(n)} ÷ {d} = {q}. Calcule {_fr(a)} ÷ {_fr(b)}"
    if a2 == n:
        detail = f"donc le quotient est {q}"
    elif a2 < n:
        rapport = n / a2
        detail = (f"{_fr(a2)} est {_fr(rapport)} fois plus petit que {_fr(n)}, donc le quotient "
                  f"aussi : {q} ÷ {_fr(rapport)} = {_fr(v)}")
    else:
        rapport = a2 / n
        detail = (f"{_fr(a2)} est {_fr(rapport)} fois plus grand que {_fr(n)}, donc le quotient "
                  f"aussi : {q} × {_fr(rapport)} = {_fr(v)}")
    debut = ("Le diviseur est déjà entier. " if puissance == 1 else
             f"On rend le diviseur entier : on multiplie les deux nombres par {_fr(puissance)}. "
             f"{_fr(a)} ÷ {_fr(b)} = {_fr(a2)} ÷ {d}, ")
    if puissance == 1:
        detail = detail[0].upper() + detail[1:]
    return expr, _num(v), f"{debut}{detail}. Réponse : {_fr(v)}."


def pri_phrase(rang):
    """traduire une phrase en calcul, 3 opérations, avec un décimal
    (manuel, ex. 54 et 111)"""
    while True:
        a = Fraction(random.choice([n for n in range(11, 100) if n % 10]), 10)
        b, c, d = (random.randint(2, 15) for _ in range(3))
        forme = random.randint(0, 3)
        if forme == 0:
            phrase = f"le produit de la somme de {_fr(a)} et {b} par la différence de {c} et {d}"
            expr = f"({_fr(a)} + {b}) × ({c} {MOINS} {d})"
            etape = f"{_fr(a + b)} × {c - d}"
        elif forme == 1:
            c = d * random.randint(2, 9)
            phrase = f"la somme du produit de {_fr(a)} par {b} et du quotient de {c} par {d}"
            expr = f"{_fr(a)} × {b} + {c} ÷ {d}"
            etape = f"{_fr(a * b)} + {c // d}"
        elif forme == 2:
            phrase = (f"la différence entre le produit de {_fr(a)} par {b} et la somme de "
                      f"{c} et {d}")
            expr = f"{_fr(a)} × {b} {MOINS} ({c} + {d})"
            etape = f"{_fr(a * b)} {MOINS} {c + d}"
        else:
            q = random.randint(2, 9)
            n = (b + c) * q
            phrase = (f"le quotient de {n} par la somme de {b} et {c}, auquel on ajoute le "
                      f"produit de {_fr(a)} par {d}")
            expr = f"{n} ÷ ({b} + {c}) + {_fr(a)} × {d}"
            etape = f"{q} + {_fr(a * d)}"
        v = evaluer(expr)
        if _ok(v) and not (forme == 0 and c - d < 2):
            break
    return (f"Calcule {phrase}", _num(v),
            f"On traduit la phrase en calcul : {expr}. Puis on calcule : "
            f"{_chaine(expr, etape, _fr(v))}. Réponse : {_fr(v)}.")


def dec_enchainement(rang):
    """enchaîner 4 opérations dans l'ordre (programme à l'endroit, manuel ex. 39 et 98)"""
    import banque_trous as t
    while True:
        x = Fraction(random.randint(11, 99), 10)
        ops = random.sample(["+", MOINS, "×", "÷"], 4)
        valeurs_op = {"+": _d(random.randint(11, 999)), MOINS: _d(random.randint(11, 499)),
                      "×": random.choice((2, 3, 4, 5, Fraction(15, 10), Fraction(25, 10))),
                      "÷": random.choice((2, 4, 5, Fraction(5, 10), Fraction(2, 10)))}
        etapes = [(op, valeurs_op[op]) for op in ops]
        if any(n1 == n2 and {o1, o2} == {"×", "÷"} for (o1, n1), (o2, n2) in zip(etapes, etapes[1:])):
            continue
        valeurs = t._programme_valide(x, etapes)
        if valeurs:
            break
    verbes = {"+": "on ajoute {}", MOINS: "on soustrait {}", "×": "on multiplie par {}",
              "÷": "on divise par {}"}
    texte = ", ".join(verbes[op].format(_fr(n)) for op, n in etapes[:-1])
    texte += f", puis {verbes[etapes[-1][0]].format(_fr(etapes[-1][1]))}"
    expr = f"On choisit {_fr(x)} : {texte}. Quel nombre obtient-on ?"
    detail = " ; ".join(f"{_fr(a)} {op} {_fr(n)} = {_fr(b)}"
                        for (op, n), a, b in zip(etapes, valeurs, valeurs[1:]))
    return expr, _num(valeurs[-1]), (f"On fait les opérations dans l'ordre donné : {detail}. "
                                     f"Réponse : {_fr(valeurs[-1])}.")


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


def _anciens_sauf(nom_dico, exclus):
    import banque_n1_n6 as b
    return {i: g for i, g in getattr(b, nom_dico)[4].items() if i not in exclus}


def registre(sac=None):
    """Parties du N4 : modèles « Calcule » (directs), question à trou et
    autres styles (B : erreur à corriger, C : comparer)."""
    import banque_n1_n6 as b
    import banque_trous
    trous = banque_trous.trous_par_partie(4, sac)
    return {
        b.PARTIE_DECIMAUX: {
            "code": "DEC",
            "directs": {**b.GABARITS_CALCUL_DECIMAUX[4], "N4-DEC-G6": dec_enchainement},
            "trou": trous[b.PARTIE_DECIMAUX],
            "styles": {"N4-DEC-B": erreur_dec, "N4-DEC-C": comparer_dec},
        },
        b.PARTIE_DIVISION_DECIMAL: {
            "code": "DIV",
            "directs": {**_directs_anciens("GABARITS_CALCUL_DIVISION_DECIMAL",
                                           ("N4-DIV-G1", "N4-DIV-G4")),
                        "N4-DIV-G6": div_direct_1, "N4-DIV-G7": div_direct_2,
                        "N4-DIV-G8": div_direct_3, "N4-DIV-G9": div_quotient_donne},
            "trou": trous[b.PARTIE_DIVISION_DECIMAL],
            "styles": {"N4-DIV-B": erreur_div, "N4-DIV-C": comparer_div},
        },
        b.PARTIE_PRIORITES: {
            "code": "PRI",
            # N4-PRI-G1 (5 opérations) et N4-PRI-G2 (6) remplacés : 3 ou 4
            # opérations en N4 (Amor, 17/12/2026).
            "directs": {**_anciens_sauf("GABARITS_CALCUL_PRIORITES", ("N4-PRI-G1", "N4-PRI-G2")),
                        "N4-PRI-G6": pri_direct_1, "N4-PRI-G7": pri_direct_2,
                        "N4-PRI-G8": pri_phrase},
            "trou": trous[b.PARTIE_PRIORITES],
            "styles": {"N4-PRI-B": erreur_pri, "N4-PRI-C": comparer_pri},
        },
        b.PARTIE_DISTRIBUTIVITE: {
            "code": "DIS",
            "directs": {"N4-DIS-G6": dis_developper, "N4-DIS-G9": dis_facteur_commun,
                        "N4-DIS-G10": dis_decomposer, "N4-DIS-G11": dis_sachant_trois},
            "trou": trous[b.PARTIE_DISTRIBUTIVITE],
            "styles": {"N4-DIS-B": erreur_dis, "N4-DIS-C": comparer_dis},
        },
        b.PARTIE_DIVISION_EUCLIDIENNE: {
            "code": "EUC",
            "directs": {"N4-EUC-G6": euc_diviseur, "N4-EUC-G7": euc_reste_max,
                        "N4-EUC-G8": euc_reste_impose, "N4-EUC-G9": euc_trois_criteres,
                        "N4-EUC-G10": euc_grande_division, "N4-EUC-G11": euc_diviseur_commun,
                        "N4-EUC-G12": euc_multiple_commun, "N4-EUC-G13": euc_frise,
                        # reste imposé par deux diviseurs, venu du N5 tel quel (Amor, 18/12/2026)
                        "N4-EUC-G14": euc_reste_commun},
            "trou": None,
            "styles": {},
        },
    }


def generer_partie(partie, sac=None):
    """Exercice N4 de 4 questions. Parties de calcul : 2 « Calcule », 1 question
    à trou (programme de calcul de 4 étapes) et 1 autre style (erreur ou
    comparaison), tirés à tour de rôle ; Division euclidienne : 4 modèles."""
    import banque_n1_n6 as b
    from banque_n2_competences import SAC_PAR_DEFAUT
    sac = SAC_PAR_DEFAUT if sac is None else sac
    entree = registre(sac).get(partie)
    if entree is None:
        return None
    code = entree["code"]
    directs, styles = entree["directs"], entree["styles"]
    if styles:
        choix = (b.piocher(sac, f"N4 directs {code}", list(directs), 2)
                 + b.piocher(sac, f"N4 styles {code}", list(styles), 1))
        gabarits = {i: directs.get(i) or styles[i] for i in choix}
        consigne = CONSIGNE_STYLES
    else:
        choix = b.piocher(sac, f"N4 directs {code}", list(directs), 4)
        gabarits = {i: directs[i] for i in choix}
        consigne = b.CONSIGNE_EUCLIDIENNE
    exercice = b._exercice_calcul(4, gabarits, consigne, f"N4-{code}", trou=entree["trou"])
    exercice["mathicap_partie"] = partie
    return exercice
