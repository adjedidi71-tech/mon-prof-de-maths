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

Lot 1 : partie pilote « Priorités opératoires ».
Lot 2 : « Addition, soustraction et multiplication de nombres décimaux » et
« Division par un nombre décimal ». Les autres parties restent dans
`generer_exercice()` d'app.py jusqu'à leur lot.

Format rendu : le même dictionnaire que les autres générateurs
(`enonce`, `correction`, `reponse_attendue`, `champs_reponse`). Les
exercices de calcul (N1 à N5) ont des champs `calcul_1` à `calcul_4` : l'appli
affiche chaque calcul à côté de sa case. La saisie et le score passent par
`mathicap_saisie.py`, comme pour N7 à N9.
"""
import random

from mathicap_format import montant_fr, nombre_fr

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
    """a × b + c × d (jamais quatre nombres identiques, décision du 2/12/2026)"""
    while True:
        a, b, c, d = (random.randint(2, 4 + rang) for _ in range(4))
        if len({a, b, c, d}) > 1:
            break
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
    """4 calculs distincts ; chaque gabarit de la case apparaît (jusqu'à 4).

    Les nombres grandissent avec le rang : la question 4 est la plus difficile.
    """
    ordre = list(gabarits)
    random.shuffle(ordre)
    if len(ordre) >= NOMBRE_QUESTIONS:
        ordre = ordre[:NOMBRE_QUESTIONS]
    else:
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


# ---------------------------------------------------------------------------
# Lot 2 (2/12/2026). Les décimaux sont tirés en CENTIÈMES entiers, puis
# convertis : aucun arrondi flottant n'entre dans les calculs.
# ---------------------------------------------------------------------------

PARTIE_DECIMAUX = "Addition, soustraction et multiplication de nombres décimaux"
PARTIE_DIVISION_DECIMAL = "Division par un nombre décimal"


def _c(centiemes):
    """Valeur d'un nombre donné en centièmes (entier si possible)."""
    return _r(centiemes / 100)


def _t(centiemes):
    """Texte d'un nombre donné en centièmes : « 4,5 », « 12 », « 3,75 »."""
    return _fr(_c(centiemes))


def _eu(centiemes):
    """Montant en euros donné en centimes : « 7,70 », « 15 »."""
    return montant_fr(_c(centiemes))


def _dixiemes(minimum, maximum):
    """Un décimal à 1 chiffre après la virgule, jamais entier, en centièmes."""
    while True:
        d = random.randint(minimum, maximum)
        if d % 10:
            return d * 10


def _centiemes(minimum, maximum):
    """Un décimal à 2 chiffres après la virgule (le 2e non nul), en centièmes."""
    while True:
        c = random.randint(minimum, maximum)
        if c % 10:
            return c


# A. Décimaux -- N1 : une opération, décimaux à 1 chiffre après la virgule.

def dec_n1_g1(rang):
    """a + b"""
    a, b = _dixiemes(11, 99 + 30 * rang), _dixiemes(11, 99 + 30 * rang)
    expr = f"{_t(a)} + {_t(b)}"
    return expr, _c(a + b), _chaine(expr, _t(a + b))


def dec_n1_g2(rang):
    """a − b, avec a > b"""
    while True:
        a, b = _dixiemes(11, 99 + 30 * rang), _dixiemes(11, 99 + 30 * rang)
        if a != b:
            break
    a, b = max(a, b), min(a, b)
    expr = f"{_t(a)} {MOINS} {_t(b)}"
    return expr, _c(a - b), _chaine(expr, _t(a - b))


def dec_n1_g3(rang):
    """d × k, k entier à un chiffre"""
    d = _dixiemes(11, 99)
    k = random.randint(2, 4 + rang)
    expr = f"{_t(d)} × {k}"
    return expr, _c(d * k), _chaine(expr, _t(d * k))


# A. Décimaux -- N2 : une opération, écritures différentes.

def dec_n2_g1(rang):
    """addition de décimaux de longueurs différentes"""
    a = _dixiemes(11, 99 + 30 * rang)
    b = _centiemes(101, 999)
    expr = f"{_t(a)} + {_t(b)}"
    return expr, _c(a + b), _chaine(expr, _t(a + b))


def dec_n2_g2(rang):
    """soustraction : entier ou 1 décimale, moins 2 décimales"""
    b = _centiemes(101, 899 + 100 * rang)
    if random.random() < 0.5:
        a = (b // 100 + random.randint(2, 9)) * 100          # entier
    else:
        a = (b // 10 + random.randint(5, 60)) * 10           # 1 décimale
        if a % 100 == 0:
            a += 10
    expr = f"{_t(a)} {MOINS} {_t(b)}"
    return expr, _c(a - b), _chaine(expr, _t(a - b))


def dec_n2_g3(rang):
    """décimal × décimal"""
    a = _dixiemes(11, 59 + 10 * rang)
    b = _dixiemes(11, 39 + 5 * rang)
    produit = a * b // 100
    expr = f"{_t(a)} × {_t(b)}"
    return expr, _c(produit), _chaine(expr, _t(produit))


def dec_n2_g4(rang):
    """× 10, × 100 ou × 0,1"""
    choix = random.choice(["10", "100", "0,1"])
    if choix == "0,1":
        d = _dixiemes(11, 999)
        resultat = d // 10
    else:
        d = _centiemes(101, 999)
        resultat = d * int(choix)
    expr = f"{_t(d)} × {choix}"
    return expr, _c(resultat), _chaine(expr, _t(resultat))


# A. Décimaux -- N3 : deux opérations.

def dec_n3_g1(rang):
    """a + b × k"""
    a, b = _dixiemes(11, 99 + 30 * rang), _dixiemes(11, 99)
    k = random.randint(2, 5)
    p = b * k
    expr = f"{_t(a)} + {_t(b)} × {k}"
    return expr, _c(a + p), _chaine(expr, f"{_t(a)} + {_t(p)}", _t(a + p))


def dec_n3_g2(rang):
    """(a + b) × k"""
    a, b = _dixiemes(11, 99 + 30 * rang), _dixiemes(11, 99)
    k = random.randint(2, 5)
    s = a + b
    expr = f"({_t(a)} + {_t(b)}) × {k}"
    return expr, _c(s * k), _chaine(expr, f"{_t(s)} × {k}", _t(s * k))


def dec_n3_g3(rang):
    """a × k − c, avec c < a × k"""
    a = _dixiemes(11, 59 + 10 * rang)
    k = random.randint(2, 5 + rang)
    p = a * k
    c = _dixiemes(11, max(12, p // 10 - 5))
    expr = f"{_t(a)} × {k} {MOINS} {_t(c)}"
    return expr, _c(p - c), _chaine(expr, f"{_t(p)} {MOINS} {_t(c)}", _t(p - c))


# A. Décimaux -- N4 : calculs composés courts.

def dec_n4_g1(rang):
    """n × (a + b) − (c + d)"""
    n = random.randint(3, 6 + rang)
    a, b = _dixiemes(15, 85), _dixiemes(15, 45)
    c, d = _dixiemes(11, 35), _dixiemes(10, 30)
    s1, s2 = a + b, c + d
    p = n * s1
    expr = f"{n} × ({_t(a)} + {_t(b)}) {MOINS} ({_t(c)} + {_t(d)})"
    return expr, _c(p - s2), _chaine(
        expr, f"{n} × {_t(s1)} {MOINS} {_t(s2)}", f"{_t(p)} {MOINS} {_t(s2)}", _t(p - s2))


def dec_n4_g2(rang):
    """(a − b) × n + c, avec a > b"""
    while True:
        a, b = _dixiemes(30, 99 + 20 * rang), _dixiemes(11, 60)
        if a > b:
            break
    n = random.randint(2, 5 + rang)
    c = _dixiemes(11, 99)
    d = a - b
    p = d * n
    expr = f"({_t(a)} {MOINS} {_t(b)}) × {n} + {_t(c)}"
    return expr, _c(p + c), _chaine(
        expr, f"{_t(d)} × {n} + {_t(c)}", f"{_t(p)} + {_t(c)}", _t(p + c))


def dec_n4_g3(rang):
    """a × b + c × d, a et c décimaux, b et d entiers"""
    a, c = _dixiemes(11, 79), _dixiemes(11, 79)
    b, d = random.randint(2, 5 + rang), random.randint(2, 5 + rang)
    p1, p2 = a * b, c * d
    expr = f"{_t(a)} × {b} + {_t(c)} × {d}"
    return expr, _c(p1 + p2), _chaine(expr, f"{_t(p1)} + {_t(p2)}", _t(p1 + p2))


# A. Décimaux -- N5 : calculs composés longs.

def dec_n5_g1(rang):
    """n × (a + b) − m × c + e"""
    n = random.randint(4, 7 + rang)
    m = random.randint(2, 4)
    a, b = _dixiemes(40, 85), _dixiemes(15, 45)
    c, e = _dixiemes(11, 35), _dixiemes(15, 95)
    s = a + b
    p1, p2 = n * s, m * c
    v = p1 - p2 + e
    expr = f"{n} × ({_t(a)} + {_t(b)}) {MOINS} {m} × {_t(c)} + {_t(e)}"
    return expr, _c(v), _chaine(
        expr, f"{n} × {_t(s)} {MOINS} {m} × {_t(c)} + {_t(e)}",
        f"{_t(p1)} {MOINS} {_t(p2)} + {_t(e)}", _t(v))


def dec_n5_g2(rang):
    """n × (a + b) − m × (c + d) + e, avec n × (a + b) > m × (c + d)"""
    while True:
        n = random.randint(4, 7 + rang)
        m = random.randint(2, 4)
        a, b = _dixiemes(40, 85), _dixiemes(15, 45)
        c, d = _dixiemes(11, 35), _dixiemes(10, 30)
        s1, s2 = a + b, c + d
        p1, p2 = n * s1, m * s2
        if p1 > p2:
            break
    e = _dixiemes(10, 30)
    v = p1 - p2 + e
    expr = f"{n} × ({_t(a)} + {_t(b)}) {MOINS} {m} × ({_t(c)} + {_t(d)}) + {_t(e)}"
    return expr, _c(v), _chaine(
        expr, f"{n} × {_t(s1)} {MOINS} {m} × {_t(s2)} + {_t(e)}",
        f"{_t(p1)} {MOINS} {_t(p2)} + {_t(e)}", _t(v))


def dec_n5_g3(rang):
    """n × [a − (b + c)] + d, avec a > b + c"""
    b, c = _dixiemes(11, 35), _dixiemes(11, 35)
    s = b + c
    a = s + _dixiemes(11, 60 + 10 * rang)
    n = random.randint(2, 5 + rang)
    d = _dixiemes(11, 99)
    e = a - s
    p = n * e
    expr = f"{n} × [{_t(a)} {MOINS} ({_t(b)} + {_t(c)})] + {_t(d)}"
    return expr, _c(p + d), _chaine(
        expr, f"{n} × [{_t(a)} {MOINS} {_t(s)}] + {_t(d)}",
        f"{n} × {_t(e)} + {_t(d)}", f"{_t(p)} + {_t(d)}", _t(p + d))


GABARITS_CALCUL_DECIMAUX = {
    1: {"N1-DEC-G1": dec_n1_g1, "N1-DEC-G2": dec_n1_g2, "N1-DEC-G3": dec_n1_g3},
    2: {"N2-DEC-G1": dec_n2_g1, "N2-DEC-G2": dec_n2_g2, "N2-DEC-G3": dec_n2_g3,
        "N2-DEC-G4": dec_n2_g4},
    3: {"N3-DEC-G1": dec_n3_g1, "N3-DEC-G2": dec_n3_g2, "N3-DEC-G3": dec_n3_g3},
    4: {"N4-DEC-G1": dec_n4_g1, "N4-DEC-G2": dec_n4_g2, "N4-DEC-G3": dec_n4_g3},
    5: {"N5-DEC-G1": dec_n5_g1, "N5-DEC-G2": dec_n5_g2, "N5-DEC-G3": dec_n5_g3},
}


# A. Décimaux -- N6 : problèmes simples (montants en centimes).

def dec_n6_p1():
    """Kits : prix d'un kit, de n kits, après réduction, avec livraison."""
    n = random.randint(4, 9)
    p1 = random.randint(120, 890)
    p2 = random.randint(60, 490)
    kit = p1 + p2
    total = n * kit
    reduction = random.randint(2, max(3, total // 1000)) * 100 + random.choice([0, 50])
    apres = total - reduction
    livraison = random.choice([490, 590, 650, 790, 850, 990])
    final = apres + livraison
    enonce = (
        f"Une association commande {n} kits de bricolage. Chaque kit contient "
        f"un outil à {_eu(p1)} € et une boîte de vis à {_eu(p2)} €.\n\n"
        f"Le vendeur accorde une réduction de {_eu(reduction)} € sur la commande. "
        f"La livraison coûte {_eu(livraison)} €.\n\n"
        f"1. Quel est le prix d'un kit ?\n"
        f"2. Quel est le prix des {n} kits ?\n"
        f"3. Quel est le prix après la réduction ?\n"
        f"4. Quel est le montant total à payer, livraison comprise ?"
    )
    correction = (
        f"1. Prix d'un kit : {_eu(p1)} + {_eu(p2)} = {_eu(kit)} €.\n\n"
        f"2. Prix des {n} kits : {n} × {_eu(kit)} = {_eu(total)} €.\n\n"
        f"3. Après réduction : {_eu(total)} {MOINS} {_eu(reduction)} = {_eu(apres)} €.\n\n"
        f"4. Total à payer : {_eu(apres)} + {_eu(livraison)} = {_eu(final)} €."
    )
    champs = [
        _champ(1, "Prix d'un kit", _c(kit)),
        _champ(2, f"Prix des {n} kits", _c(total)),
        _champ(3, "Prix après réduction", _c(apres)),
        _champ(4, "Montant total à payer", _c(final)),
    ]
    return enonce, correction, champs


def dec_n6_p2():
    """Courses et monnaie rendue."""
    nb = random.randint(2, 4)
    baguette = random.choice([95, 105, 110, 115, 120, 125])
    ny = random.randint(4, 8)
    yaourt = random.choice([35, 45, 55, 65, 85])
    fromage = random.randint(250, 690)
    p1, p2 = nb * baguette, ny * yaourt
    total = p1 + p2 + fromage
    billet = next(b for b in (1000, 2000, 5000) if b > total)
    monnaie = billet - total
    enonce = (
        f"Inès fait les courses. Elle achète {nb} baguettes à {_eu(baguette)} € l'une, "
        f"{ny} yaourts à {_eu(yaourt)} € l'un et un fromage à {_eu(fromage)} €.\n\n"
        f"Elle paie avec un billet de {_eu(billet)} €.\n\n"
        f"1. Combien coûtent les baguettes ?\n"
        f"2. Combien coûtent les yaourts ?\n"
        f"3. Combien Inès paie-t-elle en tout ?\n"
        f"4. Combien la caissière lui rend-elle ?"
    )
    correction = (
        f"1. Baguettes : {nb} × {_eu(baguette)} = {_eu(p1)} €.\n\n"
        f"2. Yaourts : {ny} × {_eu(yaourt)} = {_eu(p2)} €.\n\n"
        f"3. Total : {_eu(p1)} + {_eu(p2)} + {_eu(fromage)} = {_eu(total)} €.\n\n"
        f"4. Monnaie rendue : {_eu(billet)} {MOINS} {_eu(total)} = {_eu(monnaie)} €."
    )
    champs = [
        _champ(1, "Prix des baguettes", _c(p1)),
        _champ(2, "Prix des yaourts", _c(p2)),
        _champ(3, "Somme payée en tout", _c(total)),
        _champ(4, "Monnaie rendue", _c(monnaie)),
    ]
    return enonce, correction, champs


def dec_n6_p3():
    """Randonnée : longueurs d'étapes à additionner."""
    e1, e2, e3 = _centiemes(320, 790), _dixiemes(35, 85), _centiemes(410, 960)
    debut = e1 + e2
    total = debut + e3
    double = 2 * total
    objectif = (double // 1000 + random.randint(1, 3)) * 1000
    reste = objectif - double
    enonce = (
        f"Un club de randonnée parcourt un circuit en trois étapes : "
        f"{_t(e1)} km, {_t(e2)} km et {_t(e3)} km.\n\n"
        f"Ce mois-ci, le club fait ce circuit 2 fois. "
        f"Son objectif est de marcher {_t(objectif)} km dans le mois.\n\n"
        f"1. Quelle est la longueur des deux premières étapes ?\n"
        f"2. Quelle est la longueur du circuit complet ?\n"
        f"3. Quelle distance le club parcourt-il en faisant le circuit 2 fois ?\n"
        f"4. Combien de kilomètres lui manque-t-il pour atteindre son objectif ?"
    )
    correction = (
        f"1. Deux premières étapes : {_t(e1)} + {_t(e2)} = {_t(debut)} km.\n\n"
        f"2. Circuit complet : {_t(debut)} + {_t(e3)} = {_t(total)} km.\n\n"
        f"3. Deux circuits : 2 × {_t(total)} = {_t(double)} km.\n\n"
        f"4. Distance manquante : {_t(objectif)} {MOINS} {_t(double)} = {_t(reste)} km."
    )
    champs = [
        _champ(1, "Longueur des deux premières étapes", _c(debut), "km"),
        _champ(2, "Longueur du circuit", _c(total), "km"),
        _champ(3, "Distance pour 2 circuits", _c(double), "km"),
        _champ(4, "Distance manquante", _c(reste), "km"),
    ]
    return enonce, correction, champs


GABARITS_PROBLEMES_DECIMAUX = {
    "N6-DEC-P1": dec_n6_p1,
    "N6-DEC-P2": dec_n6_p2,
    "N6-DEC-P3": dec_n6_p3,
}


# C. Division par un décimal -- N1 : prérequis.

def div_n1_g1(rang):
    """÷ 10 (décimal à 1 chiffre) ou ÷ 100 (entier)"""
    if random.random() < 0.5:
        d = _dixiemes(101, 999 + 500 * rang)
        expr, resultat = f"{_t(d)} ÷ 10", d // 10
    else:
        while True:
            n = random.randint(101, 999 + 500 * rang)
            if n % 10:
                break
        expr, resultat = f"{_fr(n)} ÷ 100", n
    return expr, _c(resultat), _chaine(expr, _t(resultat))


def div_n1_g2(rang):
    """décimal ÷ entier à un chiffre, quotient à 1 décimale"""
    q = _dixiemes(11, 49 + 10 * rang)
    k = random.randint(2, 5 + rang)
    d = q * k
    expr = f"{_t(d)} ÷ {k}"
    return expr, _c(q), _chaine(expr, _t(q))


def div_n1_g3(rang):
    """entier ÷ 0,5 ou ÷ 0,1"""
    n = random.randint(2, 20 + 10 * rang)
    diviseur, q = random.choice([("0,5", 2 * n), ("0,1", 10 * n)])
    expr = f"{n} ÷ {diviseur}"
    return expr, q, _chaine(expr, _fr(q))


# C. N2 : diviser par un décimal.

def div_n2_g1(rang):
    """d ÷ 0,2 à 0,9, quotient entier"""
    diviseur = random.randint(2, 9) * 10
    q = random.randint(2, 10 + 5 * rang)
    d = diviseur * q
    expr = f"{_t(d)} ÷ {_t(diviseur)}"
    return expr, q, _chaine(expr, _fr(q))


def div_n2_g2(rang):
    """d ÷ 0,25 ou ÷ 0,05, quotient entier"""
    diviseur = random.choice([25, 5])
    while True:
        q = random.randint(3, 20 + 5 * rang)
        if diviseur == 5 or q % 4:
            break
    d = diviseur * q
    expr = f"{_t(d)} ÷ {_t(diviseur)}"
    return expr, q, _chaine(expr, _fr(q))


def div_n2_g3(rang):
    """division équivalente : a ÷ d = (10 × a) ÷ … (on complète le diviseur)"""
    diviseur = random.randint(2, 9) * 10
    q = random.randint(2, 9 + 3 * rang)
    d = diviseur * q
    expr = f"{_t(d)} ÷ {_t(diviseur)} = {_t(d * 10)} ÷ …"
    correction = (
        f"{_t(d)} ÷ {_t(diviseur)} = {_t(d * 10)} ÷ {_t(diviseur * 10)} "
        f"(on multiplie les deux nombres par 10). Le nombre manquant est "
        f"{_t(diviseur * 10)}."
    )
    return expr, _c(diviseur * 10), correction


# C. N3 : deux opérations.

def div_n3_g1(rang):
    """a ÷ d + b"""
    diviseur = random.randint(2, 9) * 10
    q = random.randint(2, 10 + 3 * rang)
    a = diviseur * q
    b = random.randint(2, 9)
    expr = f"{_t(a)} ÷ {_t(diviseur)} + {b}"
    return expr, q + b, _chaine(expr, f"{q} + {b}", _fr(q + b))


def div_n3_g2(rang):
    """(a + b) ÷ d"""
    diviseur = random.randint(2, 9) * 10
    q = random.randint(3, 12 + 3 * rang)
    total = diviseur * q
    a = random.randint(1, total // 10 - 1) * 10
    b = total - a
    expr = f"({_t(a)} + {_t(b)}) ÷ {_t(diviseur)}"
    return expr, q, _chaine(expr, f"{_t(total)} ÷ {_t(diviseur)}", _fr(q))


def div_n3_g3(rang):
    """a ÷ d × k"""
    diviseur = random.choice([20, 25, 40, 50])
    q = random.randint(2, 9 + 2 * rang)
    a = diviseur * q
    k = random.randint(2, 5)
    expr = f"{_t(a)} ÷ {_t(diviseur)} × {k}"
    return expr, q * k, _chaine(expr, f"{q} × {k}", _fr(q * k))


# C. N4 : calculs composés courts.

def div_n4_g1(rang):
    """a ÷ d + b ÷ d − r"""
    diviseur = random.choice([20, 25, 40, 50, 80])
    n1, n2 = random.randint(8, 20 + 3 * rang), random.randint(5, 15)
    a, b = n1 * diviseur, n2 * diviseur
    r = random.randint(3, 8)
    v = n1 + n2 - r
    expr = f"{_t(a)} ÷ {_t(diviseur)} + {_t(b)} ÷ {_t(diviseur)} {MOINS} {r}"
    return expr, v, _chaine(expr, f"{n1} + {n2} {MOINS} {r}", _fr(v))


def div_n4_g2(rang):
    """a ÷ d + b, avec un diviseur supérieur à 1"""
    diviseur = random.choice([120, 150, 240, 250, 160])
    q = random.randint(2, 9 + 2 * rang)
    a = diviseur * q
    b = _dixiemes(11, 99)
    expr = f"{_t(a)} ÷ {_t(diviseur)} + {_t(b)}"
    return expr, _c(q * 100 + b), _chaine(expr, f"{q} + {_t(b)}", _t(q * 100 + b))


def div_n4_g3(rang):
    """(a + b) ÷ d, quotient décimal"""
    diviseur = random.choice([150, 250, 120, 50, 20])
    while True:
        q = _dixiemes(11, 79 + 10 * rang)                      # quotient décimal
        total = q * diviseur // 100                              # en centièmes
        if q * diviseur % 100 == 0 and total >= 40:
            break
    a = _dixiemes(1, total // 10 - 1)
    b = total - a
    expr = f"({_t(a)} + {_t(b)}) ÷ {_t(diviseur)}"
    return expr, _c(q), _chaine(expr, f"{_t(total)} ÷ {_t(diviseur)}", _t(q))


# C. N5 : calculs composés longs.

def div_n5_g1(rang):
    """(a + b) ÷ d + k × (c ÷ d') − r"""
    d1, d2 = random.sample([20, 25, 40, 50, 80], 2)
    n1, n2 = random.randint(10, 20), random.randint(5, 12)
    n3 = random.randint(4, 12)
    a, b, c = n1 * d1, n2 * d1, n3 * d2
    k = random.randint(2, 4 + rang)
    r = random.randint(3, 10)
    v = n1 + n2 + k * n3 - r
    expr = (f"({_t(a)} + {_t(b)}) ÷ {_t(d1)} + {k} × ({_t(c)} ÷ {_t(d2)}) {MOINS} {r}")
    return expr, v, _chaine(
        expr, f"{_t(a + b)} ÷ {_t(d1)} + {k} × {n3} {MOINS} {r}",
        f"{n1 + n2} + {k * n3} {MOINS} {r}", _fr(v))


def div_n5_g2(rang):
    """k × [a ÷ d − b] + c, avec a ÷ d > b"""
    diviseur = random.choice([20, 25, 40, 50, 150])
    q = random.randint(8, 20 + 3 * rang)
    a = q * diviseur
    b = random.randint(2, q - 2)
    k = random.randint(2, 5)
    c = random.randint(2, 12)
    e = q - b
    v = k * e + c
    expr = f"{k} × [{_t(a)} ÷ {_t(diviseur)} {MOINS} {b}] + {c}"
    return expr, v, _chaine(
        expr, f"{k} × [{q} {MOINS} {b}] + {c}", f"{k} × {e} + {c}",
        f"{k * e} + {c}", _fr(v))


def div_n5_g3(rang):
    """a ÷ d1 + b ÷ d2 − c × e, deux diviseurs différents"""
    d1, d2 = random.sample([20, 25, 40, 50, 80], 2)
    n1, n2 = random.randint(10, 25 + 3 * rang), random.randint(6, 15)
    a, b = n1 * d1, n2 * d2
    c, e = random.randint(2, 4), random.randint(2, 3)
    p = c * e                                        # au plus 12 < n1 + n2
    v = n1 + n2 - p
    expr = f"{_t(a)} ÷ {_t(d1)} + {_t(b)} ÷ {_t(d2)} {MOINS} {c} × {e}"
    return expr, v, _chaine(expr, f"{n1} + {n2} {MOINS} {p}", _fr(v))


GABARITS_CALCUL_DIVISION_DECIMAL = {
    1: {"N1-DIV-G1": div_n1_g1, "N1-DIV-G2": div_n1_g2, "N1-DIV-G3": div_n1_g3},
    2: {"N2-DIV-G1": div_n2_g1, "N2-DIV-G2": div_n2_g2, "N2-DIV-G3": div_n2_g3},
    3: {"N3-DIV-G1": div_n3_g1, "N3-DIV-G2": div_n3_g2, "N3-DIV-G3": div_n3_g3},
    4: {"N4-DIV-G1": div_n4_g1, "N4-DIV-G2": div_n4_g2, "N4-DIV-G3": div_n4_g3},
    5: {"N5-DIV-G1": div_n5_g1, "N5-DIV-G2": div_n5_g2, "N5-DIV-G3": div_n5_g3},
}


# C. N6 : problèmes simples.

def div_n6_p1():
    """Ruban et bracelets."""
    d = random.choice([20, 25, 40, 50])
    n = random.randint(14, 30)
    ruban = n * d
    f = random.randint(4, n - 3)
    utilise = f * d
    reste = ruban - utilise
    supplementaires = n - f
    enonce = (
        f"Un atelier possède {_t(ruban)} m de ruban. "
        f"Chaque bracelet nécessite {_t(d)} m de ruban.\n\n"
        f"1. Combien de bracelets l'atelier peut-il fabriquer au maximum ?\n"
        f"2. L'atelier fabrique d'abord {f} bracelets. "
        f"Quelle longueur de ruban utilise-t-il ?\n"
        f"3. Quelle longueur de ruban reste-t-il ensuite ?\n"
        f"4. Combien de bracelets peut-il encore fabriquer avec ce reste ?"
    )
    correction = (
        f"1. Bracelets au maximum : {_t(ruban)} ÷ {_t(d)} = {n} bracelets.\n\n"
        f"2. Ruban utilisé : {f} × {_t(d)} = {_t(utilise)} m.\n\n"
        f"3. Ruban restant : {_t(ruban)} {MOINS} {_t(utilise)} = {_t(reste)} m.\n\n"
        f"4. Bracelets supplémentaires : {_t(reste)} ÷ {_t(d)} = "
        f"{supplementaires} bracelets."
    )
    champs = [
        _champ(1, "Nombre maximal de bracelets", n, "bracelets"),
        _champ(2, "Ruban utilisé", _c(utilise), "m"),
        _champ(3, "Ruban restant", _c(reste), "m"),
        _champ(4, "Bracelets supplémentaires", supplementaires, "bracelets"),
    ]
    return enonce, correction, champs


def div_n6_p2():
    """Bouteilles de 0,75 L : remplir, garder, vendre."""
    k = random.randint(3, 9)
    volume = 3 * k                                  # litres, multiple de 0,75
    n = 4 * k                                       # 3 L = 4 bouteilles
    garde = random.randint(2, 5)
    vendues = n - garde
    prix = random.choice([120, 150, 180, 200, 250])
    recette = vendues * prix
    cout = random.randint(recette // 300, recette // 150) * 100
    benefice = recette - cout
    enonce = (
        f"Pour la fête de l'école, une classe prépare {volume} L de jus de fruits. "
        f"Elle le verse dans des bouteilles de 0,75 L.\n\n"
        f"Elle garde {garde} bouteilles pour le goûter et vend les autres "
        f"{_eu(prix)} € l'une. Le jus a coûté {_eu(cout)} €.\n\n"
        f"1. Combien de bouteilles la classe remplit-elle ?\n"
        f"2. Combien de bouteilles vend-elle ?\n"
        f"3. Combien d'argent la vente rapporte-t-elle ?\n"
        f"4. Quel est le bénéfice, une fois le jus payé ?"
    )
    correction = (
        f"1. Bouteilles remplies : {volume} ÷ 0,75 = {n} bouteilles.\n\n"
        f"2. Bouteilles vendues : {n} {MOINS} {garde} = {vendues} bouteilles.\n\n"
        f"3. Recette : {vendues} × {_eu(prix)} = {_eu(recette)} €.\n\n"
        f"4. Bénéfice : {_eu(recette)} {MOINS} {_eu(cout)} = {_eu(benefice)} €."
    )
    champs = [
        _champ(1, "Bouteilles remplies", n, "bouteilles"),
        _champ(2, "Bouteilles vendues", vendues, "bouteilles"),
        _champ(3, "Recette de la vente", _c(recette)),
        _champ(4, "Bénéfice", _c(benefice)),
    ]
    return enonce, correction, champs


def div_n6_p3():
    """Prix au kilogramme."""
    prix_kg = random.randint(18, 48) * 10           # centimes, multiple de 10
    masse = random.choice([15, 20, 25, 30, 35, 40, 45])   # dixièmes de kg
    sac = prix_kg * masse // 10
    m2 = random.randint(3, 6)
    p2 = prix_kg * m2
    m3 = random.choice([5, 15, 25])                 # dixièmes de kg
    p3 = prix_kg * m3 // 10
    total = p2 + p3
    enonce = (
        f"Au marché, un sac de {_t(masse * 10)} kg de pommes coûte {_eu(sac)} €.\n\n"
        f"Lina achète {m2} kg de pommes et {_t(m3 * 10)} kg de poires. "
        f"Les poires ont le même prix au kilogramme que les pommes.\n\n"
        f"1. Quel est le prix d'un kilogramme de pommes ?\n"
        f"2. Combien Lina paie-t-elle ses pommes ?\n"
        f"3. Combien paie-t-elle ses poires ?\n"
        f"4. Combien paie-t-elle en tout ?"
    )
    correction = (
        f"1. Prix d'un kilogramme : {_eu(sac)} ÷ {_t(masse * 10)} = {_eu(prix_kg)} €.\n\n"
        f"2. Pommes : {m2} × {_eu(prix_kg)} = {_eu(p2)} €.\n\n"
        f"3. Poires : {_t(m3 * 10)} × {_eu(prix_kg)} = {_eu(p3)} €.\n\n"
        f"4. Total : {_eu(p2)} + {_eu(p3)} = {_eu(total)} €."
    )
    champs = [
        _champ(1, "Prix d'un kilogramme", _c(prix_kg)),
        _champ(2, "Prix des pommes", _c(p2)),
        _champ(3, "Prix des poires", _c(p3)),
        _champ(4, "Somme payée en tout", _c(total)),
    ]
    return enonce, correction, champs


GABARITS_PROBLEMES_DIVISION_DECIMAL = {
    "N6-DIV-P1": div_n6_p1,
    "N6-DIV-P2": div_n6_p2,
    "N6-DIV-P3": div_n6_p3,
}

CONSIGNE_CALCUL = "Calcule :"
CONSIGNE_DIVISION_N2 = "Calcule, ou complète l'égalité :"


def _exercice_probleme(gabarits):
    ident = random.choice(list(gabarits))
    enonce, correction, champs = gabarits[ident]()
    return {
        "id": ident,
        "enonce": enonce,
        "correction": correction,
        "reponse_attendue": None,
        "champs_reponse": champs,
        "mathicap_gabarits": [ident],
    }


def generer_decimaux(niveau):
    """Un exercice de 4 questions de la partie Décimaux, niveau 1 à 6."""
    if niveau in GABARITS_CALCUL_DECIMAUX:
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_DECIMAUX[niveau], CONSIGNE_CALCUL, f"N{niveau}-DEC")
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_DECIMAUX)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


def generer_division_decimal(niveau):
    """Un exercice de 4 questions de la partie Division par un décimal."""
    if niveau in GABARITS_CALCUL_DIVISION_DECIMAL:
        consigne = CONSIGNE_DIVISION_N2 if niveau == 2 else CONSIGNE_CALCUL
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_DIVISION_DECIMAL[niveau], consigne, f"N{niveau}-DIV")
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_DIVISION_DECIMAL)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


# Parties déjà passées au nouveau format (les autres viendront lot par lot).
GENERATEURS_PAR_PARTIE = {
    PARTIE_PRIORITES: generer_priorites,
    PARTIE_DECIMAUX: generer_decimaux,
    PARTIE_DIVISION_DECIMAL: generer_division_decimal,
}


def generer(partie, niveau):
    """Exercice au format du référentiel, ou None si la partie n'est pas encore migrée."""
    generateur = GENERATEURS_PAR_PARTIE.get(partie)
    return generateur(niveau) if generateur else None
