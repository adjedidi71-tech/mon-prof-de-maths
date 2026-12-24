"""Lot N5 (plan validé par Amor le 18/12/2026).

- Chaque exercice de calcul : 2 calculs, 1 question à trou (5 opérations,
  testée dans test_trous_20261217.py) et 1 question « erreur » ou « comparer ».
- Hors trou, 5 ou 6 opérations par calcul ; des crochets dans au moins une
  question de chaque exercice (Nombres décimaux, Division par un décimal,
  Priorités).
- Distributivité : N5-DIS-G1 à G3 retirés (écart E5).
- Division euclidienne : diviseur commun de grands nombres, trois diviseurs
  dont deux liés (bornes variées), reste imposé par deux diviseurs.
- N4 : « trois critères » avec parfois deux nombres liés (Amor, 18/12/2026).
- 1 000 tirages par modèle, oracle indépendant sur le texte affiché.
"""
import random
import re
import unittest
from fractions import Fraction
from math import gcd

import banque_n1_n6 as b
import banque_n4 as n4
import banque_n5 as n5
from test_lot1_n1_n6_priorites_20261202 import evaluer, fonctions_app, verifier_texte
from test_n4_lot_20261217 import NOMBRE, calculs_affiches, lire, operations
from test_n4_lot_20261217 import oracle as oracle_n4

TIRAGES = 1000


def divisible(x, nombres):
    return all(x % n == 0 for n in nombres)


def oracle(expr, valeur):
    """Réponse recalculée depuis la phrase affichée."""
    m = re.fullmatch(r"Calcule le produit de (\d+) par la différence entre (\d+) et le produit de "
                     r"(\d+) par la somme de (\d+) et (\d+), auquel on ajoute (" + NOMBRE + ")", expr)
    if m:
        a, c, d, e, f, g = (Fraction(str(lire(x))) for x in m.groups())
        return a * (c - d * (e + f)) + g
    m = re.fullmatch(r"Le nombre compris entre (" + NOMBRE + r") et (" + NOMBRE + r") divisible à la "
                     r"fois par (\d+), par (\d+) et par (\d+)", expr)
    if m:
        bas, haut = int(lire(m[1])), int(lire(m[2]))
        nombres = [int(m[i]) for i in (3, 4, 5)]
        ok = [x for x in range(bas + 1, haut) if divisible(x, nombres)]
        assert len(ok) == 1, expr
        return ok[0]
    m = re.fullmatch(r"Le plus grand nombre à quatre chiffres divisible à la fois par (\d+), par (\d+) "
                     r"et par (\d+)", expr)
    if m:
        nombres = [int(x) for x in m.groups()]
        return max(x for x in range(1000, 10000) if divisible(x, nombres))
    m = re.fullmatch(r"Le plus petit nombre plus grand que (\d+) qui, divisé par (\d+) et par (\d+), "
                     r"donne chaque fois un reste de (\d+)", expr)
    if m:
        r0, a, c, r = (int(x) for x in m.groups())
        assert r0 == r and r < a and r < c, expr
        return next(x for x in range(r + 1, 10 ** 5) if x % a == r and x % c == r)
    m = re.fullmatch(r"Le plus (petit|grand) nombre (à trois chiffres|inférieur à (" + NOMBRE + r")|"
                     r"supérieur à (" + NOMBRE + r")) qui, divisé par (\d+) et par (\d+), donne "
                     r"chaque fois un reste de (\d+)", expr)
    if m:
        a, c, r = int(m[5]), int(m[6]), int(m[7])
        assert 10 <= a < c <= 99 and gcd(a, c) > 1 and r < a, expr
        ok = [x for x in range(1, 3000) if x % a == r and x % c == r]
        if m[3]:
            ok = [x for x in ok if x < int(lire(m[3]))]
        elif m[4]:
            ok = [x for x in ok if x > int(lire(m[4]))]
        else:
            ok = [x for x in ok if 100 <= x <= 999]
        return min(ok) if m[1] == "petit" else max(ok)
    m = re.fullmatch(r"Le plus grand diviseur commun à (\d+), (\d+) et (\d+)", expr)
    if m:
        a, c, d = (int(x) for x in m.groups())
        return max(x for x in range(1, a + 1) if a % x == 0 and c % x == 0 and d % x == 0)
    m = re.fullmatch(r"Un nombre compris entre (" + NOMBRE + r") et (" + NOMBRE + r") est divisible "
                     r"par (\d+) ; divisé par (\d+), il donne un reste de (\d+)\. Quel est ce nombre \?",
                     expr)
    if m:
        bas, haut, a, c, r = int(lire(m[1])), int(lire(m[2])), int(m[3]), int(m[4]), int(m[5])
        ok = [x for x in range(bas + 1, haut) if x % a == 0 and x % c == r]
        assert len(ok) == 1, expr
        return ok[0]
    m = re.fullmatch(r"Le plus petit multiple commun à (\d+) et (\d+), autre que 0", expr)
    if m:
        assert int(m[2]) > 20, "jamais une paire du N4 (nombres de 4 à 20)"
    return oracle_n4(expr, valeur)


def a_des_crochets(expr):
    return "[" in expr


class TestModeles(unittest.TestCase):
    def test_1000_tirages(self):
        for partie, entree in n5.registre().items():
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
                        if ident == "N5-PRI-G9":  # phrase : 5 opérations dans le calcul traduit
                            traduit = re.search(r"en calcul : (.*?)\. Puis", correction)[1]
                            self.assertEqual(operations(traduit), 5, expr)
                            self.assertAlmostEqual(evaluer(traduit), valeur, delta=1e-9)
                            continue
                        # 5 ou 6 opérations hors trou (Amor, 17/12/2026)
                        for calcul in calculs_affiches(expr):
                            self.assertIn(operations(calcul), (5, 6), expr)

    def test_corrections_pas_a_pas(self):
        """Nouveaux calculs : chaque étape de la correction est juste."""
        for partie, entree in n5.registre().items():
            for ident, gab in entree["directs"].items():
                if ident.endswith(("G6", "G7", "G8")) and partie != b.PARTIE_DISTRIBUTIVITE \
                        and partie != b.PARTIE_DIVISION_EUCLIDIENNE:
                    for i in range(200):
                        random.seed(i)
                        expr, valeur, correction = gab(0)
                        chaine = correction.removesuffix(".").split(" Réponse")[0]
                        morceaux = [m for m in chaine.split(" = ")]
                        for m in morceaux:
                            m = m.strip().rstrip(".")
                            if re.fullmatch(r"[\d,  +−×÷()\[\]]+", m):
                                self.assertAlmostEqual(evaluer(m), valeur, delta=1e-9, msg=correction)

    def test_distributivite_e5(self):
        directs = n5.registre()[b.PARTIE_DISTRIBUTIVITE]["directs"]
        for ident in ("N5-DIS-G1", "N5-DIS-G2", "N5-DIS-G3"):
            self.assertNotIn(ident, directs)

    def test_trois_nombres_parfois_lies(self):
        """Test d'Amor du 18/12/2026 : deux nombres liés « parfois » (une fois sur deux)."""
        formes = set()
        lies = 0
        for i in range(TIRAGES):
            random.seed(i)
            expr, valeur, correction = n5.euc5_trois_lies(0)
            nombres = [int(x) for x in re.findall(r"par (\d+)", expr)]
            self.assertEqual(len(nombres), 3)
            lies += any(gcd(x, y) > 1 for x in nombres for y in nombres if x != y)
            self.assertTrue(divisible(valeur, nombres))
            self.assertIn("diviseur commun", correction)
            formes.add(re.match(r"Le (plus \w+ nombre \w+|nombre compris)", expr)[0])
        self.assertEqual(len(formes), 5, formes)
        self.assertTrue(400 < lies < 600, lies)

    def test_reste_commun_difficile(self):
        """Demande d'Amor du 18/12/2026 : version N5 du reste imposé (deux
        diviseurs à 2 chiffres ayant un diviseur commun, bornes variées)."""
        self.assertIn("N5-EUC-G12", n5.registre()[b.PARTIE_DIVISION_EUCLIDIENNE]["directs"])
        formes = set()
        for i in range(TIRAGES):
            random.seed(i)
            expr, valeur, correction = n5.euc5_reste_commun_grand(0)
            a, c, r = (int(x) for x in re.search(
                r"par (\d+) et par (\d+), donne chaque fois un reste de (\d+)$", expr).groups())
            self.assertTrue(10 <= a < c <= 99 and gcd(a, c) > 1 and c % a, expr)
            self.assertTrue(1 <= r < a, expr)
            ok = [x for x in range(1, 2000) if x % a == r and x % c == r]
            if "à trois chiffres" in expr:
                ok = [x for x in ok if 100 <= x <= 999]
            else:
                borne = int(re.sub(r"\D", "", re.search(r"à (.+?) qui", expr)[1]))
                ok = [x for x in ok if (x < borne if "inférieur" in expr else x > borne)]
            attendu = min(ok) if "plus petit" in expr else max(ok)
            self.assertEqual(valeur, attendu, expr)
            self.assertGreaterEqual(valeur, 100, expr)
            self.assertIn(f"Le nombre cherché est ", correction)
            self.assertIn(f"+ {r} = {n5._fr(valeur)}.", correction)
            verifier_texte(self, expr + "\n" + correction)
            formes.add(re.match(r"Le plus \w+ nombre (à trois|inférieur|supérieur)", expr)[0])
        self.assertEqual(len(formes), 4, formes)

    def test_diviseur_commun_grands_nombres(self):
        for i in range(TIRAGES):
            random.seed(i)
            expr = n5.euc5_diviseur_commun(0)[0]
            a, c = (int(x) for x in re.findall(r"\d+", expr))
            self.assertGreaterEqual(a, 40)
            self.assertLessEqual(c, 200)


class TestN4TroisCriteres(unittest.TestCase):
    def test_parfois_deux_nombres_lies(self):
        lies = 0
        for i in range(TIRAGES):
            random.seed(i)
            expr, valeur, correction = n4.euc_trois_criteres(0)
            self.assertEqual(oracle(expr, valeur), valeur, expr)
            nombres = [int(x) for x in re.findall(r"par (\d+)", expr)]
            lies += any(gcd(x, y) > 1 for x in nombres for y in nombres if x != y)
            verifier_texte(self, expr + "\n" + correction)
        self.assertTrue(350 < lies < 650, lies)


class TestExercices(unittest.TestCase):
    def test_deux_calculs_un_trou_un_style(self):
        for partie, entree in n5.registre().items():
            with self.subTest(partie=partie):
                sac = {}
                for i in range(200):
                    random.seed(i)
                    ex = b.generer(partie, 5, sac)
                    self.assertTrue(ex["id"].startswith(f"N5-{entree['code']}"))
                    self.assertEqual(len({c["question"] for c in ex["champs_reponse"]}), 4)
                    gabs = ex["mathicap_gabarits"]
                    self.assertEqual(len(set(gabs)), 4)
                    verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])
                    trous = sum(bool(re.search(r"-T\d?$", g)) for g in gabs)
                    if entree["styles"]:
                        self.assertEqual(sum(g in entree["styles"] for g in gabs), 1)
                        self.assertEqual(sum(g in entree["directs"] for g in gabs), 2)
                        self.assertEqual(trous, 1)
                        # 24/12 (accord d'Amor) : « comparer » s'écrit avec des
                        # parenthèses, rien n'y est emboîté ; les crochets restent
                        # dans les autres questions N5.
                        if partie != b.PARTIE_DISTRIBUTIVITE and not any(
                                g.endswith("-C") for g in gabs):
                            self.assertIn("[", ex["enonce"], ex["enonce"])
                    else:
                        self.assertEqual(trous, 0)

    def test_tour_de_role(self):
        for partie, entree in n5.registre().items():
            random.seed(3)
            sac = {}
            vus = []
            n = len(entree["directs"])
            pas = 2 if entree["styles"] else 4
            for _ in range(n):
                vus += [g for g in b.generer(partie, 5, sac)["mathicap_gabarits"] if g in entree["directs"]]
            self.assertEqual({vus.count(g) for g in entree["directs"]}, {pas}, partie)

    def test_app(self):
        gen = fonctions_app("generer_exercice")["generer_exercice"]
        for partie in n5.registre():
            ex = gen("1. Opérations", partie, 2, "Je m'entraîne")
            self.assertTrue(ex["id"].startswith("N5-"), ex["id"])


if __name__ == "__main__":
    unittest.main()
