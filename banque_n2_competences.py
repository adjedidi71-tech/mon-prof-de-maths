"""MathiCap - niveau N2 du chapitre 1 par compétence (décision d'Amor du 16/12/2026).

Règles du N2 (document docs/referentiel/pedagogie/OBJECTIFS_N1_N5_CHAPITRE1.md) :
- comme en N1, un exercice = UNE compétence (4 questions de la même
  compétence), avec une étiquette `competence` par question, pour suivre la
  maîtrise de chaque opération ;
- « la même opération qu'en N1, avec plus de difficulté » : un piège par
  modèle (longueurs différentes, zéros, résultat entier ou plus petit que 1,
  décimal × décimal, diviseur décimal, nombres jusqu'à 1 000) ;
- au plus 2 opérations du même type par question ; Priorités : 2 opérations
  avec une parenthèse ou une division d'abord, jamais 3 ;
- 11 compétences : les 10 du N1 et la Distributivité (calcul astucieux) ;
- chaque correction rappelle la méthode, comme en N1.

Modèles repris : division euclidienne, priorités, distributivité et division
équivalente de l'ancien N2 ; divisibilité par 3 et par 9 de l'ancien N3
(trop proche du N1 pour rester en N3). Les autres anciens modèles N1 et N2
restent dans banque_n1_n6.py mais ne sont plus tirés.
"""
import random

import banque_n1_n6 as b
import banque_n1_n6_enrichissement as e
from banque_n1_competences import essais_diviseurs
from banque_n1_n6 import MOINS, _c, _division, _fr, _t

PARTIE_DECIMAUX = b.PARTIE_DECIMAUX
PARTIE_DIVISION_DECIMAL = b.PARTIE_DIVISION_DECIMAL
PARTIE_EUCLIDIENNE = b.PARTIE_DIVISION_EUCLIDIENNE
PARTIE_PRIORITES = b.PARTIE_PRIORITES
PARTIE_DISTRIBUTIVITE = b.PARTIE_DISTRIBUTIVITE


def _ecrit(n, decimales):
    """Entier n lu avec `decimales` chiffres après la virgule, zéros gardés :
    _ecrit(300, 2) = « 3,00 », _ecrit(765, 2) = « 7,65 »."""
    if not decimales:
        return _fr(n)
    entier, reste = divmod(n, 10 ** decimales)
    return f"{_fr(entier)},{reste:0{decimales}d}"


def _resultat(n, decimales):
    """« 7,65 », ou « 3,00 = 3 » quand des zéros deviennent inutiles."""
    ecrit = _ecrit(n, decimales)
    simple = _t(n * 10 ** (2 - decimales))
    return ecrit if ecrit == simple else f"{ecrit} = {simple}"


def _deux_decimales(minimum, maximum):
    """Un décimal à 2 chiffres après la virgule (le 2e non nul), en centièmes."""
    while True:
        c = random.randint(minimum, maximum)
        if c % 10:
            return c


def _une_decimale(minimum, maximum):
    """Un décimal à 1 chiffre après la virgule, jamais entier, en centièmes."""
    while True:
        d = random.randint(minimum, maximum)
        if d % 10:
            return d * 10


_ALIGNER = "On aligne les virgules"


# ---------------------------------------------------------------------------
# 1. Addition de décimaux : écritures de longueurs différentes
# ---------------------------------------------------------------------------

def add_g1(rang):
    """1 chiffre après la virgule + 2 chiffres après la virgule"""
    a = _une_decimale(11, 999)
    b2 = _deux_decimales(101, 9999)
    if random.random() < 0.5:
        expr = f"{_t(a)} + {_t(b2)}"
        complete = f"{_ecrit(a, 2)} + {_t(b2)}"
    else:
        expr = f"{_t(b2)} + {_t(a)}"
        complete = f"{_t(b2)} + {_ecrit(a, 2)}"
    return expr, _c(a + b2), (f"{_ALIGNER} et on complète par un zéro : {_t(a)} = {_ecrit(a, 2)}. "
                              f"{complete} = {_t(a + b2)}.")


def add_g2(rang):
    """deux décimaux dont la somme est un entier (piège : écrire 14 et non 14,00)"""
    total = random.randint(5, 99)
    while True:
        a = _deux_decimales(101, total * 100 - 101)
        b2 = total * 100 - a
        if b2 % 10 and b2 >= 101:
            break
    expr = f"{_t(a)} + {_t(b2)}"
    return expr, total, (f"{_ALIGNER} : {expr} = {_resultat(total * 100, 2)}. "
                         f"On n'écrit pas les zéros inutiles.")


def add_g3(rang):
    """entier à 3 chiffres + 2 décimaux de longueurs différentes (2 additions)"""
    n = random.randint(100, 899)
    b2 = _deux_decimales(101, 999)
    c = _une_decimale(1, 99)
    expr = f"{n} + {_t(b2)} + {_t(c)}"
    total = n * 100 + b2 + c
    return expr, _c(total), (f"{_ALIGNER} et on complète par des zéros : "
                             f"{_ecrit(n * 100, 2)} + {_t(b2)} + {_ecrit(c, 2)} = {_t(total)}.")


# ---------------------------------------------------------------------------
# 2. Soustraction de décimaux : zéros à écrire, résultat plus petit que 1
# ---------------------------------------------------------------------------

def sou_g1(rang):
    """entier − décimal à 2 chiffres après la virgule"""
    n = random.randint(5, 150)
    b2 = _deux_decimales(101, n * 100 - 101) if n > 2 else 101
    expr = f"{n} {MOINS} {_t(b2)}"
    return expr, _c(n * 100 - b2), (f"On écrit {n} = {_ecrit(n * 100, 2)}, puis on aligne les virgules : "
                                    f"{_ecrit(n * 100, 2)} {MOINS} {_t(b2)} = {_t(n * 100 - b2)}.")


def sou_g2(rang):
    """1 chiffre après la virgule − 2 chiffres après la virgule"""
    while True:
        a = _une_decimale(30, 999)
        b2 = _deux_decimales(101, 9999)
        if a - b2 >= 100:
            break
    expr = f"{_t(a)} {MOINS} {_t(b2)}"
    return expr, _c(a - b2), (f"On écrit {_t(a)} = {_ecrit(a, 2)}, puis on aligne les virgules : "
                              f"{_ecrit(a, 2)} {MOINS} {_t(b2)} = {_t(a - b2)}.")


def sou_g3(rang):
    """différence plus petite que 1 (piège : 0 au chiffre des unités)"""
    while True:
        a = _une_decimale(20, 500)
        d = _deux_decimales(11, 99)
        b2 = a - d
        if b2 % 10 and b2 >= 101:
            break
    expr = f"{_t(a)} {MOINS} {_t(b2)}"
    return expr, _c(d), (f"On écrit {_t(a)} = {_ecrit(a, 2)}, puis on aligne les virgules : "
                         f"{_ecrit(a, 2)} {MOINS} {_t(b2)} = {_t(d)}. Le résultat est plus petit "
                         f"que 1 : on écrit 0 au chiffre des unités.")


# ---------------------------------------------------------------------------
# 3. Multiplication de décimaux : décimal × décimal, zéros inutiles, × 0,k
# ---------------------------------------------------------------------------

def _produit(expr, f1, f2, produit, decimales, detail):
    return (f"On calcule sans la virgule : {_fr(f1)} × {_fr(f2)} = {_fr(produit)}. "
            f"{detail}, donc {decimales} dans le résultat : "
            f"{expr} = {_resultat(produit, decimales)}.")


def mul_g1(rang):
    """décimal × décimal (1 chiffre après la virgule chacun)"""
    a = _une_decimale(11, 99) // 10
    b2 = _une_decimale(11, 99) // 10
    expr = f"{_t(a * 10)} × {_t(b2 * 10)}"
    return expr, _c(a * b2), _produit(expr, a, b2, a * b2, 2,
                                      "Il y a 1 + 1 = 2 chiffres après la virgule dans les facteurs")


def mul_g2(rang):
    """décimal à 2 chiffres après la virgule × entier (des zéros deviennent inutiles)"""
    if random.random() < 0.5:
        # 1,25 × 8 = 10,00 = 10 : le piège des zéros inutiles.
        d = random.choice((5, 15, 25, 35, 45, 55, 65, 75, 85, 95)) + 100 * random.randint(0, 9)
        k = random.choice((2, 4, 6, 8))
    else:
        d = _deux_decimales(101, 999)
        k = random.randint(2, 9)
    expr = f"{_t(d)} × {k}"
    return expr, _c(d * k), _produit(expr, d, k, d * k, 2,
                                     f"Il y a 2 chiffres après la virgule dans {_t(d)}")


def mul_g3(rang):
    """décimal × 0,k : le résultat est plus petit que le nombre de départ"""
    d = _une_decimale(11, 999) // 10
    k = random.randint(2, 9)
    expr = f"{_t(d * 10)} × 0,{k}"
    return expr, _c(d * k), (_produit(expr, d, k, d * k, 2,
                                      "Il y a 1 + 1 = 2 chiffres après la virgule dans les facteurs")
                             + " Multiplier par un nombre plus petit que 1 donne un résultat plus petit.")


# ---------------------------------------------------------------------------
# 4. Multiplier ou diviser par 10, 100, 1 000 (et par 0,1 ou 0,01)
# ---------------------------------------------------------------------------
_RANGS = {10: "1 rang", 100: "2 rangs", 1000: "3 rangs"}
_ZEROS = " On complète les rangs vides par des zéros."


def _decale(k, gauche):
    return f"chaque chiffre se décale de {_RANGS[k]} vers la {'gauche' if gauche else 'droite'}."


def _zeros_utiles(resultat):
    return resultat.startswith("0") or (resultat.replace(" ", "").replace(" ", "")
                                        .replace(" ", "").endswith("0") and "," not in resultat)


def p10_g1(rang):
    """× 0,1 ou × 0,01 : c'est diviser par 10 ou par 100"""
    if random.random() < 0.5:
        d = _une_decimale(11, 999)
        expr, q, k, facteur = f"{_t(d)} × 0,1", d // 10, 10, "0,1"
    else:
        n = random.randint(11, 99)
        while n % 10 == 0:
            n = random.randint(11, 99)
        expr, q, k, facteur = f"{n} × 0,01", n, 100, "0,01"
    texte = f"Multiplier par {facteur}, c'est diviser par {k} : {_decale(k, False)}"
    if _zeros_utiles(_t(q)):
        texte += _ZEROS
    return expr, _c(q), f"{texte} {expr} = {_t(q)}."


def p10_g2(rang):
    """÷ 10 ou ÷ 100 avec un zéro à écrire juste après la virgule"""
    if random.random() < 0.5:
        d = random.randint(1, 9) * 10  # 0,1 à 0,9
        expr, q, k = f"{_t(d)} ÷ 10", d // 10, 10
    else:
        n = random.randint(1, 9)
        expr, q, k = f"{n} ÷ 100", n, 100
    return expr, _c(q), f"Diviser par {k} : {_decale(k, False)}{_ZEROS} {expr} = {_t(q)}."


def p10_g3(rang):
    """décimal à 2 chiffres après la virgule (avec un zéro) × 10, 100 ou 1 000"""
    while True:
        unites = random.choice((0, 0, random.randint(1, 9)))
        dixiemes = random.choice((0, random.randint(1, 9)))
        d = 100 * unites + 10 * dixiemes + random.randint(1, 9)
        if unites == 0 or dixiemes == 0:
            break
    k = random.choice((10, 100, 1000))
    expr = f"{_t(d)} × {_fr(k)}"
    resultat = _t(d * k)
    texte = f"Multiplier par {_fr(k)} : {_decale(k, True)}"
    if _zeros_utiles(resultat):
        texte += _ZEROS
    return expr, _c(d * k), f"{texte} {expr} = {resultat}."


def p10_g4(rang):
    """compléter : par combien a-t-on multiplié ou divisé ?"""
    k = random.choice((10, 100, 1000))
    if random.random() < 0.5:
        d = _une_decimale(11, 999)
        expr = f"{_t(d)} × … = {_t(d * k)}"
        texte = f"De {_t(d)} à {_t(d * k)}, chaque chiffre s'est décalé de {_RANGS[k]} vers la gauche : on a multiplié par {_fr(k)}."
    else:
        k = random.choice((10, 100))
        while True:
            n = random.randint(11, 999)
            if n % 10:
                break
        expr = f"{n} ÷ … = {_t(n * 100 // k)}"
        texte = f"De {n} à {_t(n * 100 // k)}, chaque chiffre s'est décalé de {_RANGS[k]} vers la droite : on a divisé par {_fr(k)}."
    return expr, k, f"{texte} Réponse : {_fr(k)}."


# ---------------------------------------------------------------------------
# 5. Division avec des décimaux : quotient à 2 décimales, diviseur décimal
# ---------------------------------------------------------------------------

def div_g1(rang):
    """décimal à 2 chiffres après la virgule ÷ entier"""
    while True:
        q = _deux_decimales(101, 999)
        k = random.randint(2, 9)
        d = q * k
        if d % 10:
            break
    expr = f"{_t(d)} ÷ {k}"
    return expr, _c(q), (f"On divise sans la virgule : {_fr(d)} ÷ {k} = {_fr(q)}. Il y a 2 chiffres "
                         f"après la virgule dans {_t(d)}, donc 2 dans le quotient : "
                         f"{expr} = {_t(q)}. Vérification : {k} × {_t(q)} = {_t(d)}.")


def div_g2(rang):
    """÷ 0,25 ou ÷ 0,05 : on multiplie les deux nombres par 100"""
    diviseur = random.choice((25, 5))
    q = random.randint(3, 20 if diviseur == 25 else 40)
    d = diviseur * q
    expr = f"{_t(d)} ÷ {_t(diviseur)}"
    return expr, q, (f"On rend le diviseur entier : on multiplie les deux nombres par 100. "
                     f"{expr} = {_fr(d)} ÷ {diviseur} = {q}.")


def div_g3(rang):
    """décimal à 2 chiffres après la virgule ÷ 0,k : quotient décimal"""
    while True:
        q = _une_decimale(11, 99) // 10  # quotient en dixièmes : 1,1 à 9,9
        k = random.randint(2, 9)
        if (q * k) % 10:
            break
    d = q * k  # dividende en centièmes
    expr = f"{_t(d)} ÷ 0,{k}"
    return expr, _c(q * 10), (f"On rend le diviseur entier : on multiplie les deux nombres par 10. "
                              f"{expr} = {_t(d * 10)} ÷ {k} = {_t(q * 10)}.")


def div_g5(rang):
    """entier ÷ 4, ÷ 20 ou ÷ 25 : quotient à 2 décimales"""
    k = random.choice((4, 20, 25))
    while True:
        n = random.randint(3, 99) if k == 4 else random.randint(21, 199)
        q = n * 100 // k
        if (n * 100) % k == 0 and q % 10:
            break
    ecrit = f"{n},00"
    return f"{n} ÷ {k}", _c(q), (f"On écrit {n} = {ecrit}. On divise sans la virgule : "
                                 f"{_fr(n * 100)} ÷ {k} = {_fr(q)}. Il y a 2 chiffres après la "
                                 f"virgule dans {ecrit}, donc 2 dans le quotient : "
                                 f"{ecrit} ÷ {k} = {_t(q)}. Vérification : {k} × {_t(q)} = {n}.")


# ---------------------------------------------------------------------------
# 6 bis. Division euclidienne : un zéro dans le quotient, dividende < 1 000
#        (l'ancien N2-EUC-G3 montait jusqu'à 4 chiffres, réservés au N4).
# ---------------------------------------------------------------------------

def euc_g3(rang):
    """un zéro dans le quotient (105, 40, 207…), dividende à 3 chiffres"""
    while True:
        d = random.randint(3, 9)
        if random.random() < 0.5:
            q = 100 * random.randint(1, 3) + random.randint(1, 9)  # 0 au chiffre des dizaines
        else:
            q = 10 * random.randint(2, 9)  # 0 au chiffre des unités
        r = random.randint(1, d - 1)
        n = d * q + r
        if 100 <= n < 1000:
            break
    expr, valeur, correction = _division(n, d)
    return expr, valeur, f"Attention au 0 dans le quotient. {correction}"


# ---------------------------------------------------------------------------
# 6. Divisibilité par 3 et par 9 dans un nombre à 3 chiffres
# ---------------------------------------------------------------------------

RAPPEL_3 = "Rappel : un nombre est divisible par 3 si la somme de ses chiffres est divisible par 3."
RAPPEL_9 = "Rappel : un nombre est divisible par 9 si la somme de ses chiffres est divisible par 9."


def _avec_rappel(question, rappel):
    """Rappel du critère en tête de la correction (accord d'Amor du 24/12)."""
    expr, valeur, correction = question
    return expr, valeur, f"{rappel} {correction}"


def dvb_g1(rang):
    """chiffre manquant pour 9 dans un nombre à 3 chiffres (ancien N3-EUC-G2)"""
    return _avec_rappel(b.euc_n3_g2(min(rang, 1)), RAPPEL_9)


def dvb_g2(rang):
    """plus petit chiffre manquant pour 3 dans un nombre à 3 chiffres (ancien N3-EUC-G4)"""
    return _avec_rappel(e.euc_n3_g4(min(rang, 1)), RAPPEL_3)


def dvb_g3(rang):
    """combien de nombres à 3 chiffres d'une liste sont divisibles par 3 ou par 9"""
    k = random.choice((3, 9))
    while True:
        liste = random.sample(range(102, 1000), 4)
        bons = [n for n in liste if n % k == 0]
        if 1 <= len(bons) <= 3:
            break
    expr = f"Combien de ces nombres sont divisibles par {k} : {', '.join(map(str, liste))}"
    sommes = " ; ".join(f"{n} : {' + '.join(str(n))} = {sum(map(int, str(n)))}" for n in liste)
    regle = ("un nombre est divisible par 3 si la somme de ses chiffres est divisible par 3" if k == 3
             else "un nombre est divisible par 9 si la somme de ses chiffres est divisible par 9")
    return expr, len(bons), (f"Rappel : {regle}. Sommes des chiffres : {sommes}. "
                             f"Réponse : {len(bons)}.")


# ---------------------------------------------------------------------------
# 7. Multiples de nombres à 2 chiffres, nombres jusqu'à 1 000
# ---------------------------------------------------------------------------
_GRANDS_DIVISEURS = (11, 12, 15, 20, 25)


def mlt_g1(rang):
    """plus petit multiple de 11, 12, 15, 20 ou 25 plus grand qu'un nombre à 3 chiffres"""
    k = random.choice(_GRANDS_DIVISEURS)
    while True:
        n = random.randint(100, 950)
        if n % k:
            break
    q, r = divmod(n, k)
    m = (q + 1) * k
    expr = f"Le plus petit multiple de {k} plus grand que {n}"
    return expr, m, (f"{n} = {k} × {q} + {r}, donc {n} n'est pas un multiple de {k}. "
                     f"Le multiple suivant est {k} × {q + 1} = {_fr(m)}. Réponse : {_fr(m)}.")


def mlt_g2(rang):
    """plus grand multiple de k plus petit que n (piège : n peut être lui-même un multiple)"""
    k = random.choice(_GRANDS_DIVISEURS)
    if random.random() < 0.5:
        n = k * random.randint(100 // k + 1, 999 // k)
        q = n // k
        m = n - k
        texte = (f"{n} = {k} × {q} est un multiple de {k}, mais il n'est pas plus petit que {n}. "
                 f"Le multiple précédent est {k} × {q - 1} = {m}.")
    else:
        while True:
            n = random.randint(120, 999)
            if n % k:
                break
        q, r = divmod(n, k)
        m = q * k
        texte = f"{n} = {k} × {q} + {r}, donc le plus grand multiple de {k} plus petit que {n} est {k} × {q} = {m}."
    expr = f"Le plus grand multiple de {k} plus petit que {n}"
    return expr, m, f"{texte} Réponse : {m}."


def mlt_g3(rang):
    """plus petit ou plus grand multiple de k à trois chiffres, par la division
    euclidienne de 100 ou de 999 (méthode proposée par Amor le 16/12/2026)"""
    k = random.randint(6, 25)
    if random.random() < 0.5:
        q, r = divmod(100, k)
        expr = f"Le plus petit multiple de {k} qui a trois chiffres"
        if r == 0:
            return expr, 100, (f"Le plus petit nombre à trois chiffres est 100. 100 = {k} × {q}, "
                               f"donc 100 est un multiple de {k}. Réponse : 100.")
        m = (q + 1) * k
        return expr, m, (f"Le plus petit nombre à trois chiffres est 100. 100 = {k} × {q} + {r}, "
                         f"donc 100 n'est pas un multiple de {k}. Le multiple suivant est "
                         f"{k} × {q + 1} = {m}. Réponse : {m}.")
    q, r = divmod(999, k)
    m = q * k
    expr = f"Le plus grand multiple de {k} qui a trois chiffres"
    if r == 0:
        return expr, 999, (f"Le plus grand nombre à trois chiffres est 999. 999 = {k} × {q}, "
                           f"donc 999 est un multiple de {k}. Réponse : 999.")
    return expr, m, (f"Le plus grand nombre à trois chiffres est 999. 999 = {k} × {q} + {r}, "
                     f"donc le plus grand multiple de {k} qui a trois chiffres est "
                     f"{k} × {q} = {m}. Réponse : {m}.")


# ---------------------------------------------------------------------------
# 8. Diviseurs d'un nombre à 3 chiffres
# ---------------------------------------------------------------------------
def _plus_petit_diviseur(n):
    return next(d for d in range(2, n + 1) if n % d == 0)


def dvs_g1(rang):
    """compléter n = k × …, avec k à 2 chiffres"""
    k = random.randint(11, 25)
    q = random.randint(5, 999 // k)
    n = k * q
    expr = f"Complète : {n} = {k} × …"
    return expr, q, (f"On cherche {n} ÷ {k} = {q}, car {k} × {q} = {n}. "
                     f"{k} et {q} sont des diviseurs de {n}. Réponse : {q}.")


def dvs_g2(rang):
    """plus grand diviseur d'un nombre à 3 chiffres autre que lui-même (piège : nombre impair)"""
    while True:
        n = random.randint(101, 999)
        p = _plus_petit_diviseur(n)
        if p < n and (p > 2 or random.random() < 0.3) and p <= 13:
            break
    _p_, essais = essais_diviseurs(n)
    expr = f"Le plus grand diviseur de {n} autre que {n}"
    return expr, n // p, (f"On cherche le plus petit diviseur de {n} autre que 1 : {essais}. "
                          f"Alors {n} = {p} × {n // p} : le plus grand diviseur de {n} "
                          f"autre que {n} est {n} ÷ {p} = {n // p}. Réponse : {n // p}.")


def dvs_g3(rang):
    """plus petit diviseur plus grand que 1 d'un nombre impair à 3 chiffres (non premier)"""
    while True:
        n = random.randint(101, 999)
        p = _plus_petit_diviseur(n)
        if n % 2 and p < n <= 999 and p <= 13 and (p >= 7 or random.random() < 0.4):
            break
    _p_, essais = essais_diviseurs(n)
    expr = f"Le plus petit diviseur de {n} plus grand que 1"
    return expr, p, (f"On essaie 2, 3, 5, 7… dans l'ordre et on s'arrête au premier diviseur : "
                     f"{essais}. Réponse : {p}.")


# ---------------------------------------------------------------------------
# 9. Priorités : une parenthèse, ou la division d'abord (2 opérations)
# ---------------------------------------------------------------------------

def _avec_methode(gabarit, methode):
    def modele(rang):
        expr, valeur, correction = gabarit(rang)
        return expr, valeur, f"On calcule d'abord {methode} : {correction}."
    modele.__doc__ = gabarit.__doc__
    modele.__name__ = gabarit.__name__
    return modele


_PRI_N2 = b.GABARITS_CALCUL_PRIORITES[2]
pri_g1 = _avec_methode(_PRI_N2["N2-PRI-G1"], "la parenthèse")
pri_g2 = _avec_methode(_PRI_N2["N2-PRI-G2"], "la parenthèse")
pri_g3 = _avec_methode(_PRI_N2["N2-PRI-G3"], "la division")
pri_g4 = _avec_methode(_PRI_N2["N2-PRI-G4"], "la division")


# ---------------------------------------------------------------------------
# Registre des compétences N2
# ---------------------------------------------------------------------------
CONSIGNE_CALCUL = "Calcule :"
CONSIGNE_COMPLETER = "Calcule, ou complète :"
_EUC = b.GABARITS_CALCUL_EUCLIDIENNE[2]
_DIS = b.GABARITS_CALCUL_DISTRIBUTIVITE[2]

COMPETENCES_N2 = {
    "N2-ADD": {"libelle": "Addition de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N2-ADD-G1": add_g1, "N2-ADD-G2": add_g2, "N2-ADD-G3": add_g3}},
    "N2-SOU": {"libelle": "Soustraction de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N2-SOU-G1": sou_g1, "N2-SOU-G2": sou_g2, "N2-SOU-G3": sou_g3}},
    "N2-MUL": {"libelle": "Multiplication de décimaux", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_CALCUL,
               "gabarits": {"N2-MUL-G1": mul_g1, "N2-MUL-G2": mul_g2, "N2-MUL-G3": mul_g3}},
    "N2-P10": {"libelle": "Multiplier ou diviser par 10, 100, 1 000", "partie": PARTIE_DECIMAUX,
               "consigne": CONSIGNE_COMPLETER,
               "gabarits": {"N2-P10-G1": p10_g1, "N2-P10-G2": p10_g2,
                            "N2-P10-G3": p10_g3, "N2-P10-G4": p10_g4}},
    "N2-DIV": {"libelle": "Division avec des décimaux", "partie": PARTIE_DIVISION_DECIMAL,
               "consigne": CONSIGNE_COMPLETER,
               "gabarits": {"N2-DIV-G1": div_g1, "N2-DIV-G2": div_g2, "N2-DIV-G3": div_g3,
                            "N2-DIV-G4": b.div_n2_g3, "N2-DIV-G5": div_g5}},
    "N2-EUC": {"libelle": "Division euclidienne", "partie": PARTIE_EUCLIDIENNE,
               "consigne": b.CONSIGNE_EUCLIDIENNE,
               "gabarits": {"N2-EUC-G1": _EUC["N2-EUC-G1"], "N2-EUC-G2": _EUC["N2-EUC-G2"],
                            "N2-EUC-G3": euc_g3, "N2-EUC-G4": _EUC["N2-EUC-G4"],
                            "N2-EUC-G5": _EUC["N2-EUC-G5"]}},
    "N2-DVB": {"libelle": "Divisibilité par 3 et par 9", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Trouve le chiffre ou le nombre demandé :",
               "gabarits": {"N2-DVB-G1": dvb_g1, "N2-DVB-G2": dvb_g2, "N2-DVB-G3": dvb_g3}},
    "N2-MLT": {"libelle": "Multiples", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Donne le nombre demandé :",
               "gabarits": {"N2-MLT-G1": mlt_g1, "N2-MLT-G2": mlt_g2, "N2-MLT-G3": mlt_g3}},
    "N2-DVS": {"libelle": "Diviseurs", "partie": PARTIE_EUCLIDIENNE,
               "consigne": "Donne le nombre demandé :",
               "gabarits": {"N2-DVS-G1": dvs_g1, "N2-DVS-G2": dvs_g2, "N2-DVS-G3": dvs_g3}},
    "N2-PRI": {"libelle": "Priorités : parenthèses et division", "partie": PARTIE_PRIORITES,
               "consigne": b.CONSIGNE_PRIORITES,
               "gabarits": {"N2-PRI-G1": pri_g1, "N2-PRI-G2": pri_g2,
                            "N2-PRI-G3": pri_g3, "N2-PRI-G4": pri_g4}},
    "N2-DIS": {"libelle": "Distributivité : calcul astucieux", "partie": PARTIE_DISTRIBUTIVITE,
               "consigne": b.CONSIGNE_DISTRIBUTIVITE,
               "gabarits": {ident: _DIS[ident] for ident in
                            ("N2-DIS-G1", "N2-DIS-G2", "N2-DIS-G3", "N2-DIS-G4", "N2-DIS-G5")}},
}

PARTIES_N2 = (PARTIE_DECIMAUX, PARTIE_EUCLIDIENNE, PARTIE_DIVISION_DECIMAL,
              PARTIE_PRIORITES, PARTIE_DISTRIBUTIVITE)


# Sac de tirage par défaut (tests, appels hors appli). L'appli passe le sien,
# gardé dans la session de l'élève (test d'Amor du 16/12/2026).
SAC_PAR_DEFAUT = {}


def competences_de(partie):
    return [code for code, c in COMPETENCES_N2.items() if c["partie"] == partie]


def generer_competence(code, sac=None):
    """Un exercice N2 de 4 questions, toutes de la compétence `code`.

    Les modèles de la compétence sont tirés en rotation (banque_n1_n6.piocher).
    """
    sac = SAC_PAR_DEFAUT if sac is None else sac
    competence = COMPETENCES_N2[code]
    # Une question à trou dans les exercices de calcul (Amor, 17/12/2026).
    import banque_trous
    trou = banque_trous.TROUS_N2.get(code)
    consigne = banque_trous.consigne_avec_trou(competence["consigne"]) if trou else competence["consigne"]
    exercice = b._exercice_calcul(2, competence["gabarits"], consigne, code, sac, trou=trou)
    for champ in exercice["champs_reponse"]:
        champ["competence"] = code
    exercice["mathicap_competence"] = code
    exercice["mathicap_partie"] = competence["partie"]
    return exercice


def generer_partie(partie, exclure=(), sac=None):
    """Exercice N2 d'une partie : une compétence de cette partie, en rotation."""
    sac = SAC_PAR_DEFAUT if sac is None else sac
    codes = competences_de(partie)
    if not codes:
        return None
    libres = [c for c in codes if c not in exclure] or codes
    return generer_competence(b.piocher(sac, f"N2 partie {partie}", libres, 1)[0], sac)


def generer_serie(nombre, sac=None, comptes=None, deja_vues=None):
    """Série N2 : `nombre` exercices de compétences toutes différentes.

    Les compétences sont tirées en rotation d'une série à l'autre : toutes
    sortent une fois avant qu'une même compétence revienne.
    """
    sac = SAC_PAR_DEFAUT if sac is None else sac
    if comptes is not None:  # historique de l'élève (21/12/2026)
        codes = b.piocher_equilibre(comptes, list(COMPETENCES_N2), nombre)
    else:
        codes = b.piocher(sac, "N2 competences", list(COMPETENCES_N2), nombre)
    if deja_vues is None:
        return [generer_competence(code, sac) for code in codes]
    # Pas de question déjà posée à l'élève (test d'Amor du 21/12/2026).
    return [b.sans_repetition(lambda c=code: generer_competence(c, sac), deja_vues)
            for code in codes]
