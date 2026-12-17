"""Lot N4 (plan validé par Amor le 17/12/2026, styles plus difficiles).

- Chaque exercice de calcul : 2 questions « Calcule » + 2 questions de styles
  différents parmi A (trou), B (erreur à corriger), C (comparer) ;
  A et B ont au moins 3 opérations (« ajoute une opération ou une difficulté »).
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
    if "…" in expr:
        calcul = expr.split("alors ")[-1]
        gauche, droite = calcul.split(" = ")
        v = b._fr(valeur)
        assert abs(evaluer(gauche.replace("…", v)) - evaluer(droite.replace("…", v))) < 1e-9, expr
        return valeur
    return evaluer(expr)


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
                        if ident.endswith("-A"):
                            calcul = expr.split(" = ")[0] if expr.count("…") else expr
                            self.assertGreaterEqual(operations(expr.split("alors ")[-1]), 3, expr)

    def test_division_par_decimal_3_ou_4_operations(self):
        entree = n4.registre()[b.PARTIE_DIVISION_DECIMAL]
        for ident, gab in entree["directs"].items():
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
    def test_deux_calculs_deux_styles(self):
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
                        self.assertEqual(sum(g in entree["styles"] for g in gabs), 2)
                        self.assertEqual(sum(g in entree["directs"] for g in gabs), 2)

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
