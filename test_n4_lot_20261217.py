"""Lot N4 (plan validé par Amor le 17/12/2026, styles plus difficiles).

- Chaque exercice de calcul : 2 questions « Calcule », 1 question à trou
  (programme de calcul de 4 étapes, testée dans test_trous_20261217.py) et
  1 question B (erreur à corriger) ou C (comparer) ;
- Hors trou, 3 ou 4 opérations par question (Amor, 17/12/2026).
- Division euclidienne : raisonner à l'envers, 4 modèles par exercice.
- Division par un décimal : 3 ou 4 opérations dans les nouveaux calculs.
- Distributivité : un seul modèle à facteur commun.
- 1 000 tirages par modèle, oracle sur le texte affiché, tirage à tour de rôle.
"""
import random
import re
import unittest
from fractions import Fraction

import banque_n1_n6 as b
import banque_n4 as n4
from test_lot1_n1_n6_priorites_20261202 import evaluer, fonctions_app, verifier_texte

TIRAGES = 1000
NOMBRE = r"\d+(?:[\u00a0\u202f ]\d{3})*(?:,\d+)?"


def lire(t):
    return float(re.sub(r"[\u00a0\u202f ]", "", t).replace(",", "."))


def operations(texte):
    return len(re.findall(r"[+−×÷]", texte))


def oracle(expr, valeur):
    """Réponse recalculée depuis la phrase affichée ; renvoie la valeur attendue."""
    m = re.fullmatch(r".* a calculé (.*) et a trouvé (" + NOMBRE + r")\. Quel est le bon résultat \?", expr)
    if m:
        assert abs(lire(m[2]) - evaluer(m[1])) > 1e-9, "le résultat faux doit être faux"
        assert operations(m[1]) >= 3, expr
        return evaluer(m[1])
    m = re.fullmatch(r"Écris le plus grand résultat : (.*) ou (.*)", expr)
    if m:
        v1, v2 = evaluer(m[1]), evaluer(m[2])
        assert abs(v1 - v2) > 1e-9 and v1 > 0 and v2 > 0
        return max(v1, v2)
    m = re.fullmatch(r"On divise (" + NOMBRE + r") par un nombre : le quotient est (\d+) et le reste "
                     r"est (\d+)\. Quel est ce nombre \?", expr)
    if m:
        n, q, r = int(lire(m[1])), int(m[2]), int(m[3])
        ok = [d for d in range(r + 1, n + 1) if divmod(n, d) == (q, r)]
        assert len(ok) == 1, expr
        return ok[0]
    m = re.fullmatch(r"Dans une division euclidienne, le diviseur est (\d+), le quotient (\d+), et le "
                     r"reste est le plus grand possible\. Quel est le dividende \?", expr)
    if m:
        d, q = int(m[1]), int(m[2])
        return d * q + d - 1
    m = re.fullmatch(r"Le plus grand nombre à trois chiffres qui, divisé par (\d+), donne un reste de (\d+)", expr)
    if m:
        k, r = int(m[1]), int(m[2])
        return max(x for x in range(100, 1000) if x % k == r)
    m = re.fullmatch(r"Le plus (petit|grand) nombre (supérieur|inférieur) à (" + NOMBRE + r") divisible à "
                     r"la fois par (\d+), par (\d+) et par (\d+)", expr)
    if m:
        borne = int(lire(m[3]))
        a, c, d = int(m[4]), int(m[5]), int(m[6])
        ok = lambda x: x % a == 0 and x % c == 0 and x % d == 0
        if m[2] == "supérieur":
            return next(x for x in range(borne + 1, 10 ** 5) if ok(x))
        return next(x for x in range(borne - 1, 0, -1) if ok(x))
    m = re.fullmatch(r"Le plus petit nombre plus grand que (\d+) qui, divisé par (\d+) et par (\d+), "
                     r"donne chaque fois un reste de (\d+)", expr)
    if m:
        r0, a, c, r = (int(x) for x in m.groups())
        assert r0 == r and r < a and r < c, expr
        return next(x for x in range(r + 1, 10 ** 5) if x % a == r and x % c == r)
    m = re.fullmatch(r"Le plus grand diviseur commun à (\d+) et (\d+)", expr)
    if m:
        a, c = int(m[1]), int(m[2])
        assert a >= 10 and c >= 10, "deux nombres d'au moins 2 chiffres"
        return max(x for x in range(1, a + 1) if a % x == 0 and c % x == 0)
    m = re.fullmatch(r"Le plus petit multiple commun à (\d+) et (\d+), autre que 0", expr)
    if m:
        a, c = int(m[1]), int(m[2])
        return next(x for x in range(1, a * c + 1) if x % a == 0 and x % c == 0)
    m = re.fullmatch(r"Un motif de (\d+) \w+ se répète sans fin\. À quelle place du motif \(de 1 à "
                     r"\d+\) se trouve le (\d+)e élément \?", expr)
    if m:
        k, n = int(m[1]), int(m[2])
        assert n % k, expr
        return n % k
    m = re.fullmatch(r"On donne (" + NOMBRE + r") ÷ (\d+) = (\d+)\. Calcule (" + NOMBRE + r") ÷ (" + NOMBRE + ")", expr)
    if m:
        assert lire(m[1]) / int(m[2]) == int(m[3]), expr
        return lire(m[4]) / lire(m[5])
    m = re.fullmatch(r"On choisit (" + NOMBRE + r") : (.*)\. Quel nombre obtient-on \?", expr)
    if m:
        x = Fraction(str(lire(m[1])))
        ops = {"ajoute": "+", "soustrait": "-", "multiplie par": "*", "divise par": "/"}
        for morceau in re.split(r", (?:puis )?on ", m[2].removeprefix("on ")):
            verbe, nombre = re.fullmatch(r"(ajoute|soustrait|multiplie par|divise par) (" + NOMBRE + ")",
                                         morceau).groups()
            n = Fraction(str(lire(nombre)))
            x = {"+": x + n, "-": x - n, "*": x * n, "/": x / n}[ops[verbe]]
        return x
    m = re.fullmatch(r"Calcule (.*)", expr)
    if m:
        p = m[1]
        nb = r"(\d+(?:,\d+)?)"
        motifs = (
            (r"le produit de la somme de {0} et {0} par la différence de {0} et {0}", "({} + {}) * ({} - {})"),
            (r"la somme du produit de {0} par {0} et du quotient de {0} par {0}", "{} * {} + {} / {}"),
            (r"la différence entre le produit de {0} par {0} et la somme de {0} et {0}", "{} * {} - ({} + {})"),
            (r"le quotient de {0} par la somme de {0} et {0}, auquel on ajoute le produit de {0} par {0}",
             "{} / ({} + {}) + {} * {}"),
        )
        for motif, calcul in motifs:
            t = re.fullmatch(motif.format(nb), p)
            if t:
                return eval(calcul.format(*(f"Fraction('{g.replace(',', '.')}')" for g in t.groups())))
        raise AssertionError(expr)
    m = re.fullmatch(r"Le plus (petit|grand) nombre à (quatre|trois) chiffres divisible à la fois par "
                     r"(\d+), par (\d+) et par (\d+)", expr)
    if m:
        a, c, d = int(m[3]), int(m[4]), int(m[5])
        zone = range(1000, 10000) if m[2] == "quatre" else range(100, 1000)
        ok = [x for x in zone if x % a == 0 and x % c == 0 and x % d == 0]
        return min(ok) if m[1] == "petit" else max(ok)
    m = re.fullmatch(r"Division euclidienne de (" + NOMBRE + r") par (\d+)", expr)
    if m:
        return divmod(int(lire(m[1])), int(m[2]))
    m = re.fullmatch(r"Sachant que (\d+) × (\d) = (\d+), \d+ × (\d) = (\d+) et \d+ × (\d) = (\d+), "
                     r"calcule \d+ × (\d+)", expr)
    if m:
        k = int(m[1])
        for i in (2, 4, 6):
            assert k * int(m[i]) == int(m[i + 1]), expr
        assert sorted(m[8]) == sorted(m[2] + m[4] + m[6]), expr
        return k * int(m[8])
    if "…" in expr:
        calcul = expr.split("alors ")[-1]
        gauche, droite = calcul.split(" = ")
        v = b._fr(valeur)
        assert abs(evaluer(gauche.replace("…", v)) - evaluer(droite.replace("…", v))) < 1e-9, expr
        return valeur
    return evaluer(expr)


def calculs_affiches(expr):
    """Le ou les calculs écrits dans la question (sans la phrase autour)."""
    m = re.fullmatch(r".* a calculé (.*) et a trouvé .*", expr)
    if m:
        return [m[1]]
    m = re.fullmatch(r"Écris le plus grand résultat : (.*) ou (.*)", expr)
    if m:
        return [m[1], m[2]]
    if re.search(r"[a-zé]{3}", expr):  # Division euclidienne : phrase, pas un calcul
        return []
    return [expr]


class TestModeles(unittest.TestCase):
    def test_1000_tirages(self):
        for partie, entree in n4.registre().items():
            for ident, gab in {**entree["directs"], **entree["styles"]}.items():
                with self.subTest(gabarit=ident):
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, valeur, correction = gab(i % 4)
                        verifier_texte(self, expr + "\n" + correction)
                        attendu = oracle(expr, valeur)
                        if isinstance(valeur, tuple):
                            self.assertEqual(valeur, attendu)
                            self.assertGreater(valeur[1], 0)
                            continue
                        self.assertAlmostEqual(float(attendu), valeur, delta=1e-9, msg=expr)
                        self.assertGreater(valeur, 0)
                        self.assertEqual((Fraction(str(valeur)) * 100).denominator, 1)
                        self.assertIn(b._fr(valeur), correction)
                        if ident != "N4-DIS-G11":
                            # 3 ou 4 opérations hors trou (Amor, 17/12/2026)
                            for calcul in calculs_affiches(expr):
                                self.assertIn(operations(calcul), (3, 4), expr)

    def test_division_par_decimal_3_ou_4_operations(self):
        entree = n4.registre()[b.PARTIE_DIVISION_DECIMAL]
        for ident, gab in entree["directs"].items():
            if ident == "N4-DIV-G9":  # « On donne 612 ÷ 34 = 18. Calcule 6,12 ÷ 0,34 » (manuel, ex. 35)
                continue
            for i in range(200):
                random.seed(i)
                self.assertIn(operations(gab(i % 4)[0]), (3, 4), ident)

    def test_distributivite_un_seul_facteur_commun(self):
        entree = n4.registre()[b.PARTIE_DISTRIBUTIVITE]
        communs = 0
        for ident, gab in entree["directs"].items():
            random.seed(1)
            expr = gab(1)[0]
            facteurs = re.findall(r"(\d+(?:,\d+)?) × \d", expr)
            if len(facteurs) >= 2 and len(set(facteurs)) == 1 and "Sachant" not in expr:
                communs += 1
        self.assertEqual(communs, 1)


class TestExercices(unittest.TestCase):
    def test_deux_calculs_un_trou_un_style(self):
        for partie, entree in n4.registre().items():
            with self.subTest(partie=partie):
                sac = {}
                for i in range(200):
                    random.seed(i)
                    ex = b.generer(partie, 4, sac)
                    self.assertTrue(ex["id"].startswith(f"N4-{entree['code']}"))
                    self.assertEqual(len({c["question"] for c in ex["champs_reponse"]}), 4)
                    gabs = ex["mathicap_gabarits"]
                    self.assertEqual(len(set(gabs)), 4)
                    verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])
                    if entree["styles"]:
                        self.assertEqual(sum(g in entree["styles"] for g in gabs), 1)
                        self.assertEqual(sum(g in entree["directs"] for g in gabs), 2)
                        self.assertEqual(sum(bool(re.search(r"-T\d?$", g)) for g in gabs), 1)

    def test_tour_de_role(self):
        for partie, entree in n4.registre().items():
            random.seed(3)
            sac = {}
            vus = []
            n = len(entree["directs"])
            pas = 2 if entree["styles"] else 4
            for _ in range(n):
                vus += [g for g in b.generer(partie, 4, sac)["mathicap_gabarits"] if g in entree["directs"]]
            self.assertEqual({vus.count(g) for g in entree["directs"]}, {pas}, partie)

    def test_app(self):
        gen = fonctions_app("generer_exercice")["generer_exercice"]
        ex = gen("1. Opérations", b.PARTIE_PRIORITES, 1, "Je m'entraîne")
        self.assertTrue(ex["id"].startswith("N4-PRI"))
        ex = gen("1. Opérations", b.PARTIE_PRIORITES, 2, "Je m'entraîne")
        self.assertTrue(ex["id"].startswith("N5-PRI"))


if __name__ == "__main__":
    unittest.main()
