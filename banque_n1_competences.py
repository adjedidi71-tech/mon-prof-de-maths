"""MathiCap - niveau N1 du chapitre 1 par compétence (décisions d'Amor du 7/12/2026).

Règles du N1 :
- un exercice = UNE compétence (4 questions de la même compétence), pour
  pouvoir suivre la maîtrise de chaque opération et donner des conseils ;
- chaque question porte une étiquette de compétence (`competence` dans chaque
  champ, `mathicap_competence` dans l'exercice) ;
- au plus 2 opérations par question, du même type (4,5 + 3,2 + 1,1) ;
  exception : Priorités, 2 opérations différentes au plus (7 + 2 × 5), jamais 3 ;
- petits nombres : entiers < 100, décimaux à 1 chiffre après la virgule
  (un quotient peut avoir 2 chiffres après la virgule, jamais plus) ;
- pas de Distributivité en N1 (elle commence en N2) ;
- chaque correction rappelle brièvement la méthode.

Les anciens gabarits N1 de banque_n1_n6.py ne sont plus tirés en N1 ; leur
place (N2 ou retrait) sera décidée avec la revue du N2.
"""
import random

import banque_n1_n6 as b
from banque_n1_n6 import MOINS, _c, _dixiemes, _division, _fr, _t

PARTIE_DECIMAUX = b.PARTIE_DECIMAUX
PARTIE_DIVISION_DECIMAL = b.PARTIE_DIVISION_DECIMAL
PARTIE_EUCLIDIENNE = b.PARTIE_DIVISION_EUCLIDIENNE
PARTIE_PRIORITES = b.PARTIE_PRIORITES


def _petit_decimal():
    """Décimal de 1,1 à 9,9 (1 chiffre après la virgule), en centièmes."""
    return _dixiemes(11, 99)


def _moyen_decimal():
    """Décimal de 1,1 à 49,9, en centièmes."""
    return _dixiemes(11, 499)


# ---------------------------------------------------------------------------
# 1. Addition de décimaux
# ---------------------------------------------------------------------------
_RAPPEL_VIRGULES = "On aligne les virgules"


def add_g1(rang):
    """a + b"""
    a, b2 = _moyen_decimal(), _moyen_decimal()
    expr = f"{_t(a)} + {_t(b2)}"
    return expr, _c(a + b2), f"{_RAPPEL_VIRGULES} : {expr} = {_t(a + b2)}."


def add_g2(rang):
    """entier + décimal"""
    n = random.randint(5, 60) * 100
    d = _moyen_decimal()
    expr = f"{_t(n)} + {_t(d)}"
    return expr, _c(n + d), (f"On écrit {_t(n)} = {_t(n)},0, puis on aligne les virgules : "
                              f"{_t(n)},0 + {_t(d)} = {_t(n + d)}.")


def add_g3(rang):
    """a + b + c (2 additions)"""
    a, b2, c = _petit_decimal(), _petit_decimal(), _petit_decimal()
    expr = f"{_t(a)} + {_t(b2)} + {_t(c)}"
    return expr, _c(a + b2 + c), (f"{_RAPPEL_VIRGULES}, et on calcule de gauche à droite : "
                                  f"{expr} = {_t(a + b2)} + {_t(c)} = {_t(a + b2 + c)}.")


# ---------------------------------------------------------------------------
# 2. Soustraction de décimaux (résultat toujours positif)
# ---------------------------------------------------------------------------

def sou_g1(rang):
    """a − b, a > b"""
    while True:
        a, b2 = _moyen_decimal(), _moyen_decimal()
        if a != b2:
            break
    a, b2 = max(a, b2), min(a, b2)
    expr = f"{_t(a)} {MOINS} {_t(b2)}"
    return expr, _c(a - b2), f"{_RAPPEL_VIRGULES} : {expr} = {_t(a - b2)}."


def sou_g2(rang):
    """entier − décimal"""
    d = _moyen_decimal()
    n = (d // 100 + random.randint(1, 20)) * 100
    expr = f"{_t(n)} {MOINS} {_t(d)}"
    return expr, _c(n - d), (f"On écrit {_t(n)} = {_t(n)},0, puis on aligne les virgules : "
                              f"{_t(n)},0 {MOINS} {_t(d)} = {_t(n - d)}.")


def sou_g3(rang):
    """a − b − c (2 soustractions), résultat positif"""
    while True:
        b2, c = _petit_decimal(), _petit_decimal()
        a = _dixiemes(111, 499)
        if a - b2 - c > 0:
            break
    expr = f"{_t(a)} {MOINS} {_t(b2)} {MOINS} {_t(c)}"
    return expr, _c(a - b2 - c), (f"{_RAPPEL_VIRGULES}, et on calcule de gauche à droite : "
                                  f"{expr} = {_t(a - b2)} {MOINS} {_t(c)} = {_t(a - b2 - c)}.")


# ---------------------------------------------------------------------------
# 3. Multiplication de décimaux
# ---------------------------------------------------------------------------

def _avec_un_chiffre(centiemes):
    """Écriture à 1 chiffre après la virgule : « 10,0 = 10 » si le nombre est entier,
    pour que l'élève voie où va la virgule (test d'Amor du 16/12/2026)."""
    if centiemes % 100 == 0:
        return f"{_t(centiemes)},0 = {_t(centiemes)}"
    return _t(centiemes)


def _explication_produit(expr, sans_virgule, resultat):
    return (f"On calcule sans la virgule : {sans_virgule}. Il y a 1 chiffre après "
            f"la virgule dans les facteurs, donc 1 dans le résultat : {expr} = {_avec_un_chiffre(resultat)}.")


def mul_g1(rang):
    """décimal × entier à 1 chiffre"""
    d = _petit_decimal()
    k = random.randint(2, 9)
    expr = f"{_t(d)} × {k}"
    sans = f"{d // 10} × {k} = {d // 10 * k}"
    return expr, _c(d * k), _explication_produit(expr, sans, d * k)


def mul_g2(rang):
    """entier à 2 chiffres × 0,k"""
    n = random.randint(11, 60)
    k = random.randint(2, 9)
    expr = f"{n} × 0,{k}"
    sans = f"{n} × {k} = {n * k}"
    return expr, _c(n * k * 10), _explication_produit(expr, sans, n * k * 10)


def mul_g3(rang):
    """décimal × entier × entier (2 multiplications)"""
    d = _petit_decimal()
    k1, k2 = random.randint(2, 5), random.randint(2, 5)
    expr = f"{_t(d)} × {k1} × {k2}"
    p1 = d * k1
    return expr, _c(p1 * k2), (f"On calcule de gauche à droite, en plaçant la virgule à chaque étape : "
                               f"{expr} = {_t(p1)} × {k2} = {_t(p1 * k2)}.")


# ---------------------------------------------------------------------------
# 4. Multiplier ou diviser par 10, 100 ou 1 000
# ---------------------------------------------------------------------------
_RANGS = {10: "1 rang", 100: "2 rangs", 1000: "3 rangs"}


def _p(k):
    return _fr(k)


def _regle_p10(k, multiplier, zeros):
    """Une seule formulation pour × et ÷ par 10, 100, 1 000, que le nombre soit
    entier ou décimal (test d'Amor du 16/12/2026) : les chiffres changent de
    rang, comme dans l'encadré du cours. `zeros` : il faut compléter des rangs
    vides (32,5 × 1 000 = 32 500 ; 7 ÷ 100 = 0,07)."""
    if multiplier:
        texte = f"Multiplier par {_p(k)} : chaque chiffre se décale de {_RANGS[k]} vers la gauche."
    else:
        texte = f"Diviser par {_p(k)} : chaque chiffre se décale de {_RANGS[k]} vers la droite."
    if zeros:
        texte += " On complète les rangs vides par des zéros."
    return texte


def p10_g1(rang):
    """entier × 10, 100 ou 1 000"""
    n = random.randint(2, 99)
    k = random.choice((10, 100, 1000))
    expr = f"{n} × {_p(k)}"
    return expr, n * k, f"{_regle_p10(k, True, True)} {expr} = {_fr(n * k)}."


def p10_g2(rang):
    """décimal × 10, 100 ou 1 000 (décimal à 1 chiffre après la virgule)"""
    d = _moyen_decimal()
    k = random.choice((10, 100, 1000))
    expr = f"{_t(d)} × {_p(k)}"
    return expr, _c(d * k), f"{_regle_p10(k, True, k > 10)} {expr} = {_t(d * k)}."


def p10_g3(rang):
    """entier ÷ 10 ou 100 (résultat décimal, au plus 2 chiffres après la virgule)"""
    k = random.choice((10, 100))
    while True:
        n = random.randint(3, 99)
        if n % 10:
            break
    expr = f"{n} ÷ {_p(k)}"
    return expr, _c(n * 100 // k), f"{_regle_p10(k, False, n < k)} {expr} = {_t(n * 100 // k)}."


def p10_g4(rang):
    """décimal ÷ 10 (résultat à 2 chiffres après la virgule)"""
    d = _moyen_decimal()
    expr = f"{_t(d)} ÷ 10"
    return expr, _c(d // 10), f"{_regle_p10(10, False, d < 1000)} {expr} = {_t(d // 10)}."


# ---------------------------------------------------------------------------
# 5. Division avec des décimaux (décimal ÷ entier, et rendre le diviseur
#    entier) : une seule compétence (décision d'Amor du 7/12/2026).
# ---------------------------------------------------------------------------

def _explication_quotient(dividende, k, q):
    """dividende et q en centièmes, 1 chiffre après la virgule au plus ; k entier.
    Même méthode que pour le produit : on divise sans la virgule, puis on remet
    au quotient autant de chiffres après la virgule que dans le dividende
    (test d'Amor du 16/12/2026)."""
    debut = ""
    ecrit = _t(dividende)
    if dividende % 100 == 0:
        ecrit = f"{_t(dividende)},0"
        debut = f"On écrit {_t(dividende)} = {ecrit}. "
    return (f"{debut}On divise sans la virgule : {_fr(dividende // 10)} ÷ {k} = {_fr(q // 10)}. "
            f"Il y a 1 chiffre après la virgule dans {ecrit}, donc 1 dans le quotient : "
            f"{ecrit} ÷ {k} = {_t(q)}. Vérification : {k} × {_t(q)} = {_t(dividende)}.")


def div_g1(rang):
    """décimal ÷ entier à 1 chiffre, quotient à 1 chiffre après la virgule"""
    q = _dixiemes(11, 99)
    k = random.randint(2, 9)
    d = q * k
    expr = f"{_t(d)} ÷ {k}"
    return expr, _c(q), _explication_quotient(d, k, q)


def div_g2(rang):
    """entier ÷ 2 ou ÷ 5, quotient décimal"""
    k = random.choice((2, 5))
    while True:
        n = random.randint(3, 49)
        if n % k:
            break
    q = n * 100 // k
    expr = f"{n} ÷ {k}"
    return expr, _c(q), _explication_quotient(n * 100, k, q)


def div_g3(rang):
    """entier ÷ 0,1 ou ÷ 0,5"""
    n = random.randint(2, 40)
    if random.random() < 0.5:
        expr, q = f"{n} ÷ 0,1", 10 * n
        detail = f"{n * 10} ÷ 1 = {_fr(q)}"
    else:
        expr, q = f"{n} ÷ 0,5", 2 * n
        detail = f"{n * 10} ÷ 5 = {_fr(q)}"
    return expr, q, (f"On rend le diviseur entier : on multiplie les deux nombres par 10. "
                     f"{expr} = {detail}.")


def div_g4(rang):
    """décimal ÷ 0,k, quotient entier tiré des tables"""
    k = random.randint(2, 9)
    q = random.randint(2, 9)
    d = k * q * 10  # en centièmes : (k × q) dixièmes
    expr = f"{_t(d)} ÷ 0,{k}"
    return expr, q, (f"On rend le diviseur entier : on multiplie les deux nombres par 10. "
                     f"{expr} = {k * q} ÷ {k} = {q}.")


# ---------------------------------------------------------------------------
# 6. Division euclidienne (nombre < 100, diviseur de 2 à 9, reste jamais nul)
# ---------------------------------------------------------------------------

def euc_g1(rang):
    """diviseur de 2 à 5"""
    d = random.randint(2, 5)
    q = random.randint(3, (99 - d) // d)
    return _division(d * q + random.randint(1, d - 1), d)


def euc_g2(rang):
    """diviseur de 6 à 9"""
    d = random.randint(6, 9)
    while True:
        n = d * random.randint(2, 99 // d) + random.randint(1, d - 1)
        if n < 100:
            return _division(n, d)


def euc_g3(rang):
    """nombre à 2 chiffres par 10"""
    while True:
        n = random.randint(11, 99)
        if n % 10:
            return _division(n, 10)


# ---------------------------------------------------------------------------
# 7. Divisibilité par 2, 3, 4, 5, 9 et 10 : chiffre manquant ou nombre de
#    nombres divisibles (réponse numérique, jamais 0, une seule bonne réponse).
# ---------------------------------------------------------------------------

def _critere(k):
    return {
        2: "un nombre est divisible par 2 si son chiffre des unités est 0, 2, 4, 6 ou 8",
        10: "un nombre est divisible par 10 si son chiffre des unités est 0",
        3: "un nombre est divisible par 3 si la somme de ses chiffres est divisible par 3",
        4: "un nombre est divisible par 4 si le nombre formé par ses deux derniers chiffres est divisible par 4",
        5: "un nombre est divisible par 5 si son chiffre des unités est 0 ou 5",
        9: "un nombre est divisible par 9 si la somme de ses chiffres est divisible par 9",
    }[k]


def _chiffre_unites(k, sens):
    """Nombre à 2 chiffres « D… » : chiffre des unités le plus petit / grand."""
    while True:
        dizaine = random.randint(1, 9)
        chiffres = [u for u in range(10) if (10 * dizaine + u) % k == 0]
        reponse = min(chiffres) if sens == "petit" else max(chiffres)
        if reponse:
            return dizaine, reponse


def dvb_g1(rang):
    """plus grand chiffre pour 3 ou 4"""
    k = random.choice((3, 4))
    dizaine, u = _chiffre_unites(k, "grand")
    n = 10 * dizaine + u
    detail = (f"{dizaine} + {u} = {dizaine + u}, divisible par 3" if k == 3
              else f"{n} = 4 × {n // 4}")
    expr = f"Le plus grand chiffre à écrire à la place de … pour que {dizaine}… soit divisible par {k}"
    return expr, u, (f"Rappel : {_critere(k)}. On essaie 9, 8, 7… Le premier qui convient est {u} : "
                     f"{detail}. Réponse : {u}.")


def dvb_g2(rang):
    """plus petit chiffre pour 3 ou 4"""
    k = random.choice((3, 4))
    dizaine, u = _chiffre_unites(k, "petit")
    n = 10 * dizaine + u
    detail = (f"{dizaine} + {u} = {dizaine + u}, divisible par 3" if k == 3
              else f"{n} = 4 × {n // 4}")
    expr = f"Le plus petit chiffre à écrire à la place de … pour que {dizaine}… soit divisible par {k}"
    return expr, u, (f"Rappel : {_critere(k)}. On essaie 0, 1, 2… Le premier qui convient est {u} : "
                     f"{detail}. Réponse : {u}.")


def dvb_g4(rang):
    """combien de nombres d'une liste sont divisibles par 2, 5 ou 10"""
    k = random.choice((2, 5, 10))
    while True:
        liste = random.sample(range(11, 100), 4)
        bons = [n for n in liste if n % k == 0]
        if 1 <= len(bons) <= 3:
            break
    expr = f"Combien de ces nombres sont divisibles par {k} : {', '.join(map(str, liste))}"
    noms = " et ".join(map(str, bons))
    verbe = "est" if len(bons) == 1 else "sont"
    return expr, len(bons), (f"Rappel : {_critere(k)}. Seul{'s' if len(bons) > 1 else ''} "
                             f"{noms} {verbe} divisible{'s' if len(bons) > 1 else ''} par {k}. "
                             f"Réponse : {len(bons)}.")


def dvb_g3(rang):
    """chiffre des dizaines pour 9 (une seule possibilité)"""
    u = random.randint(1, 8)
    dizaine = 9 - u
    expr = f"Le chiffre à écrire à la place de … pour que …{u} soit divisible par 9"
    return expr, dizaine, (f"Rappel : {_critere(9)}. Il faut … + {u} = 9, donc … = {dizaine} : "
                           f"{10 * dizaine + u} = 9 × {(10 * dizaine + u) // 9}. Réponse : {dizaine}.")


# ---------------------------------------------------------------------------
# 8. Multiples
# ---------------------------------------------------------------------------

def _non_multiple(minimum, maximum, k):
    while True:
        n = random.randint(minimum, maximum)
        if n % k:
            return n


def _rappel_multiples(k):
    """Rappel du cours en tête de correction (souhait d'Amor du 23/12/2026,
    comme pour la divisibilité)."""
    return (f"Rappel : les multiples de {k} sont les nombres de la table de {k} "
            f"({k}, {2 * k}, {3 * k}…).")


def mlt_g1(rang):
    """plus petit multiple de k plus grand que n"""
    k = random.randint(2, 9)
    n = _non_multiple(11, 90, k)
    m = (n // k + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {n}"
    return expr, m, (f"{_rappel_multiples(k)} {k} × {m // k - 1} = {m - k}, trop petit ; "
                     f"{k} × {m // k} = {m}. "
                     f"C'est le premier multiple de {k} après {n}. Réponse : {m}.")


def mlt_g2(rang):
    """plus grand multiple de k plus petit que n"""
    k = random.randint(3, 9)
    n = _non_multiple(20, 99, k)
    m = (n // k) * k
    expr = f"Le plus grand multiple de {k} plus petit que {n}"
    return expr, m, (f"{_rappel_multiples(k)} {k} × {m // k} = {m} et "
                     f"{k} × {m // k + 1} = {m + k}, trop grand. "
                     f"C'est le dernier multiple de {k} avant {n}. Réponse : {m}.")


def mlt_g3(rang):
    """plus petit ou plus grand multiple de k à deux chiffres"""
    k = random.randint(3, 9)
    if random.random() < 0.5:
        m = (10 // k + 1) * k if 10 % k else 10
        expr = f"Le plus petit multiple de {k} qui a deux chiffres"
        return expr, m, (f"{_rappel_multiples(k)} {k} × {m // k - 1} = {m - k} n'a "
                         f"qu'un chiffre ; {k} × {m // k} = {m}. C'est le premier "
                         f"multiple de {k} à deux chiffres. Réponse : {m}.")
    m = (99 // k) * k
    expr = f"Le plus grand multiple de {k} qui a deux chiffres"
    return expr, m, (f"{_rappel_multiples(k)} {k} × {m // k} = {m} et "
                     f"{k} × {m // k + 1} = {m + k}, qui a trois chiffres. C'est le "
                     f"dernier multiple de {k} à deux chiffres. Réponse : {m}.")


# ---------------------------------------------------------------------------
# 9. Diviseurs
# ---------------------------------------------------------------------------

def _essai(n, p):
    """Un essai de division de n par le nombre premier p, avec la règle du cours
    (test d'Amor du 17/12/2026) : « 207 : chiffre des unités 7, impair, donc pas
    divisible par 2 » ; « 2 + 0 + 7 = 9, donc 207 est divisible par 3 »."""
    chiffres = [int(c) for c in str(n)]
    unite = chiffres[-1]
    ok = n % p == 0
    if p == 2:
        return (f"chiffre des unités {unite}, pair, donc {n} est divisible par 2" if ok else
                f"chiffre des unités {unite}, impair, donc {n} n'est pas divisible par 2")
    if p == 3:
        somme = sum(chiffres)
        calcul = f"{' + '.join(map(str, chiffres))} = {somme}"
        return (f"{calcul}, divisible par 3, donc {n} est divisible par 3" if ok else
                f"{calcul}, pas divisible par 3, donc {n} n'est pas divisible par 3")
    if p == 5:
        return (f"chiffre des unités {unite}, donc {n} est divisible par 5" if ok else
                f"chiffre des unités {unite} (ni 0 ni 5), donc {n} n'est pas divisible par 5")
    q, r = divmod(n, p)
    return (f"{n} = {p} × {q}, donc {n} est divisible par {p}" if ok else
            f"{n} = {p} × {q} + {r}, donc {n} n'est pas divisible par {p}")


def essais_diviseurs(n):
    """Essais par 2, 3, 5, 7… jusqu'au premier diviseur trouvé (on s'arrête là)."""
    lignes = []
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31):
        lignes.append(_essai(n, p))
        if n % p == 0:
            return p, " ; ".join(lignes)
    raise ValueError(n)


def _plus_petit_diviseur(n):
    return next(d for d in range(2, n + 1) if n % d == 0)


def dvs_g1(rang):
    """compléter n = k × …"""
    k = random.randint(3, 9)
    q = random.randint(3, 99 // k)
    n = k * q
    expr = f"Complète : {n} = {k} × …"
    return expr, q, (f"On cherche dans la table de {k} : {k} × {q} = {n}. "
                     f"{k} et {q} sont des diviseurs de {n}. Réponse : {q}.")


def dvs_g2(rang):
    """plus grand diviseur de n autre que n"""
    while True:
        n = random.randint(12, 99)
        p = _plus_petit_diviseur(n)
        if p < n and n // p > 3:
            break
    _p_, essais = essais_diviseurs(n)
    expr = f"Le plus grand diviseur de {n} autre que {n}"
    return expr, n // p, (f"On cherche le plus petit diviseur de {n} autre que 1 : {essais}. "
                          f"Alors {n} = {p} × {n // p} : le plus grand diviseur de {n} "
                          f"autre que {n} est {n} ÷ {p} = {n // p}. Réponse : {n // p}.")


def dvs_g3(rang):
    """plus petit diviseur de n plus grand que 1 (n impair, non premier)"""
    while True:
        n = random.randint(15, 99)
        p = _plus_petit_diviseur(n)
        if n % 2 and p < n:
            break
    _p_, essais = essais_diviseurs(n)
    expr = f"Le plus petit diviseur de {n} plus grand que 1"
    return expr, p, (f"On essaie 2, 3, 5, 7… dans l'ordre et on s'arrête au premier diviseur : "
                     f"{essais}. Réponse : {p}.")


# ---------------------------------------------------------------------------
# 10. Priorités : × ou ÷ avant + ou − (exception : 2 opérations différentes)
# ---------------------------------------------------------------------------

def _priorite(expr, etape, resultat, operation="la multiplication"):
    return f"On calcule d'abord {operation} : {expr} = {etape} = {resultat}."


def pri_g1(rang):
    """a + b × c"""
    a, b2, c = random.randint(2, 30), random.randint(2, 9), random.randint(2, 9)
    expr = f"{a} + {b2} × {c}"
    return expr, a + b2 * c, _priorite(expr, f"{a} + {b2 * c}", a + b2 * c)


def pri_g2(rang):
    """a − b × c, a > b × c"""
    b2, c = random.randint(2, 9), random.randint(2, 9)
    a = b2 * c + random.randint(1, min(30, 99 - b2 * c))
    expr = f"{a} {MOINS} {b2} × {c}"
    return expr, a - b2 * c, _priorite(expr, f"{a} {MOINS} {b2 * c}", a - b2 * c)


def pri_g3(rang):
    """a × b + c ou a × b − c"""
    a, b2 = random.randint(2, 9), random.randint(2, 9)
    if random.random() < 0.5:
        c = random.randint(2, 30)
        expr = f"{a} × {b2} + {c}"
        return expr, a * b2 + c, _priorite(expr, f"{a * b2} + {c}", a * b2 + c)
    c = random.randint(1, a * b2 - 1)
    expr = f"{a} × {b2} {MOINS} {c}"
    return expr, a * b2 - c, _priorite(expr, f"{a * b2} {MOINS} {c}", a * b2 - c)


def pri_g4(rang):
    """a + b ÷ c ou a ÷ b + c, division exacte"""
    d, q = random.randint(2, 9), random.randint(2, 9)
    c = random.randint(2, 30)
    if random.random() < 0.5:
        expr = f"{c} + {d * q} ÷ {d}"
        etape = f"{c} + {q}"
    else:
        expr = f"{d * q} ÷ {d} + {c}"
        etape = f"{q} + {c}"
    return expr, q + c, _priorite(expr, etape, q + c, "la division")


# ---------------------------------------------------------------------------
# Registre des compétences N1
# ---------------------------------------------------------------------------
CONSIGNE_CALCUL = "Calcule :"

COMPETENCES_N1 = {
    "N1-ADD": {"libelle": "Addition de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N1-ADD-G1": add_g1, "N1-ADD-G2": add_g2, "N1-ADD-G3": add_g3}},
    "N1-SOU": {"libelle": "Soustraction de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N1-SOU-G1": sou_g1, "N1-SOU-G2": sou_g2, "N1-SOU-G3": sou_g3}},
    "N1-MUL": {"libelle": "Multiplication de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N1-MUL-G1": mul_g1, "N1-MUL-G2": mul_g2, "N1-MUL-G3": mul_g3}},
    "N1-P10": {"libelle": "Multiplier ou diviser par 10, 100, 1 000", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N1-P10-G1": p10_g1, "N1-P10-G2": p10_g2,
                            "N1-P10-G3": p10_g3, "N1-P10-G4": p10_g4}},
    "N1-DIV": {"libelle": "Division avec des décimaux", "partie": PARTIE_DIVISION_DECIMAL,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N1-DIV-G1": div_g1, "N1-DIV-G2": div_g2,
                            "N1-DIV-G3": div_g3, "N1-DIV-G4": div_g4}},
    "N1-EUC": {"libelle": "Division euclidienne", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Donne le quotient et le reste :",
               "gabarits": {"N1-EUC-G1": euc_g1, "N1-EUC-G2": euc_g2, "N1-EUC-G3": euc_g3}},
    "N1-DVB": {"libelle": "Divisibilité par 2, 3, 4, 5, 9 et 10", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Trouve le chiffre ou le nombre demandé :",
               "gabarits": {"N1-DVB-G1": dvb_g1, "N1-DVB-G2": dvb_g2,
                            "N1-DVB-G3": dvb_g3, "N1-DVB-G4": dvb_g4}},
    "N1-MLT": {"libelle": "Multiples", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Donne le nombre demandé :",
               "gabarits": {"N1-MLT-G1": mlt_g1, "N1-MLT-G2": mlt_g2, "N1-MLT-G3": mlt_g3}},
    "N1-DVS": {"libelle": "Diviseurs", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Donne le nombre demandé :",
               "gabarits": {"N1-DVS-G1": dvs_g1, "N1-DVS-G2": dvs_g2, "N1-DVS-G3": dvs_g3}},
    "N1-PRI": {"libelle": "Priorités : × et ÷ avant + et −", "partie": PARTIE_PRIORITES,
               "consigne": b.CONSIGNE_PRIORITES,
               "gabarits": {"N1-PRI-G1": pri_g1, "N1-PRI-G2": pri_g2,
                            "N1-PRI-G3": pri_g3, "N1-PRI-G4": pri_g4}},
}

PARTIES_N1 = (PARTIE_DECIMAUX, PARTIE_EUCLIDIENNE, PARTIE_DIVISION_DECIMAL, PARTIE_PRIORITES)


# Sac de tirage par défaut (tests, appels hors appli). L'appli passe le sien,
# gardé dans la session de l'élève (test d'Amor du 16/12/2026).
SAC_PAR_DEFAUT = {}


def competences_de(partie):
    return [code for code, c in COMPETENCES_N1.items() if c["partie"] == partie]


def generer_competence(code, sac=None):
    """Un exercice N1 de 4 questions, toutes de la compétence `code`.

    Les modèles de la compétence sont tirés en rotation (banque_n1_n6.piocher).
    """
    sac = SAC_PAR_DEFAUT if sac is None else sac
    competence = COMPETENCES_N1[code]
    # Une question à trou dans les exercices de calcul (Amor, 17/12/2026).
    import banque_trous
    trou = banque_trous.TROUS_N1.get(code)
    consigne = banque_trous.consigne_avec_trou(competence["consigne"]) if trou else competence["consigne"]
    exercice = b._exercice_calcul(1, competence["gabarits"], consigne, code, sac, trou=trou)
    for champ in exercice["champs_reponse"]:
        champ["competence"] = code
    exercice["mathicap_competence"] = code
    exercice["mathicap_partie"] = competence["partie"]
    return exercice


def generer_partie(partie, exclure=(), sac=None):
    """Exercice N1 d'une partie : une compétence de cette partie, en rotation."""
    sac = SAC_PAR_DEFAUT if sac is None else sac
    codes = competences_de(partie)
    if not codes:
        return None
    libres = [c for c in codes if c not in exclure] or codes
    return generer_competence(b.piocher(sac, f"N1 partie {partie}", libres, 1)[0], sac)


def generer_serie(nombre, sac=None, comptes=None, deja_vues=None):
    """Série N1 : `nombre` exercices de compétences toutes différentes.

    Les compétences sont tirées en rotation d'une série à l'autre : toutes
    sortent une fois avant qu'une même compétence revienne.
    """
    sac = SAC_PAR_DEFAUT if sac is None else sac
    if comptes is not None:  # historique de l'élève (21/12/2026)
        codes = b.piocher_equilibre(comptes, list(COMPETENCES_N1), nombre)
    else:
        codes = b.piocher(sac, "N1 competences", list(COMPETENCES_N1), nombre)
    if deja_vues is None:
        return [generer_competence(code, sac) for code in codes]
    # Pas de question déjà posée à l'élève (test d'Amor du 21/12/2026).
    return [b.sans_repetition(lambda c=code: generer_competence(c, sac), deja_vues)
            for code in codes]
