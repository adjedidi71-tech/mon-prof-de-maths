import re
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
« Division par un nombre décimal ».
Lot 3 : « Division euclidienne, multiples et diviseurs » (cases jumelles
quotient + reste) et « Distributivité simple » (avec des nombres seulement,
comme le chapitre 1 du manuel de référence). Le chapitre 1 n'a plus de
partie N1-N6 dans `generer_exercice()` d'app.py.

Format rendu : le même dictionnaire que les autres générateurs
(`enonce`, `correction`, `reponse_attendue`, `champs_reponse`). Les
exercices de calcul (N1 à N5) ont des champs `calcul_1` à `calcul_4` : l'appli
affiche chaque calcul à côté de sa case. La saisie et le score passent par
`mathicap_saisie.py`, comme pour N7 à N9.
"""
import random
from fractions import Fraction

from mathicap_format import montant_fr, nombre_fr
from mathicap_accord import accorder_exercice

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


def piocher(sac, cle, elements, nombre):
    """Tirage « en rotation » (test d'Amor du 16/12/2026 : tirage déséquilibré).

    Les éléments sont mis dans un sac, mélangés, puis tirés sans remise ; le sac
    est rempli de nouveau seulement quand il est vide. Sur une suite de tirages,
    chaque élément sort donc autant de fois que les autres (à 1 près), au lieu
    de dépendre du hasard. Dans un même tirage, pas de doublon tant que
    `elements` en contient assez. `sac` : dictionnaire gardé d'une série à
    l'autre (session de l'élève dans l'appli).
    """
    elements = list(elements)
    choisis = []
    while len(choisis) < nombre:
        # Seuls les éléments demandés comptent : un élément étranger laissé
        # dans le sac (autre banque, autre liste) ne doit jamais sortir.
        reserve = [x for x in (sac.get(cle) or []) if x in elements]
        if not reserve:
            reserve = elements[:]
            random.shuffle(reserve)
        libres = [x for x in reserve if x not in choisis]
        if not libres:  # moins d'éléments que de tirages : doublon permis
            libres = reserve
        choix = libres[0]
        reserve.remove(choix)
        sac[cle] = reserve
        choisis.append(choix)
    return choisis


def piocher_equilibre(comptes, elements, nombre):
    """Tirage « à tour de rôle » fondé sur l'historique de l'élève.

    Test d'Amor du 21/12/2026 : le sac de `piocher` vit dans la session ; il
    repart à zéro à chaque reconnexion (Reboot, fermeture de page), et
    certaines notions sortaient bien plus souvent que d'autres. Ici, on prend
    toujours un des éléments les MOINS tirés jusque-là (égalité : au hasard),
    sans doublon dans un même tirage tant que c'est possible.
    `comptes` : {élément: nombre de fois déjà tiré}, lu dans les séries
    enregistrées de l'élève.
    """
    elements = list(elements)
    comptes = {e: int((comptes or {}).get(e, 0)) for e in elements}
    choisis = []
    while len(choisis) < nombre and elements:
        libres = [e for e in elements if e not in choisis] or elements
        minimum = min(comptes[e] for e in libres)
        choix = random.choice([e for e in libres if comptes[e] == minimum])
        comptes[choix] += 1
        choisis.append(choix)
    return choisis


def questions_de(exercice):
    """Textes des questions d'un exercice (« 1. 47 × 1 000 » → « 47 × 1 000 »)."""
    enonce = exercice.get("enonce") if isinstance(exercice, dict) else None
    if not isinstance(enonce, str):
        return set()
    lignes = [re.sub(r"^\s*\d+\.\s*", "", l).strip()
              for l in enonce.split("\n") if re.match(r"^\s*\d+\.", l)]
    return {l for l in lignes if l} or {enonce.strip()}


def sans_repetition(fabrique, deja_vues, essais=30):
    """Exercice dont aucune question n'a déjà été posée à l'élève.

    Test d'Amor du 21/12/2026 : des questions revenaient avec les mêmes
    valeurs d'une série à l'autre. On retire l'exercice (même compétence ou
    même partie) jusqu'à `essais` fois ; si le choix de valeurs est épuisé,
    on garde l'essai qui répète le moins de questions. `deja_vues` (ensemble
    de textes) est complété avec les questions retenues.
    """
    meilleur, repetees_min = None, None
    for _ in range(max(1, essais)):
        exercice = fabrique()
        repetees = len(questions_de(exercice) & deja_vues)
        if meilleur is None or repetees < repetees_min:
            meilleur, repetees_min = exercice, repetees
        if repetees == 0:
            break
    deja_vues |= questions_de(meilleur)
    return meilleur


def _exercice_calcul(niveau, gabarits, consigne, identifiant, sac=None, trou=None):
    """4 calculs distincts ; chaque gabarit de la case apparaît (jusqu'à 4).

    Avec `sac` (N1 et N2 par compétence), les gabarits sont tirés en rotation
    d'un exercice à l'autre (voir piocher).
    `trou` : (identifiant, gabarit) d'une question à trou ; elle prend une des
    4 places, au hasard (décision d'Amor du 17/12/2026, voir banque_trous.py).
    """
    ordre = list(gabarits)
    random.shuffle(ordre)
    nombre = NOMBRE_QUESTIONS - (1 if trou else 0)
    if sac is not None:
        ordre = piocher(sac, f"gabarits {identifiant}", ordre, nombre)
    elif len(ordre) >= nombre:
        ordre = ordre[:nombre]
    else:
        ordre.append(random.choice(ordre))
    if trou:
        ident_trou, gabarit_trou = trou
        ordre.insert(random.randint(0, len(ordre)), ident_trou)
        gabarits = {**gabarits, ident_trou: gabarit_trou}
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
        if isinstance(valeur, tuple):
            # Division euclidienne : deux cases jumelles (quotient, reste) pour
            # UNE question, juste seulement si les deux sont justes
            # (décision d'Amor du 2/12/2026, voir mathicap_saisie).
            for suffixe, nom, attendu in zip(("quotient", "reste"),
                                             ("Quotient", "Reste"), valeur):
                champs.append({
                    "id": f"calcul_{numero}_{suffixe}",
                    "question": numero,
                    "libelle": f"{nom} du calcul {numero}",
                    "type": "nombre",
                    "attendu": attendu,
                    "unite": "",
                    "gabarit": ident,
                    "jumelle": f"calcul_{numero}",
                })
            continue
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


def generer_priorites(niveau, sac=None):
    """Un exercice de 4 questions de la partie Priorités, niveau 1 à 6."""
    if niveau in GABARITS_CALCUL_PRIORITES:
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_PRIORITES[niveau], CONSIGNE_PRIORITES,
            f"N{niveau}-PRI", sac,
        )
    if niveau == 6:
        # Même chemin que les autres parties (réponses distinctes, accords).
        return _exercice_probleme(GABARITS_PROBLEMES_PRIORITES)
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
        f"3. Quel est le prix de la commande après la réduction ?\n"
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
    # Jamais la masse du sac : son prix est déjà donné dans l'énoncé.
    m2 = random.choice([m for m in range(3, 7) if m * 10 != masse])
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


def _reponses_distinctes(champs):
    """Vrai si les 4 questions d'un problème ont des réponses toutes différentes
    (deux cases jumelles comptent pour une seule réponse)."""
    par_question = {}
    for champ in champs:
        par_question.setdefault(champ["question"], []).append(Fraction(str(champ["attendu"])))
    reponses = [tuple(v) for v in par_question.values()]
    return len(set(reponses)) == len(reponses)


def _exercice_probleme(gabarits):
    ident = random.choice(list(gabarits))
    # Règle N6 : deux questions d'un même problème n'ont pas la même réponse.
    # Une égalité de hasard (22,50 € d'économie et 22,50 € restants) fait
    # croire à l'élève qu'il s'est trompé : on refait le tirage (relecture
    # externe du 19/12/2026, validé par Amor).
    for _ in range(200):
        enonce, correction, champs = gabarits[ident]()
        if _reponses_distinctes(champs):
            break
    else:
        raise RuntimeError(f"{ident} : pas de tirage à réponses distinctes")
    # « 1 melons » → « 1 melon » quand un tirage donne 1 (mathicap_accord).
    return accorder_exercice({
        "id": ident,
        "enonce": enonce,
        "correction": correction,
        "reponse_attendue": None,
        "champs_reponse": champs,
        "mathicap_gabarits": [ident],
    })


def generer_decimaux(niveau, sac=None):
    """Un exercice de 4 questions de la partie Décimaux, niveau 1 à 6."""
    if niveau in GABARITS_CALCUL_DECIMAUX:
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_DECIMAUX[niveau], CONSIGNE_CALCUL, f"N{niveau}-DEC", sac)
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_DECIMAUX)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


def generer_division_decimal(niveau, sac=None):
    """Un exercice de 4 questions de la partie Division par un décimal."""
    if niveau in GABARITS_CALCUL_DIVISION_DECIMAL:
        consigne = CONSIGNE_DIVISION_N2 if niveau == 2 else CONSIGNE_CALCUL
        return _exercice_calcul(
            niveau, GABARITS_CALCUL_DIVISION_DECIMAL[niveau], consigne, f"N{niveau}-DIV", sac)
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_DIVISION_DECIMAL)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


# ---------------------------------------------------------------------------
# D. Division euclidienne, multiples et diviseurs (lot 3).
# Une question « Division euclidienne de n par d » a deux cases jumelles :
# le gabarit renvoie alors la valeur (quotient, reste).
# ---------------------------------------------------------------------------

PARTIE_DIVISION_EUCLIDIENNE = "Division euclidienne, multiples et diviseurs"
CONSIGNE_EUCLIDIENNE = "Donne le quotient et le reste, ou le nombre demandé :"


def _division(n, d):
    """Texte, valeur (quotient, reste) et correction d'une division euclidienne."""
    q, r = divmod(n, d)
    expr = f"Division euclidienne de {_fr(n)} par {_fr(d)}"
    return expr, (q, r), _correction_division(n, d)


def _correction_division(n, d):
    """Correction d'une division euclidienne (forme validée par Amor le 3/12) :
    « 141 ÷ 8 : quotient 17, reste 5. Vérification : 141 = 8 × 17 + 5, et 5 < 8. »"""
    q, r = divmod(n, d)
    return (f"{_fr(n)} ÷ {_fr(d)} : quotient {_fr(q)}, reste {_fr(r)}. "
            f"Vérification : {_fr(n)} = {_fr(d)} × {_fr(q)} + {_fr(r)}, et {_fr(r)} < {_fr(d)}.")


def _non_multiple(minimum, maximum, k):
    while True:
        n = random.randint(minimum, maximum)
        if n % k:
            return n


# D. N1 : petites divisions, multiples des tables.

def euc_n1_g1(rang):
    """division euclidienne, diviseur à un chiffre, dividende < 100"""
    d = random.randint(2, 5 + rang)
    q = random.randint(3, 6 + rang)
    r = random.randint(1, d - 1)
    return _division(d * q + r, d)


def euc_n1_g2(rang):
    """plus petit multiple de 2, 5 ou 10 plus grand qu'un nombre"""
    k = random.choice((2, 5, 10))
    n = _non_multiple(11, 60 + 20 * rang, k)
    m = (n // k + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {_fr(n)}"
    correction = (f"{_fr(m)} = {k} × {_fr(m // k)} : c'est un multiple de {k}, "
                  f"et c'est le premier après {_fr(n)}. Réponse : {_fr(m)}.")
    return expr, m, correction


def euc_n1_g3(rang):
    """plus grand multiple d'un nombre de 3 à 9 plus petit qu'un nombre"""
    k = random.randint(3, 9)
    n = _non_multiple(20, 70 + 10 * rang, k)
    m = (n // k) * k
    expr = f"Le plus grand multiple de {k} plus petit que {_fr(n)}"
    correction = (f"{k} × {_fr(m // k)} = {_fr(m)} et {k} × {_fr(m // k + 1)} = "
                  f"{_fr(m + k)}, trop grand. Réponse : {_fr(m)}.")
    return expr, m, correction


# D. N2 : les pièges.

def euc_n2_g1(rang):
    """dividende plus petit que le diviseur : quotient 0"""
    d = random.randint(6, 12 + 2 * rang)
    n = random.randint(1, d - 1)
    expr = f"Division euclidienne de {_fr(n)} par {_fr(d)}"
    correction = (f"{_fr(n)} est plus petit que {_fr(d)} : on ne peut faire aucun groupe "
                  f"complet. " + _correction_division(n, d))
    return expr, (0, n), correction


def euc_n2_g2(rang):
    """égalité donnée : le nombre ajouté est-il bien le reste ?"""
    a = random.randint(4, 9)
    b = random.randint(12, 20 + 5 * rang)
    c = random.randint(a + 1, min(2 * a - 1, b - 1))  # reste jamais nul
    n = a * b + c
    donnee = f"On donne {_fr(n)} = {a} × {_fr(b)} + {c}. "
    if random.random() < 0.5:
        expr, valeur, correction = _division(n, a)
        correction = (f"{c} n'est pas le reste de la division par {a}, car {c} ≥ {a}. "
                      + correction)
    else:
        expr, valeur, correction = _division(n, b)
        correction = f"{c} < {_fr(b)}, donc l'égalité donne directement : " + correction
    return donnee + expr, valeur, correction


def euc_n2_g3(rang):
    """un zéro dans le quotient"""
    d = random.randint(3, 9)
    q = random.randint(1, 9) * 100 + random.randint(1, 9)
    r = random.randint(1, d - 1)  # reste jamais nul (Amor, 3/12)
    return _division(d * q + r, d)


def euc_n2_g4(rang):
    """plus grand reste possible"""
    d = random.randint(5, 15 + 5 * rang)
    expr = f"Le plus grand reste possible dans une division euclidienne par {_fr(d)}"
    correction = (f"Le reste est toujours plus petit que le diviseur {_fr(d)}. "
                  f"Réponse : {_fr(d - 1)}.")
    return expr, d - 1, correction


# D. N3 : grandes divisions, critère de divisibilité par 9.

def euc_n3_g1(rang):
    """division par un nombre à deux chiffres"""
    d = random.randint(11, 25 + 5 * rang)
    q = random.randint(12, 40 + 20 * rang)
    r = random.randint(1, d - 1)
    return _division(d * q + r, d)


def euc_n3_g2(rang):
    """chiffre manquant pour être divisible par 9 (une seule réponse)"""
    while True:
        chiffres = [random.randint(1, 9)] + [random.randint(0, 9) for _ in range(2 + rang // 2)]
        place = random.randint(1, len(chiffres) - 1)
        connus = sum(c for i, c in enumerate(chiffres) if i != place)
        if connus % 9:
            break
    x = 9 - connus % 9
    affiche = "".join("■" if i == place else str(c) for i, c in enumerate(chiffres))
    complet = "".join(str(x) if i == place else str(c) for i, c in enumerate(chiffres))
    somme = " + ".join(str(x) if i == place else str(c) for i, c in enumerate(chiffres))
    expr = f"Le chiffre à écrire à la place de ■ pour que {affiche} soit divisible par 9"
    correction = (f"Avec {x} : {somme} = {connus + x}, un multiple de 9, donc "
                  f"{_fr(int(complet))} est divisible par 9. C'est le seul chiffre "
                  f"possible. Réponse : {x}.")
    return expr, x, correction


def euc_n3_g3(rang):
    """plus grand multiple d'un nombre à deux chiffres plus petit qu'un nombre rond"""
    while True:
        k = random.randint(12, 30)
        n = random.choice((100, 200, 300, 500, 1000))
        if n % k:
            break
    m = (n // k) * k
    expr = f"Le plus grand multiple de {k} plus petit que {_fr(n)}"
    correction = (f"Division euclidienne : {_fr(n)} = {k} × {_fr(n // k)} + {_fr(n % k)}. "
                  f"Donc {k} × {_fr(n // k)} = {_fr(m)}. Réponse : {_fr(m)}.")
    return expr, m, correction


# D. N4 : retrouver le dividende ; plusieurs critères à la fois.

def euc_n4_g1(rang):
    """retrouver le dividende"""
    d = random.randint(8, 15 + 5 * rang)
    q = random.randint(12, 30 + 10 * rang)
    r = random.randint(1, d - 1)
    n = d * q + r
    expr = (f"Le dividende d'une division euclidienne de diviseur {_fr(d)}, "
            f"de quotient {_fr(q)} et de reste {_fr(r)}")
    correction = (f"Dividende = diviseur × quotient + reste = {_fr(d)} × {_fr(q)} + {_fr(r)} "
                  f"= {_fr(d * q)} + {_fr(r)} = {_fr(n)}.")
    return expr, n, correction


def euc_n4_g2(rang):
    """grande division : dividende à 4 chiffres"""
    d = random.randint(21, 45)
    q = random.randint(30, 99 + 50 * rang)
    r = random.randint(1, d - 1)
    return _division(d * q + r, d)


PAIRES_CRITERES = ((2, 3), (2, 5), (2, 9), (3, 5), (3, 10), (5, 9), (9, 10))


def euc_n4_g3(rang):
    """plus petit nombre plus grand qu'un nombre, divisible par a et par b"""
    a, b = random.choice(PAIRES_CRITERES)
    m = a * b
    n = _non_multiple(100, 400 + 100 * rang, m)
    resultat = (n // m + 1) * m
    expr = (f"Le plus petit nombre plus grand que {_fr(n)} "
            f"divisible à la fois par {a} et par {b}")
    correction = (f"{_fr(resultat)} = {a} × {_fr(resultat // a)} et "
                  f"{_fr(resultat)} = {b} × {_fr(resultat // b)}. Aucun nombre entre "
                  f"{_fr(n)} et {_fr(resultat)} n'est divisible par {a} et par {b}. "
                  f"Réponse : {_fr(resultat)}.")
    return expr, resultat, correction


# D. N5 : diviseur commun et multiple commun (exercices 72c et 73 du manuel ;
# court rappel ajouté au cours), plus grand multiple, grande division.
# Décision d'Amor du 3/12/2026 : nombres simples au QCM, plus grands ici.

def _diviseurs(n):
    return [k for k in range(1, n + 1) if n % k == 0]


def _pgcd(a, b):
    while b:
        a, b = b, a % b
    return a


def euc_n5_g1(rang):
    """plus grand diviseur commun à deux nombres (jusqu'à 150)"""
    while True:
        g = random.randint(4, 12 + rang)
        m1, m2 = random.sample(range(2, 12), 2)
        if _pgcd(m1, m2) == 1 and g * max(m1, m2) <= 150:
            break
    a, b = sorted((g * m1, g * m2))
    da = ", ".join(_fr(k) for k in _diviseurs(a))
    db = ", ".join(_fr(k) for k in _diviseurs(b))
    expr = f"Le plus grand diviseur commun à {_fr(a)} et {_fr(b)}"
    correction = (f"Diviseurs de {_fr(a)} : {da}. Diviseurs de {_fr(b)} : {db}. "
                  f"Le plus grand diviseur commun est {_fr(g)}.")
    return expr, g, correction


def euc_n5_g4(rang):
    """plus petit multiple commun, autre que 0, à deux nombres (jusqu'à 20)"""
    while True:
        a, b = sorted(random.sample(range(6, 21), 2))
        g = _pgcd(a, b)
        if g > 1 and b % a:
            break
    m = a * b // g
    ma = ", ".join(_fr(a * k) for k in range(1, m // a + 1))
    mb = ", ".join(_fr(b * k) for k in range(1, m // b + 1))
    expr = f"Le plus petit multiple commun à {a} et {b}, autre que 0"
    correction = (f"Multiples de {a} : {ma}. Multiples de {b} : {mb}. "
                  f"Le plus petit multiple commun est {_fr(m)}.")
    return expr, m, correction


def euc_n5_g2(rang):
    """plus grand multiple d'un nombre à deux chiffres plus petit qu'un nombre à 4 chiffres"""
    while True:
        k = random.randint(13, 49)
        n = random.choice((1000, 2000, 2500, 3000, 5000))
        if n % k:
            break
    m = (n // k) * k
    expr = f"Le plus grand multiple de {k} plus petit que {_fr(n)}"
    correction = (f"Division euclidienne : {_fr(n)} = {k} × {_fr(n // k)} + {_fr(n % k)}. "
                  f"Donc {k} × {_fr(n // k)} = {_fr(m)}. Réponse : {_fr(m)}.")
    return expr, m, correction


def euc_n5_g3(rang):
    """division d'un nombre à 4 chiffres par un nombre à deux chiffres (46 à 99)"""
    d = random.randint(46, 99)
    q = random.randint(25, 99 + 20 * rang)
    r = random.randint(1, d - 1)
    return _division(d * q + r, d)


GABARITS_CALCUL_EUCLIDIENNE = {
    1: {"N1-EUC-G1": euc_n1_g1, "N1-EUC-G2": euc_n1_g2, "N1-EUC-G3": euc_n1_g3},
    2: {"N2-EUC-G1": euc_n2_g1, "N2-EUC-G2": euc_n2_g2, "N2-EUC-G3": euc_n2_g3,
        "N2-EUC-G4": euc_n2_g4},
    3: {"N3-EUC-G1": euc_n3_g1, "N3-EUC-G2": euc_n3_g2, "N3-EUC-G3": euc_n3_g3},
    4: {"N4-EUC-G1": euc_n4_g1, "N4-EUC-G2": euc_n4_g2, "N4-EUC-G3": euc_n4_g3},
    5: {"N5-EUC-G1": euc_n5_g1, "N5-EUC-G2": euc_n5_g2, "N5-EUC-G3": euc_n5_g3,
        "N5-EUC-G4": euc_n5_g4},
}


# D. N6 : problèmes simples (une division euclidienne, puis 1 opération).

def _champs_jumeaux(numero, libelle_q, q, unite_q, libelle_r, r, unite_r):
    """Question de problème en deux cases jumelles (quotient, reste) : UNE
    question, juste seulement si les deux cases sont justes (Amor, 3/12/2026)."""
    return [
        {"id": f"question_{numero}_quotient", "question": numero, "libelle": libelle_q,
         "type": "nombre", "attendu": q, "unite": unite_q, "jumelle": f"question_{numero}"},
        {"id": f"question_{numero}_reste", "question": numero, "libelle": libelle_r,
         "type": "nombre", "attendu": r, "unite": unite_r, "jumelle": f"question_{numero}"},
    ]


def euc_n6_p1():
    """Melons rangés en caisses (manuel, exercice résolu 4)."""
    k = random.randint(8, 15)
    q = random.randint(10, 20)
    r = random.randint(1, k - 1)
    n = k * q + r
    # Prix d'une caisse différent du nombre de melons par caisse : sinon les
    # questions 2 et 3 ont la même réponse (demande du 3/12/2026).
    prix = random.choice([p for p in range(12, 31) if p != k])
    unite = random.randint(2, 4)
    enonce = (
        f"Louis est maraîcher. Il a récolté {_fr(n)} melons. "
        f"Il les range dans des caisses de {k} melons. "
        f"Il vend chaque caisse complète {prix} €, et les melons restants "
        f"{unite} € l'un.\n\n"
        f"1. Combien de caisses complètes Louis remplit-il, et combien de melons "
        f"reste-t-il ?\n"
        f"2. Combien rapporte la vente des caisses complètes ?\n"
        f"3. Combien de melons y a-t-il dans les caisses complètes ?\n"
        f"4. Combien Louis gagne-t-il en tout, en vendant les caisses complètes "
        f"et les melons restants ?"
    )
    correction = (
        f"1. {_correction_division(n, k)} Donc {q} caisses complètes, et il reste {r} melons.\n\n"
        f"2. Vente : {q} × {prix} = {_fr(q * prix)} €.\n\n"
        f"3. Melons dans les caisses complètes : {q} × {k} = {_fr(q * k)} melons.\n\n"
        f"4. Gain total : {_fr(q * prix)} + {r} × {unite} = {_fr(q * prix)} + {r * unite} "
        f"= {_fr(q * prix + r * unite)} €."
    )
    champs = _champs_jumeaux(1, "Caisses complètes", q, "caisses",
                             "Melons restants", r, "melons") + [
        _champ(2, "Vente des caisses complètes", q * prix, "€"),
        _champ(3, "Melons dans les caisses complètes", q * k, "melons"),
        _champ(4, "Gain total", q * prix + r * unite, "€"),
    ]
    return enonce, correction, champs


def euc_n6_p2():
    """Tournoi : équipes complètes."""
    t = random.randint(11, 15)
    q = random.randint(8, 14)
    r = random.randint(2, t - 1)  # « r élèves restent » : r ≥ 2
    n = t * q + r
    ballons = random.randint(2, 5)
    enonce = (
        f"{_fr(n)} élèves du collège sont inscrits à un tournoi. "
        f"Chaque équipe compte {t} joueurs. "
        f"Chaque équipe complète reçoit {ballons} ballons.\n\n"
        f"1. Combien d'équipes complètes peut-on former, et combien d'élèves "
        f"restent sans équipe ?\n"
        f"2. Combien d'élèves jouent dans les équipes complètes ?\n"
        f"3. Combien de ballons faut-il pour les équipes complètes ?\n"
        f"4. Combien d'élèves manque-t-il pour former une équipe de plus ?"
    )
    correction = (
        f"1. {_correction_division(n, t)} Donc {q} équipes complètes, et {r} élèves "
        f"restent sans équipe.\n\n"
        f"2. Élèves dans les équipes complètes : {q} × {t} = {_fr(q * t)} élèves.\n\n"
        f"3. Ballons : {q} × {ballons} = {q * ballons} ballons.\n\n"
        f"4. Élèves manquants : {t} {MOINS} {r} = {t - r} élèves."
    )
    champs = _champs_jumeaux(1, "Équipes complètes", q, "équipes",
                             "Élèves sans équipe", r, "élèves") + [
        _champ(2, "Élèves dans les équipes complètes", q * t, "élèves"),
        _champ(3, "Ballons pour les équipes complètes", q * ballons, "ballons"),
        _champ(4, "Élèves manquants pour une équipe de plus", t - r, "élèves"),
    ]
    return enonce, correction, champs


def euc_n6_p3():
    """Lots identiques de billes et de cartes (manuel, exercice 117)."""
    a = random.randint(6, 9)
    qb = random.randint(12, 18)
    r = random.randint(2, a - 1)  # « r élèves restent » : r ≥ 2
    billes = a * qb + r
    qc = random.randint(10, 20)
    cartes = a * qc
    enonce = (
        f"Mahé a {_fr(billes)} billes et {_fr(cartes)} cartes. "
        f"Il invite {a} copains et prépare {a} lots identiques : "
        f"le même nombre de billes et de cartes dans chaque lot.\n\n"
        f"1. Combien de billes met-il dans chaque lot, et combien de billes "
        f"ne sont pas utilisées ?\n"
        f"2. Combien de cartes met-il dans chaque lot ?\n"
        f"3. Combien de billes lui manque-t-il pour mettre une bille de plus "
        f"dans chaque lot ?\n"
        f"4. Combien de billes faudrait-il en tout pour avoir {qb + 1} billes "
        f"dans chaque lot ?"
    )
    correction = (
        f"1. {_correction_division(billes, a)} Donc {qb} billes par lot, et {r} billes "
        f"ne sont pas utilisées.\n\n"
        f"2. Cartes par lot : {_fr(cartes)} ÷ {a} = {qc} cartes.\n\n"
        f"3. Billes manquantes : {a} {MOINS} {r} = {a - r} billes.\n\n"
        f"4. Billes en tout : {a} × {qb + 1} = {_fr(a * (qb + 1))} billes."
    )
    champs = _champs_jumeaux(1, "Billes par lot", qb, "billes",
                             "Billes non utilisées", r, "billes") + [
        _champ(2, "Cartes par lot", qc, "cartes"),
        _champ(3, "Billes manquantes", a - r, "billes"),
        _champ(4, "Billes nécessaires en tout", a * (qb + 1), "billes"),
    ]
    return enonce, correction, champs


def euc_n6_p4():
    """Cars à réserver : arrondir au-dessus (référentiel, lot 4)."""
    c = random.choice((40, 45, 48, 50, 52, 55, 60))
    q = random.randint(3, 6)
    r = random.randint(2, c - 1)  # « r élèves restent » : r ≥ 2
    n = c * q + r
    prix = random.randint(5, 9) * 50
    enonce = (
        f"Pour une sortie, {_fr(n)} élèves prennent le car. "
        f"Chaque car a {c} places et coûte {prix} €.\n\n"
        f"1. Combien de cars peut-on remplir complètement, et combien d'élèves "
        f"restent alors sans place ?\n"
        f"2. Combien de cars faut-il réserver pour emmener tous les élèves ?\n"
        f"3. Combien de places restent libres dans le dernier car ?\n"
        f"4. Combien coûtent les cars réservés ?"
    )
    correction = (
        f"1. {_correction_division(n, c)} Donc {q} cars remplis, et {r} élèves "
        f"restent sans place.\n\n"
        f"2. Cars à réserver : il faut un car de plus pour ces {r} élèves, "
        f"{q} + 1 = {q + 1} cars.\n\n"
        f"3. Places libres : {c} {MOINS} {r} = {c - r} places.\n\n"
        f"4. Prix des cars : {q + 1} × {prix} = {_fr((q + 1) * prix)} €."
    )
    champs = _champs_jumeaux(1, "Cars remplis", q, "cars",
                             "Élèves sans place", r, "élèves") + [
        _champ(2, "Cars à réserver", q + 1, "cars"),
        _champ(3, "Places libres dans le dernier car", c - r, "places"),
        _champ(4, "Prix des cars", (q + 1) * prix, "€"),
    ]
    return enonce, correction, champs


def _de(groupe):
    """« le premier » → « du premier » ; « la première » → « de la première »."""
    return "du " + groupe[3:] if groupe.startswith("le ") else "de " + groupe


PAIRES_DEPARTS = ((4, 6), (4, 10), (6, 10), (6, 15), (10, 15), (12, 15), (12, 20),
                  (15, 20), (6, 20), (10, 12))


def euc_n6_p5():
    """Deux départs qui se répètent : multiple commun (référentiel, lot 4)."""
    a, c = random.choice(PAIRES_DEPARTS)
    m = a * c // _pgcd(a, c)
    heure = random.randint(6, 11)
    duree = random.choice((1, 2, 3))
    lieu = random.choice(("la gare", "la mairie", "la piscine", "la place du marché"))
    minutes = 60 * duree
    vehicule, le1, le2, il, ils = random.choice((
        ("bus", "Le premier", "le second", "il", "ils"),
        ("navettes", "La première", "la seconde", "elle", "elles"),
    ))
    p1, p2 = le1.lower(), le2
    enonce = (
        f"Deux {vehicule} partent ensemble de {lieu} à {heure} h. "
        f"{le1} repart toutes les {a} minutes, {le2} toutes les {c} minutes. "
        f"On observe les départs pendant {duree} h ({minutes} minutes), "
        f"sans compter le départ de {heure} h.\n\n"
        f"1. Combien de fois {p1} repart-{il} pendant ces {minutes} minutes ?\n"
        f"2. Combien de fois {p2} repart-{il} pendant ces {minutes} minutes ?\n"
        f"3. Au bout de combien de minutes repartent-{ils} ensemble pour la première fois ?\n"
        f"4. Combien de fois repartent-{ils} ensemble pendant ces {minutes} minutes ?"
    )
    ma = ", ".join(str(a * k) for k in range(1, m // a + 1))
    mc = ", ".join(str(c * k) for k in range(1, m // c + 1))
    correction = (
        f"1. Départs {_de(p1)} : {minutes} ÷ {a} = {minutes // a} fois.\n\n"
        f"2. Départs {_de(p2)} : {minutes} ÷ {c} = {minutes // c} fois.\n\n"
        f"3. Premier départ commun : multiples de {a} : {ma} ; multiples de {c} : {mc}. "
        f"Le plus petit multiple commun est {m}, donc au bout de {m} minutes.\n\n"
        f"4. Départs communs : {minutes} ÷ {m} = {minutes // m} fois."
    )
    champs = [
        _champ(1, f"Départs {_de(p1)}", minutes // a, ""),
        _champ(2, f"Départs {_de(p2)}", minutes // c, ""),
        _champ(3, "Premier départ commun", m, "min"),
        _champ(4, "Départs communs", minutes // m, ""),
    ]
    return enonce, correction, champs


GABARITS_PROBLEMES_EUCLIDIENNE = {
    "N6-EUC-P1": euc_n6_p1,
    "N6-EUC-P2": euc_n6_p2,
    "N6-EUC-P3": euc_n6_p3,
    "N6-EUC-P4": euc_n6_p4,
    "N6-EUC-P5": euc_n6_p5,
}


def generer_division_euclidienne(niveau, sac=None):
    """Un exercice de 4 questions : division euclidienne, multiples et diviseurs."""
    if niveau in GABARITS_CALCUL_EUCLIDIENNE:
        return _exercice_calcul(niveau, GABARITS_CALCUL_EUCLIDIENNE[niveau],
                                CONSIGNE_EUCLIDIENNE, f"N{niveau}-EUC", sac)
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_EUCLIDIENNE)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


# ---------------------------------------------------------------------------
# E. Distributivité simple (lot 3), avec des nombres seulement :
# k × (a + b) = k × a + k × b et k × (a − b) = k × a − k × b.
# ---------------------------------------------------------------------------

PARTIE_DISTRIBUTIVITE = "Distributivité simple"
CONSIGNE_DISTRIBUTIVITE = "Calcule astucieusement, en utilisant la distributivité :"
# N4-N5 : anciens modèles à compléter et nouveaux calculs astucieux (enrichissement).
CONSIGNE_DISTRIBUTIVITE_N4 = "Calcule astucieusement, ou complète :"
CONSIGNE_DISTRIBUTIVITE_N5 = "Calcule astucieusement, ou complète :"


# E. N1 : multiplier par 101, 99, 19 ou 21.

def dis_n1_g1(rang):
    """k × 101"""
    k = random.randint(12, 40 + 20 * rang)
    expr = f"{k} × 101"
    return expr, k * 101, _chaine(expr, f"{k} × 100 + {k} × 1",
                                  f"{_fr(k * 100)} + {k}", _fr(k * 101))


def dis_n1_g2(rang):
    """k × 99"""
    k = random.randint(2, 25 + 5 * rang)
    expr = f"{k} × 99"
    return expr, k * 99, _chaine(expr, f"{k} × 100 {MOINS} {k} × 1",
                                 f"{_fr(k * 100)} {MOINS} {k}", _fr(k * 99))


def dis_n1_g3(rang):
    """k × 19, k × 21… : une dizaine plus ou moins 1"""
    k = random.randint(3, 9)
    dizaine = 10 * random.randint(2, 5 + rang)
    if random.random() < 0.5:
        m, etape, valeur = dizaine + 1, f"{k} × {dizaine} + {k} × 1", k * (dizaine + 1)
        calcul = f"{_fr(k * dizaine)} + {k}"
    else:
        m, etape, valeur = dizaine - 1, f"{k} × {dizaine} {MOINS} {k} × 1", k * (dizaine - 1)
        calcul = f"{_fr(k * dizaine)} {MOINS} {k}"
    expr = f"{k} × {m}"
    return expr, valeur, _chaine(expr, etape, calcul, _fr(valeur))


# E. N2 : mettre le facteur commun en évidence (factoriser).

def dis_n2_g1(rang):
    """a × k + b × k avec a + b = 100"""
    k = random.randint(11, 60 + 20 * rang)
    a = random.randint(81, 99)
    b = 100 - a
    expr = f"{a} × {k} + {b} × {k}"
    return expr, 100 * k, _chaine(expr, f"({a} + {b}) × {k}", f"100 × {k}", _fr(100 * k))


def dis_n2_g2(rang):
    """k × a − k × b avec a − b = 10 ou 100"""
    k = random.randint(11, 60 + 20 * rang)
    ecart = random.choice((10, 100))
    b = random.randint(2, 40)
    a = b + ecart
    expr = f"{k} × {a} {MOINS} {k} × {b}"
    return expr, k * ecart, _chaine(expr, f"{k} × ({a} {MOINS} {b})", f"{k} × {ecart}",
                                    _fr(k * ecart))


def dis_n2_g3(rang):
    """k × a + k × b avec a + b = 10 ou 20"""
    k = random.randint(11, 40 + 10 * rang)
    total = random.choice((10, 20))
    a = random.randint(2, total - 2)
    b = total - a
    expr = f"{k} × {a} + {k} × {b}"
    return expr, k * total, _chaine(expr, f"{k} × ({a} + {b})", f"{k} × {total}",
                                    _fr(k * total))


# E. N3 : les mêmes méthodes avec des nombres décimaux.

def dis_n3_g1(rang):
    """d × a + d × b, a + b = 10, a et b décimaux"""
    d = _dixiemes(11, 199 + 100 * rang)
    a = _dixiemes(11, 89)
    b = 1000 - a
    expr = f"{_t(d)} × {_t(a)} + {_t(d)} × {_t(b)}"
    return expr, _c(d * 10), _chaine(expr, f"{_t(d)} × ({_t(a)} + {_t(b)})",
                                     f"{_t(d)} × 10", _t(d * 10))


def dis_n3_g2(rang):
    """d × 99 ou d × 101, d décimal"""
    d = _dixiemes(11, 99 + 50 * rang)
    if random.random() < 0.5:
        expr = f"{_t(d)} × 99"
        return expr, _c(d * 99), _chaine(expr, f"{_t(d)} × 100 {MOINS} {_t(d)} × 1",
                                         f"{_t(d * 100)} {MOINS} {_t(d)}", _t(d * 99))
    expr = f"{_t(d)} × 101"
    return expr, _c(d * 101), _chaine(expr, f"{_t(d)} × 100 + {_t(d)} × 1",
                                      f"{_t(d * 100)} + {_t(d)}", _t(d * 101))


def dis_n3_g3(rang):
    """d × a + b × d, a + b = 1 (a et b décimaux)"""
    d = _dixiemes(11, 99 + 50 * rang)
    a = random.randint(1, 9) * 10
    b = 100 - a
    expr = f"{_t(d)} × {_t(a)} + {_t(b)} × {_t(d)}"
    return expr, _c(d), _chaine(expr, f"{_t(d)} × ({_t(a)} + {_t(b)})",
                                f"{_t(d)} × 1", _t(d))


# E. N4 : utiliser un résultat donné. L'élève complète le calcul : le nombre
# demandé oblige à passer par la distributivité (demande d'Amor du 5/12/2026 :
# la seule case du résultat final se calculait sans la méthode).

def _n4_complete(donnee, egalite, etapes, valeur, manquant):
    """« Sachant que …, alors … = … + … » ; correction complète, puis le nombre."""
    affiche = f"Sachant que {donnee}, alors {egalite}"
    correction = (f"{_chaine(*etapes, valeur)}. Le nombre manquant est {manquant}.")
    return affiche, correction


def dis_n4_g1(rang):
    """a × (b ± 1) ou a × (b + 10) = a × b ± …, sachant a × b"""
    a = random.randint(12, 40 + 10 * rang)
    b = random.randint(11, 30)
    p = a * b
    ajout = random.choice((1, -1, 10))
    if ajout > 0:
        expr = f"{a} × {b + ajout}"
        egalite = f"{expr} = {_fr(p)} + …"
        etapes = (expr, f"{a} × ({b} + {ajout})", f"{a} × {b} + {a} × {ajout}",
                  f"{_fr(p)} + {_fr(a * ajout)}")
        manquant = a * ajout
    else:
        expr = f"{a} × {b - 1}"
        egalite = f"{expr} = {_fr(p)} {MOINS} …"
        etapes = (expr, f"{a} × ({b} {MOINS} 1)", f"{a} × {b} {MOINS} {a} × 1",
                  f"{_fr(p)} {MOINS} {a}")
        manquant = a
    affiche, correction = _n4_complete(f"{a} × {b} = {_fr(p)}", egalite, etapes,
                                       _fr(a * (b + ajout)), _fr(manquant))
    return affiche, manquant, correction


def dis_n4_g2(rang):
    """a × (100m + n) = … + a × n, sachant a × m et a × n"""
    a = random.randint(12, 49)
    m, n = random.sample(range(2, 10), 2)
    nombre = 100 * m + n
    expr = f"{a} × {nombre}"
    manquant = a * 100 * m
    affiche, correction = _n4_complete(
        f"{a} × {m} = {a * m} et {a} × {n} = {a * n}",
        f"{expr} = … + {a * n}",
        (expr, f"{a} × ({100 * m} + {n})", f"{a} × {100 * m} + {a} × {n}",
         f"{_fr(manquant)} + {a * n}"),
        _fr(a * nombre), _fr(manquant))
    return affiche, manquant, correction


def dis_n4_g3(rang):
    """(a ± 1) × b = a × b ± …, sachant a × b (décimaux)"""
    a = _dixiemes(21, 99)
    b = _dixiemes(11, 99)
    p = a * b // 100
    if random.random() < 0.5:
        expr = f"{_t(a + 100)} × {_t(b)}"
        egalite = f"{expr} = {_t(p)} + …"
        etapes = (expr, f"({_t(a)} + 1) × {_t(b)}", f"{_t(a)} × {_t(b)} + 1 × {_t(b)}",
                  f"{_t(p)} + {_t(b)}")
        valeur = p + b
    else:
        expr = f"{_t(a - 100)} × {_t(b)}"
        egalite = f"{expr} = {_t(p)} {MOINS} …"
        etapes = (expr, f"({_t(a)} {MOINS} 1) × {_t(b)}",
                  f"{_t(a)} × {_t(b)} {MOINS} 1 × {_t(b)}", f"{_t(p)} {MOINS} {_t(b)}")
        valeur = p - b
    affiche, correction = _n4_complete(f"{_t(a)} × {_t(b)} = {_t(p)}", egalite, etapes,
                                       _t(valeur), _t(b))
    return affiche, _c(b), correction


# E. N5 : compléter une égalité (le nombre manquant est noté « … »).

def dis_n5_g1(rang):
    """développer une somme : k × (a + b) = k × … + k × b"""
    k, a, b = _dixiemes(11, 99), _dixiemes(11, 99), _dixiemes(11, 99)
    expr = f"{_t(k)} × ({_t(a)} + {_t(b)}) = {_t(k)} × … + {_t(k)} × {_t(b)}"
    correction = (f"{_t(k)} × ({_t(a)} + {_t(b)}) = {_t(k)} × {_t(a)} + {_t(k)} × {_t(b)}. "
                  f"Le nombre manquant est {_t(a)}.")
    return expr, _c(a), correction


def dis_n5_g2(rang):
    """factoriser une somme : k × a + k × b = … × (a + b)"""
    k, a, b = _dixiemes(11, 199), _dixiemes(11, 99), _dixiemes(11, 99)
    expr = f"{_t(k)} × {_t(a)} + {_t(k)} × {_t(b)} = … × ({_t(a)} + {_t(b)})"
    correction = (f"{_t(k)} est le facteur commun : {_t(k)} × {_t(a)} + {_t(k)} × {_t(b)} "
                  f"= {_t(k)} × ({_t(a)} + {_t(b)}). Le nombre manquant est {_t(k)}.")
    return expr, _c(k), correction


def dis_n5_g3(rang):
    """une différence : k × (a − b) = k × … − k × b"""
    k = _dixiemes(11, 99)
    while True:
        a, b = _centiemes(101, 999), _centiemes(101, 999)
        if a > b:
            break
    expr = f"{_t(k)} × ({_t(a)} {MOINS} {_t(b)}) = {_t(k)} × … {MOINS} {_t(k)} × {_t(b)}"
    correction = (f"{_t(k)} × ({_t(a)} {MOINS} {_t(b)}) = {_t(k)} × {_t(a)} {MOINS} "
                  f"{_t(k)} × {_t(b)}. Le nombre manquant est {_t(a)}.")
    return expr, _c(a), correction


GABARITS_CALCUL_DISTRIBUTIVITE = {
    1: {"N1-DIS-G1": dis_n1_g1, "N1-DIS-G2": dis_n1_g2, "N1-DIS-G3": dis_n1_g3},
    2: {"N2-DIS-G1": dis_n2_g1, "N2-DIS-G2": dis_n2_g2, "N2-DIS-G3": dis_n2_g3},
    3: {"N3-DIS-G1": dis_n3_g1, "N3-DIS-G2": dis_n3_g2, "N3-DIS-G3": dis_n3_g3},
    4: {"N4-DIS-G1": dis_n4_g1, "N4-DIS-G2": dis_n4_g2, "N4-DIS-G3": dis_n4_g3},
    5: {"N5-DIS-G1": dis_n5_g1, "N5-DIS-G2": dis_n5_g2, "N5-DIS-G3": dis_n5_g3},
}


# E. N6 : problèmes simples où la distributivité évite un calcul.

def dis_n6_p1():
    """Tasses et soucoupes (manuel, exercice 57)."""
    n = random.randint(4, 12)
    total = random.choice((300, 400, 500, 600))
    a = random.randint(11, total // 10 - 11) * 10 + 5
    b = total - a
    enonce = (
        f"Nina achète {n} tasses à {_eu(a)} € l'une et {n} soucoupes "
        f"à {_eu(b)} € l'une.\n\n"
        f"1. Combien coûtent une tasse et une soucoupe ensemble ?\n"
        f"2. Combien Nina paie-t-elle en tout ?\n"
        f"3. Combien coûtent les {n} tasses ?\n"
        f"4. Combien coûtent les {n} soucoupes ?"
    )
    correction = (
        f"1. Une tasse et une soucoupe : {_eu(a)} + {_eu(b)} = {_eu(total)} €.\n\n"
        f"2. Total : {n} × ({_eu(a)} + {_eu(b)}) = {n} × {_eu(total)} = {_eu(n * total)} €.\n"
        f"C'est la distributivité : {n} × {_eu(a)} + {n} × {_eu(b)} = "
        f"{n} × ({_eu(a)} + {_eu(b)}).\n\n"
        f"3. Tasses : {n} × {_eu(a)} = {_eu(n * a)} €.\n\n"
        f"4. Soucoupes : {n} × {_eu(b)} = {_eu(n * b)} €."
    )
    champs = [
        _champ(1, "Prix d'une tasse et d'une soucoupe", _c(total)),
        _champ(2, "Somme payée en tout", _c(n * total)),
        _champ(3, "Prix des tasses", _c(n * a)),
        _champ(4, "Prix des soucoupes", _c(n * b)),
    ]
    return enonce, correction, champs


def dis_n6_p2():
    """Acheter 19 stylos : 20 stylos moins 1 (manuel, exercice 62)."""
    dizaines = random.randint(2, 5)
    n = 10 * dizaines - 1
    p = random.randint(24, 79) * 5
    rond = 10 * dizaines * p
    prix = n * p
    billet = random.choice([b for b in (50, 100, 200) if b * 100 > prix])
    enonce = (
        f"Nathan veut acheter {n} stylos à {_eu(p)} € l'un. "
        f"Il calcule d'abord le prix de {10 * dizaines} stylos.\n\n"
        f"1. Combien coûtent {10 * dizaines} stylos ?\n"
        f"2. Combien coûtent les {n} stylos ?\n"
        f"3. Nathan paie ses {n} stylos avec un billet de {billet} €. Combien lui rend-on ?\n"
        f"4. Combien coûteraient {n + 2} stylos ?"
    )
    correction = (
        f"1. {10 * dizaines} stylos : {10 * dizaines} × {_eu(p)} = {_eu(rond)} €.\n\n"
        f"2. {n} stylos : {_eu(rond)} {MOINS} {_eu(p)} = {_eu(prix)} €.\n"
        f"C'est la distributivité : {n} × {_eu(p)} = ({10 * dizaines} {MOINS} 1) × {_eu(p)}.\n\n"
        f"3. Monnaie rendue : {billet} {MOINS} {_eu(prix)} = {_eu(billet * 100 - prix)} €.\n\n"
        f"4. {n + 2} stylos : {_eu(rond)} + {_eu(p)} = {_eu(rond + p)} €."
    )
    champs = [
        _champ(1, f"Prix de {10 * dizaines} stylos", _c(rond)),
        _champ(2, f"Prix de {n} stylos", _c(prix)),
        _champ(3, "Monnaie rendue", _c(billet * 100 - prix)),
        _champ(4, f"Prix de {n + 2} stylos", _c(rond + p)),
    ]
    return enonce, correction, champs


def dis_n6_p3():
    """Sortie au cinéma : billet et boisson pour chaque ami."""
    n = random.randint(3, 10)
    a = random.randint(12, 20) * 50
    b = random.randint(3, 10) * 50
    enonce = (
        f"{n} amis vont au cinéma. Chacun achète un billet à {_eu(a)} € "
        f"et une boisson à {_eu(b)} €.\n\n"
        f"1. Combien coûtent tous les billets ?\n"
        f"2. Combien coûtent toutes les boissons ?\n"
        f"3. Combien le groupe dépense-t-il en tout ?\n"
        f"4. Combien chaque ami dépense-t-il ?"
    )
    correction = (
        f"1. Billets : {n} × {_eu(a)} = {_eu(n * a)} €.\n\n"
        f"2. Boissons : {n} × {_eu(b)} = {_eu(n * b)} €.\n\n"
        f"3. Total : {_eu(n * a)} + {_eu(n * b)} = {_eu(n * (a + b))} €.\n"
        f"Avec la distributivité : {n} × ({_eu(a)} + {_eu(b)}) = "
        f"{n} × {_eu(a + b)} = {_eu(n * (a + b))} €.\n\n"
        f"4. Par ami : {_eu(a)} + {_eu(b)} = {_eu(a + b)} €."
    )
    champs = [
        _champ(1, "Prix des billets", _c(n * a)),
        _champ(2, "Prix des boissons", _c(n * b)),
        _champ(3, "Dépense totale", _c(n * (a + b))),
        _champ(4, "Dépense de chaque ami", _c(a + b)),
    ]
    return enonce, correction, champs


def dis_n6_p4():
    """L'erreur de Lila : oublier de multiplier le second terme (référentiel, lot 4)."""
    n = random.randint(4, 12)
    a = random.randint(4, 16) * 50
    b = random.randint(2, 8) * 50
    faux = n * a + b
    juste = n * (a + b)
    enonce = (
        f"Un paquet contient un cahier à {_eu(a)} € et un stylo à {_eu(b)} €. "
        f"Lila achète {n} paquets. Pour trouver le prix, elle écrit : "
        f"{n} × {_eu(a)} + {_eu(b)}.\n\n"
        f"1. Quel résultat Lila obtient-elle avec son calcul ?\n"
        f"2. Quel est le prix correct des {n} paquets ?\n"
        f"3. De combien Lila s'est-elle trompée ?\n"
        f"4. Combien coûtent les {n} stylos ?"
    )
    correction = (
        f"1. Calcul de Lila : {n} × {_eu(a)} + {_eu(b)} = {_eu(n * a)} + {_eu(b)} "
        f"= {_eu(faux)} €.\n\n"
        f"2. Prix correct : {n} × ({_eu(a)} + {_eu(b)}) = {n} × {_eu(a + b)} = {_eu(juste)} €.\n"
        f"Il faut multiplier le prix du cahier ET celui du stylo par {n}.\n\n"
        f"3. Erreur : {_eu(juste)} {MOINS} {_eu(faux)} = {_eu(juste - faux)} €.\n\n"
        f"4. Stylos : {n} × {_eu(b)} = {_eu(n * b)} €."
    )
    champs = [
        _champ(1, "Résultat de Lila", _c(faux)),
        _champ(2, "Prix correct", _c(juste)),
        _champ(3, "Écart", _c(juste - faux)),
        _champ(4, "Prix des stylos", _c(n * b)),
    ]
    return enonce, correction, champs


def dis_n6_p5():
    """Remise sur chaque article et budget restant (référentiel, lot 4)."""
    n = random.randint(5, 15)
    p = random.randint(12, 40) * 50
    r = random.randint(1, 4) * 50
    prix = n * (p - r)
    budget = (prix // 1000 + random.randint(1, 3)) * 1000
    enonce = (
        f"Un club achète {n} ballons à {_eu(p)} € l'un. Le magasin fait une remise "
        f"de {_eu(r)} € sur chaque ballon. Le club dispose de {_eu(budget)} €.\n\n"
        f"1. Quel est le prix d'un ballon après la remise ?\n"
        f"2. Combien le club paie-t-il pour les {n} ballons ?\n"
        f"3. Combien le club économise-t-il grâce à la remise ?\n"
        f"4. Combien d'argent reste-t-il au club ?"
    )
    correction = (
        f"1. Prix après remise : {_eu(p)} {MOINS} {_eu(r)} = {_eu(p - r)} €.\n\n"
        f"2. Prix payé : {n} × {_eu(p - r)} = {_eu(prix)} €.\n"
        f"Avec la distributivité : {n} × ({_eu(p)} {MOINS} {_eu(r)}) = "
        f"{n} × {_eu(p)} {MOINS} {n} × {_eu(r)}.\n\n"
        f"3. Économie : {n} × {_eu(r)} = {_eu(n * r)} €.\n\n"
        f"4. Argent restant : {_eu(budget)} {MOINS} {_eu(prix)} = {_eu(budget - prix)} €."
    )
    champs = [
        _champ(1, "Prix d'un ballon après remise", _c(p - r)),
        _champ(2, "Prix payé", _c(prix)),
        _champ(3, "Économie", _c(n * r)),
        _champ(4, "Argent restant", _c(budget - prix)),
    ]
    return enonce, correction, champs


GABARITS_PROBLEMES_DISTRIBUTIVITE = {
    "N6-DIS-P1": dis_n6_p1,
    "N6-DIS-P2": dis_n6_p2,
    "N6-DIS-P3": dis_n6_p3,
    "N6-DIS-P4": dis_n6_p4,
    "N6-DIS-P5": dis_n6_p5,
}

CONSIGNES_DISTRIBUTIVITE = {4: CONSIGNE_DISTRIBUTIVITE_N4, 5: CONSIGNE_DISTRIBUTIVITE_N5}


def generer_distributivite(niveau, sac=None):
    """Un exercice de 4 questions de la partie Distributivité simple."""
    if niveau in GABARITS_CALCUL_DISTRIBUTIVITE:
        consigne = CONSIGNES_DISTRIBUTIVITE.get(niveau, CONSIGNE_DISTRIBUTIVITE)
        return _exercice_calcul(niveau, GABARITS_CALCUL_DISTRIBUTIVITE[niveau],
                                consigne, f"N{niveau}-DIS", sac)
    if niveau == 6:
        return _exercice_probleme(GABARITS_PROBLEMES_DISTRIBUTIVITE)
    raise ValueError(f"Niveau hors N1-N6 : {niveau}")


# Parties déjà passées au nouveau format (les autres viendront lot par lot).
GENERATEURS_PAR_PARTIE = {
    PARTIE_PRIORITES: generer_priorites,
    PARTIE_DECIMAUX: generer_decimaux,
    PARTIE_DIVISION_DECIMAL: generer_division_decimal,
    PARTIE_DIVISION_EUCLIDIENNE: generer_division_euclidienne,
    PARTIE_DISTRIBUTIVITE: generer_distributivite,
}


# Questions à trou (décision d'Amor du 17/12/2026) : une par exercice de calcul
# en N3 (programme de calcul de 3 étapes). Voir banque_trous.py.
CONSIGNES_AVEC_TROU = {
    PARTIE_PRIORITES: "Calcule en respectant les priorités opératoires, ou réponds :",
    PARTIE_DECIMAUX: "Calcule, ou réponds :",
    PARTIE_DIVISION_DECIMAL: "Calcule, ou réponds :",
    PARTIE_DISTRIBUTIVITE: "Calcule astucieusement, ou complète :",
}


def _generer_n3_avec_trou(partie, sac=None):
    import banque_trous
    trous = banque_trous.trous_par_partie(3, sac)
    if partie not in trous:
        return None
    dictionnaires = {
        PARTIE_PRIORITES: GABARITS_CALCUL_PRIORITES,
        PARTIE_DECIMAUX: GABARITS_CALCUL_DECIMAUX,
        PARTIE_DIVISION_DECIMAL: GABARITS_CALCUL_DIVISION_DECIMAL,
        PARTIE_DISTRIBUTIVITE: GABARITS_CALCUL_DISTRIBUTIVITE,
    }
    codes = {PARTIE_PRIORITES: "PRI", PARTIE_DECIMAUX: "DEC",
             PARTIE_DIVISION_DECIMAL: "DIV", PARTIE_DISTRIBUTIVITE: "DIS"}
    return _exercice_calcul(3, dictionnaires[partie][3], CONSIGNES_AVEC_TROU[partie],
                            f"N3-{codes[partie]}", sac, trou=trous[partie])


def generer(partie, niveau, sac=None):
    """Exercice au format du référentiel, ou None si la partie n'est pas encore migrée.

    N1 (décisions d'Amor du 7/12/2026) : un exercice = une compétence, voir
    banque_n1_competences.py ; pas de Distributivité en N1 (None).
    N2 (décision d'Amor du 16/12/2026) : idem, voir banque_n2_competences.py.
    `sac` : sac de tirage de l'élève ; de N1 à N5, les modèles sortent alors à
    tour de rôle (test d'Amor du 16/12/2026, voir piocher).
    """
    if niveau == 1:
        import banque_n1_competences
        return banque_n1_competences.generer_partie(partie, sac=sac)
    if niveau == 2:
        # N2 (décision d'Amor du 16/12/2026) : une compétence par exercice,
        # comme en N1, avec plus de difficulté. Voir banque_n2_competences.py.
        import banque_n2_competences
        return banque_n2_competences.generer_partie(partie, sac=sac)
    if niveau == 4:
        # Lot N4 (plan validé par Amor le 17/12/2026) : voir banque_n4.py.
        import banque_n4
        return banque_n4.generer_partie(partie, sac)
    if niveau == 5:
        # Lot N5 (plan validé par Amor le 18/12/2026) : voir banque_n5.py.
        import banque_n5
        return banque_n5.generer_partie(partie, sac)
    if niveau == 3:
        exercice = _generer_n3_avec_trou(partie, sac)
        if exercice is not None:
            return exercice
    generateur = GENERATEURS_PAR_PARTIE.get(partie)
    return generateur(niveau, sac) if generateur else None


# ---------------------------------------------------------------------------
# Enrichissement N1-N6 (5 décembre 2026) : les 47 modèles de
# banque_n1_n6_enrichissement.py rejoignent les dictionnaires ci-dessus
# (25 modèles par niveau). Le branchement se fait une seule fois, quel que soit
# le module importé en premier : le module d'enrichissement appelle cette
# fonction à la fin de son chargement.
# ---------------------------------------------------------------------------

def _brancher_enrichissement(module):
    calculs = {
        "PRI": GABARITS_CALCUL_PRIORITES, "DEC": GABARITS_CALCUL_DECIMAUX,
        "DIV": GABARITS_CALCUL_DIVISION_DECIMAL, "EUC": GABARITS_CALCUL_EUCLIDIENNE,
        "DIS": GABARITS_CALCUL_DISTRIBUTIVITE,
    }
    problemes = {
        "PRI": GABARITS_PROBLEMES_PRIORITES, "DEC": GABARITS_PROBLEMES_DECIMAUX,
        "DIV": GABARITS_PROBLEMES_DIVISION_DECIMAL,
    }
    for partie, niveaux in module.NOUVEAUX_CALCULS.items():
        for niveau, gabarits in niveaux.items():
            calculs[partie][niveau].update(gabarits)
    for partie, gabarits in module.NOUVEAUX_PROBLEMES.items():
        problemes[partie].update(gabarits)
    _reclasser_n2_n3()


def _reclasser_n2_n3():
    """Objectifs N1-N5 validés par Amor le 16/12/2026 (écarts E3 et E4) :
    - « a + b × c − d » a 3 opérations : il passe de N2 à N3 (N3-PRI-G6) ;
    - le chiffre manquant pour 3 ou 9 refait le N1 avec un chiffre de plus :
      il quitte le N3 et devient la compétence N2-DVB (banque_n2_competences).
    Le N2 n'est plus tiré dans ces dictionnaires (voir generer)."""
    GABARITS_CALCUL_PRIORITES[3]["N3-PRI-G6"] = GABARITS_CALCUL_PRIORITES[2].pop("N2-PRI-G5")
    # Lot N3 (plan validé par Amor le 17/12/2026) : la partie Division
    # euclidienne du N3 est remplacée (deux règles à la fois, multiples de 26
    # à 50) ; voir banque_n3_euclidienne.py.
    import banque_n3_euclidienne
    GABARITS_CALCUL_EUCLIDIENNE[3].clear()
    GABARITS_CALCUL_EUCLIDIENNE[3].update(banque_n3_euclidienne.GABARITS_N3)


import banque_n1_n6_enrichissement  # noqa: E402,F401  (branche les nouveaux modèles)
