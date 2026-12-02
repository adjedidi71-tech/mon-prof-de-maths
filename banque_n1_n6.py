"""MathiCap - banque locale des niveaux N1 à N6 du chapitre 1 (lot 1, 2/12/2026).

Référentiel N1-N9 validé par Amor le 2 décembre 2026 :
- N1 à N3 (« Mes automatismes ») : calcul pur, sans énoncé rédigé ;
- N4 et N5 (« Je m'entraîne ») : calculs composés ;
- N6 (« Je m'entraîne ») : problèmes simples, pour préparer N7 ;
- 4 questions par exercice, une case par question, sans sous-question ;
- la difficulté monte d'un niveau à l'autre et de la question 1 à la 4 ;
- au moins 3 gabarits par case, chacun avec un identifiant ;
- conventions du guide § 11 : virgule décimale, espace des milliers,
  signe « − », aucun résultat négatif, même intermédiaire.

Lot 1 : partie pilote « Priorités opératoires ». Les autres parties
restent dans `generer_exercice()` d'app.py jusqu'à leur lot.

Format rendu : le même dictionnaire que les autres générateurs
(`enonce`, `correction`, `reponse_attendue`, `champs_reponse`). Les
exercices de calcul (N1 à N5) ont des champs `calcul_1` à `calcul_4` : l'appli
affiche chaque calcul à côté de sa case. La saisie et le score passent par
`mathicap_saisie.py`, comme pour N7 à N9.
"""
import random

from mathicap_format import nombre_fr

MOINS = "−"
PARTIE_PRIORITES = "Priorités opératoires"
NOMBRE_QUESTIONS = 4


def _fr(valeur):
    """Nombre à la française. Les flottants sont d'abord arrondis à 2 décimales."""
    if isinstance(valeur, float):
        valeur = round(valeur, 2)
        if valeur.is_integer():
            valeur = int(valeur)
    return nombre_fr(valeur)


def _r(valeur):
    """Valeur interne propre : entier si possible, sinon arrondi à 2 décimales."""
    valeur = round(valeur, 2)
    return int(valeur) if float(valeur).is_integer() else valeur


def _chaine(*etapes):
    """« a = b = c » : les étapes successives d'un calcul."""
    return " = ".join(etapes)


# ---------------------------------------------------------------------------
# Gabarits de calcul. Chaque fonction reçoit le rang de la question (0 à 3)
# et renvoie (expression, valeur, correction). Le rang fait grandir les nombres.
# ---------------------------------------------------------------------------

# N1 : la multiplication avant l'addition ou la soustraction.

def n1_g1(rang):
    """a + b × c"""
    a = random.randint(2, 10 + 5 * rang)
    b = random.randint(2, 5 + rang)
    c = random.randint(2, 5 + rang)
    p = b * c
    v = a + p
    expr = f"{a} + {b} × {c}"
    return expr, v, _chaine(expr, f"{a} + {p}", f"{v}")


def n1_g2(rang):
    """a − b × c, avec a > b × c"""
    b = random.randint(2, 4 + rang)
    c = random.randint(2, 5 + rang)
    p = b * c
    a = p + random.randint(1, 10 + 5 * rang)
    v = a - p
    expr = f"{a} {MOINS} {b} × {c}"
    return expr, v, _chaine(expr, f"{a} {MOINS} {p}", f"{v}")


def n1_g3(rang):
    """a × b + c × d"""
    a, b, c, d = (random.randint(2, 4 + rang) for _ in range(4))
    p1, p2 = a * b, c * d
    v = p1 + p2
    expr = f"{a} × {b} + {c} × {d}"
    return expr, v, _chaine(expr, f"{p1} + {p2}", f"{v}")


# N2 : parenthèses et division exacte.

def n2_g1(rang):
    """(a + b) × c"""
    a = random.randint(2, 8 + 4 * rang)
    b = random.randint(2, 8 + 4 * rang)
    c = random.randint(2, 4 + rang)
    s = a + b
    v = s * c
    expr = f"({a} + {b}) × {c}"
    return expr, v, _chaine(expr, f"{s} × {c}", _fr(v))


def n2_g2(rang):
    """a × (b − c), avec b > c"""
    a = random.randint(2, 4 + rang)
    c = random.randint(2, 6 + 3 * rang)
    d = random.randint(1, 5 + 2 * rang)
    b = c + d
    v = a * d
    expr = f"{a} × ({b} {MOINS} {c})"
    return expr, v, _chaine(expr, f"{a} × {d}", _fr(v))


def n2_g3(rang):
    """a + b ÷ c, division exacte"""
    c = random.randint(2, 5 + rang)
    q = random.randint(2, 5 + rang)
    b = c * q
    a = random.randint(2, 10 + 5 * rang)
    v = a + q
    expr = f"{a} + {b} ÷ {c}"
    return expr, v, _chaine(expr, f"{a} + {q}", _fr(v))


# N3 : priorité et parenthèse dans le même calcul.

def n3_g1(rang):
    """a − b × (c + d), avec a > b × (c + d)"""
    b = random.randint(2, 4 + rang)
    c = random.randint(2, 4 + rang)
    d = random.randint(2, 4 + rang)
    s = c + d
    p = b * s
    a = p + random.randint(1, 10 + 5 * rang)
    v = a - p
    expr = f"{a} {MOINS} {b} × ({c} + {d})"
    return expr, v, _chaine(expr, f"{a} {MOINS} {b} × {s}", f"{a} {MOINS} {p}", f"{v}")


def n3_g2(rang):
    """(a + b) × (c − d), avec c > d"""
    a = random.randint(2, 6 + 2 * rang)
    b = random.randint(2, 6 + 2 * rang)
    d = random.randint(2, 5 + rang)
    c = d + random.randint(1, 3 + rang)
    s, e = a + b, c - d
    v = s * e
    expr = f"({a} + {b}) × ({c} {MOINS} {d})"
    return expr, v, _chaine(expr, f"{s} × {e}", _fr(v))


def n3_g3(rang):
    """a ÷ b + c × d, division exacte"""
    b = random.randint(2, 4 + rang)
    q = random.randint(2, 5 + rang)
    a = b * q
    c = random.randint(2, 4 + rang)
    d = random.randint(2, 5 + rang)
    p = c * d
    v = q + p
    expr = f"{a} ÷ {b} + {c} × {d}"
    return expr, v, _chaine(expr, f"{q} + {p}", _fr(v))


# N4 : calculs composés courts (2 ou 3 opérations, parenthèses).

def n4_g1(rang):
    """a − b × (c + d) + e × f"""
    b = random.randint(2, 5 + rang)
    c = random.randint(3, 6 + rang)
    d = random.randint(2, 4 + rang)
    e = random.randint(2, 5 + rang)
    f = random.randint(2, 5 + rang)
    s = c + d
    p1, p2 = b * s, e * f
    a = p1 + random.randint(5, 20 + 10 * rang)
    v = a - p1 + p2
    expr = f"{a} {MOINS} {b} × ({c} + {d}) + {e} × {f}"
    return expr, v, _chaine(
        expr, f"{a} {MOINS} {b} × {s} + {e} × {f}",
        f"{a} {MOINS} {p1} + {p2}", _fr(v))


def n4_g2(rang):
    """N ÷ (a + b) + c × (d + e) − f, division exacte"""
    a = random.randint(2, 6 + rang)
    b = random.randint(2, 6 + rang)
    s = a + b
    q = random.randint(2, 6 + rang)
    n = s * q
    c = random.randint(2, 5 + rang)
    d = random.randint(2, 5 + rang)
    e = random.randint(2, 5 + rang)
    t = d + e
    p = c * t
    f = random.randint(2, min(q + p - 1, 10 + 5 * rang))
    v = q + p - f
    expr = f"{n} ÷ ({a} + {b}) + {c} × ({d} + {e}) {MOINS} {f}"
    return expr, v, _chaine(
        expr, f"{n} ÷ {s} + {c} × {t} {MOINS} {f}",
        f"{q} + {p} {MOINS} {f}", _fr(v))


def n4_g3(rang):
    """a × (b + c) − d avec des décimaux simples"""
    a = random.randint(0, 3 + rang) + 0.5
    b = random.randint(2, 6 + rang)
    c = random.randint(2, 6 + rang)
    s = b + c
    p = _r(a * s)
    d = _r(random.randint(5, max(6, int(p * 10) - 5)) / 10)
    v = _r(p - d)
    expr = f"{_fr(a)} × ({b} + {c}) {MOINS} {_fr(d)}"
    return expr, v, _chaine(
        expr, f"{_fr(a)} × {s} {MOINS} {_fr(d)}",
        f"{_fr(p)} {MOINS} {_fr(d)}", _fr(v))


# N5 : calculs composés longs (crochets, deux niveaux de parenthèses).

def n5_g1(rang):
    """A − [b × (c + d) − e ÷ f] + g × (h + i)"""
    b = random.randint(3, 6 + rang)
    c = random.randint(2, 5 + rang)
    d = random.randint(2, 5 + rang)
    f = random.randint(2, 5)
    q = random.randint(2, 6)
    e = f * q
    g = random.randint(2, 4 + rang)
    h = random.randint(2, 5 + rang)
    i = random.randint(2, 5 + rang)
    s1 = c + d
    p1 = b * s1
    crochet = p1 - q
    s2 = h + i
    p2 = g * s2
    depart = crochet + random.randint(10, 30 + 10 * rang)
    v = depart - crochet + p2
    expr = f"{depart} {MOINS} [{b} × ({c} + {d}) {MOINS} {e} ÷ {f}] + {g} × ({h} + {i})"
    return expr, v, _chaine(
        expr,
        f"{depart} {MOINS} [{b} × {s1} {MOINS} {e} ÷ {f}] + {g} × {s2}",
        f"{depart} {MOINS} [{p1} {MOINS} {q}] + {p2}",
        f"{depart} {MOINS} {crochet} + {p2}",
        _fr(v))


def n5_g2(rang):
    """a × [b + c × (d − e)], avec d > e"""
    a = random.randint(2, 3 + rang)
    b = random.randint(2, 10 + 3 * rang)
    c = random.randint(2, 4 + rang)
    e = random.randint(2, 5 + rang)
    m = random.randint(1, 4)
    d = e + m
    p = c * m
    s = b + p
    v = a * s
    expr = f"{a} × [{b} + {c} × ({d} {MOINS} {e})]"
    return expr, v, _chaine(
        expr, f"{a} × [{b} + {c} × {m}]", f"{a} × [{b} + {p}]",
        f"{a} × {s}", _fr(v))


def n5_g3(rang):
    """(a + b) × c − d ÷ e avec des décimaux"""
    a = _r(random.randint(11, 45 + 10 * rang) / 10)
    b = _r(random.randint(11, 45 + 10 * rang) / 10)
    c = random.randint(2, 4 + rang)
    e = random.randint(2, 5)
    s = _r(a + b)
    p = _r(s * c)
    q = _r(random.randint(5, max(6, int(p * 10) - 5)) / 10)
    d = _r(q * e)
    v = _r(p - q)
    expr = f"({_fr(a)} + {_fr(b)}) × {c} {MOINS} {_fr(d)} ÷ {e}"
    return expr, v, _chaine(
        expr, f"{_fr(s)} × {c} {MOINS} {_fr(d)} ÷ {e}",
        f"{_fr(p)} {MOINS} {_fr(q)}", _fr(v))


GABARITS_CALCUL_PRIORITES = {
    1: {"N1-PRI-G1": n1_g1, "N1-PRI-G2": n1_g2, "N1-PRI-G3": n1_g3},
    2: {"N2-PRI-G1": n2_g1, "N2-PRI-G2": n2_g2, "N2-PRI-G3": n2_g3},
    3: {"N3-PRI-G1": n3_g1, "N3-PRI-G2": n3_g2, "N3-PRI-G3": n3_g3},
    4: {"N4-PRI-G1": n4_g1, "N4-PRI-G2": n4_g2, "N4-PRI-G3": n4_g3},
    5: {"N5-PRI-G1": n5_g1, "N5-PRI-G2": n5_g2, "N5-PRI-G3": n5_g3},
}

CONSIGNE_PRIORITES = "Calcule en respectant les priorités opératoires :"


def _exercice_calcul(niveau, gabarits, consigne, identifiant):
    """4 calculs distincts ; chaque gabarit de la case apparaît au moins une fois.

    Les nombres grandissent avec le rang : la question 4 est la plus difficile.
    """
    ordre = list(gabarits)
    random.shuffle(ordre)
    ordre.append(random.choice(ordre))
    questions, corrections, champs, vus = [], [], [], set()
    for rang, ident in enumerate(ordre):
        for _ in range(50):
            expr, valeur, correction = gabarits[ident](rang)
            if expr not in vus:
                break
        vus.add(expr)
        numero = rang + 1
        questions.append(f"{numero}. {expr}")
        corrections.append(f"{numero}. {correction}")
        champs.append({
            "id": f"calcul_{numero}",
            "question": numero,
            "libelle": f"Résultat du calcul {numero}",
            "type": "nombre",
            "attendu": valeur,
            "unite": "",
            "gabarit": ident,
        })
    return {
        "id": identifiant,
        "enonce": consigne + "\n\n" + "\n\n".join(questions),
        "correction": "\n\n".join(corrections),
        "reponse_attendue": None,
        "champs_reponse": champs,
        "mathicap_gabarits": ordre,
    }


# ---------------------------------------------------------------------------
# N6 : problèmes simples. 4 questions, 1 ou 2 opérations chacune ; toutes les
# données sont écrites ; une question peut reprendre le résultat précédent.
# ---------------------------------------------------------------------------

def _champ(numero, libelle, attendu, unite="€"):
    return {"id": f"question_{numero}", "question": numero, "libelle": libelle,
            "type": "nombre", "attendu": attendu, "unite": unite}


def n6_p1():
    """Sortie scolaire : billets, car, budget, part de chaque élève."""
    n = random.randint(18, 30)
    p = random.randint(4, 12)
    k = random.randint(2, 6)
    t = n * k
    billets = n * p
    depense = billets + t
    budget = (depense // 10 + random.randint(2, 9)) * 10
    reste = budget - depense
    part = p + k
    enonce = (
        f"Une classe de {n} élèves prépare une sortie au musée.\n\n"
        f"Un billet d'entrée coûte {_fr(p)} € par élève. "
        f"Le car coûte {_fr(t)} € pour tout le groupe. "
        f"La classe dispose d'un budget de {_fr(budget)} €.\n\n"
        f"1. Quel est le prix de tous les billets ?\n"
        f"2. Quelle est la dépense totale de la sortie ?\n"
        f"3. Combien d'argent reste-t-il sur le budget ?\n"
        f"4. On partage la dépense totale entre les {n} élèves. "
        f"Combien chaque élève paie-t-il ?"
    )
    correction = (
        f"1. Billets : {n} × {_fr(p)} = {_fr(billets)} €.\n\n"
        f"2. Dépense totale : {_fr(billets)} + {_fr(t)} = {_fr(depense)} €.\n\n"
        f"3. Argent restant : {_fr(budget)} {MOINS} {_fr(depense)} = {_fr(reste)} €.\n"
        f"En une seule expression : {_fr(budget)} {MOINS} ({n} × {_fr(p)} + {_fr(t)}) "
        f"= {_fr(reste)} €.\n\n"
        f"4. Part de chaque élève : {_fr(depense)} ÷ {n} = {_fr(part)} €."
    )
    champs = [
        _champ(1, "Prix des billets", billets),
        _champ(2, "Dépense totale", depense),
        _champ(3, "Argent restant", reste),
        _champ(4, "Somme payée par chaque élève", part),
    ]
    return enonce, correction, champs


def n6_p2():
    """Équipement d'un club : deux achats, dépense totale, budget restant."""
    x = random.randint(3, 8)
    a = random.randint(8, 25)
    y = random.randint(8, 15)
    b = random.randint(12, 30)
    p1, p2 = x * a, y * b
    depense = p1 + p2
    budget = (depense // 50 + random.randint(1, 3)) * 50
    reste = budget - depense
    enonce = (
        f"Un club de handball dispose d'un budget de {_fr(budget)} € "
        f"pour s'équiper.\n\n"
        f"Il achète {x} ballons à {_fr(a)} € l'un et "
        f"{y} maillots à {_fr(b)} € l'un.\n\n"
        f"1. Combien coûtent les ballons ?\n"
        f"2. Combien coûtent les maillots ?\n"
        f"3. Quelle est la dépense totale ?\n"
        f"4. Combien d'argent reste-t-il au club ?"
    )
    correction = (
        f"1. Ballons : {x} × {_fr(a)} = {_fr(p1)} €.\n\n"
        f"2. Maillots : {y} × {_fr(b)} = {_fr(p2)} €.\n\n"
        f"3. Dépense totale : {_fr(p1)} + {_fr(p2)} = {_fr(depense)} €.\n\n"
        f"4. Argent restant : {_fr(budget)} {MOINS} {_fr(depense)} = {_fr(reste)} €.\n"
        f"En une seule expression : {_fr(budget)} {MOINS} ({x} × {_fr(a)} + {y} × {_fr(b)}) "
        f"= {_fr(reste)} €."
    )
    champs = [
        _champ(1, "Prix des ballons", p1),
        _champ(2, "Prix des maillots", p2),
        _champ(3, "Dépense totale", depense),
        _champ(4, "Argent restant", reste),
    ]
    return enonce, correction, champs


def n6_p3():
    """Achat par lots et à l'unité, puis monnaie rendue."""
    n = random.randint(2, 4)
    k = random.randint(3, 5)
    p = random.randint(3, 9)
    m = random.randint(2, 6)
    u = random.randint(1, 3)
    lots = n * p
    stylos = m * u
    total = lots + stylos
    billet = next(b for b in (20, 50, 100) if b > total)
    monnaie = billet - total
    enonce = (
        f"Noé achète {n} lots de {k} cahiers à {_fr(p)} € le lot, "
        f"et {m} stylos à {_fr(u)} € l'un.\n\n"
        f"Il paie avec un billet de {billet} €.\n\n"
        f"1. Combien coûtent les lots de cahiers ?\n"
        f"2. Combien coûtent les stylos ?\n"
        f"3. Combien Noé paie-t-il en tout ?\n"
        f"4. Combien la caissière lui rend-elle ?"
    )
    correction = (
        f"1. Lots de cahiers : {n} × {_fr(p)} = {_fr(lots)} €.\n\n"
        f"2. Stylos : {m} × {_fr(u)} = {_fr(stylos)} €.\n\n"
        f"3. Total : {_fr(lots)} + {_fr(stylos)} = {_fr(total)} €.\n\n"
        f"4. Monnaie rendue : {billet} {MOINS} {_fr(total)} = {_fr(monnaie)} €.\n"
        f"En une seule expression : {billet} {MOINS} ({n} × {_fr(p)} + {m} × {_fr(u)}) "
        f"= {_fr(monnaie)} €."
    )
    champs = [
        _champ(1, "Prix des lots de cahiers", lots),
        _champ(2, "Prix des stylos", stylos),
        _champ(3, "Somme payée en tout", total),
        _champ(4, "Monnaie rendue", monnaie),
    ]
    return enonce, correction, champs


GABARITS_PROBLEMES_PRIORITES = {
    "N6-PRI-P1": n6_p1,
    "N6-PRI-P2": n6_p2,
    "N6-PRI-P3": n6_p3,
}


def generer_priorites(niveau):
    """Un exercice de 4 questions de la partie Priorités, niveau 1 à 6."""
    if niveau in GABARITS_CALCUL_PRIORITES:
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_PRIORITES[niveau], CONSIGNE_PRIORITES,
            f"N{niveau}-PRI",
        )
    if niveau == 6:
        ident = random.choice(list(GABARITS_PROBLEMES_PRIORITES))
        enonce, correction, champs = GABARITS_PROBLEMES_PRIORITES[ident]()
        return {
            "id": ident,
            "enonce": enonce,
            "correction": correction,
            "reponse_attendue": None,
            "champs_reponse": champs,
            "mathicap_gabarits": [ident],
        }
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


# Parties déjà passées au nouveau format (les autres viendront lot par lot).
GENERATEURS_PAR_PARTIE = {
    PARTIE_PRIORITES: generer_priorites,
}


def generer(partie, niveau):
    """Exercice au format du référentiel, ou None si la partie n'est pas encore migrée."""
    generateur = GENERATEURS_PAR_PARTIE.get(partie)
    return generateur(niveau) if generateur else None
