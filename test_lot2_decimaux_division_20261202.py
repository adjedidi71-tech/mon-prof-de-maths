"""Lot 2 du référentiel N1-N9 (2 décembre 2026) : Décimaux et Division par un décimal.

Même exigence que le lot 1 :
- 4 questions par exercice, une case par question ;
- chaque réponse recalculée de façon indépendante à partir du texte affiché ;
- aucune valeur négative, même intermédiaire ; virgule ; signe « − » ;
- montants en euros : entiers sans décimales, sinon deux décimales ;
- chaque gabarit testé 1 000 fois.
Plus : Priorités N1 n'affiche jamais quatre nombres identiques.
"""
import random
import re
import unittest

import banque_n1_n6 as b
import mathicap_saisie as ms
import mathicap_unites as mu
from mathicap_format import nombre_fr
from test_lot1_n1_n6_priorites_20261202 import (APP, TIRAGES, evaluer,
                                                fonctions_app, verifier_texte)

PARTIES = {
    "DEC": (b.GABARITS_CALCUL_DECIMAUX, b.GABARITS_PROBLEMES_DECIMAUX, b.generer_decimaux),
    "DIV": (b.GABARITS_CALCUL_DIVISION_DECIMAL, b.GABARITS_PROBLEMES_DIVISION_DECIMAL,
            b.generer_division_decimal),
}
NOMBRE = r"\d+(?: \d{3})*(?:,\d+)?"


def verifier_expression(test, expr, valeur):
    """Calcul direct, ou égalité à compléter « a ÷ d = A ÷ … »."""
    if "…" in expr:
        gauche, droite = expr.split(" = ")
        test.assertAlmostEqual(evaluer(gauche), evaluer(droite.replace("…", nombre_fr(valeur))),
                               delta=1e-6)
    else:
        test.assertAlmostEqual(evaluer(expr), valeur, delta=1e-6)


def verifier_montants(test, texte):
    """« 7,70 € » et « 15 € » ; jamais « 7,7 € » ni « 15,00 € »."""
    for montant in re.findall(rf"({NOMBRE}) €", texte):
        if "," in montant:
            test.assertRegex(montant, r",\d\d$", texte)
            test.assertNotRegex(montant, r",00$", texte)


class TestGabaritsCalcul(unittest.TestCase):
    def test_chaque_gabarit_1000_tirages(self):
        for code, (calculs, _, _) in PARTIES.items():
            for niveau, gabarits in calculs.items():
                for ident, gabarit in gabarits.items():
                    with self.subTest(gabarit=ident):
                        for i in range(TIRAGES):
                            random.seed(i)
                            expr, valeur, correction = gabarit(i % 4)
                            self.assertGreater(valeur, 0)
                            verifier_expression(self, expr, valeur)
                            if "…" not in expr:
                                etapes = correction.split(" = ")
                                self.assertEqual(etapes[0], expr)
                                for etape in etapes:
                                    self.assertAlmostEqual(evaluer(etape), valeur, delta=1e-6)
                            verifier_texte(self, expr + "\n" + correction)

    def test_sommes_partielles_positives(self):
        nombre = r"\d+(?:,\d+)?"
        somme = re.compile(rf"^{nombre}(?: [+−] {nombre})+$")
        groupes = re.compile(r"[\(\[]([^()\[\]]+)[\)\]]")
        for code, (calculs, _, _) in PARTIES.items():
            for niveau, gabarits in calculs.items():
                for ident, gabarit in gabarits.items():
                    for i in range(TIRAGES):
                        random.seed(i)
                        expr, _, correction = gabarit(i % 4)
                        if "…" in expr:
                            continue
                        for etape in correction.split(" = "):
                            for morceau in groupes.findall(etape) + [etape]:
                                if not somme.match(morceau):
                                    continue
                                jetons = morceau.split(" ")
                                total = float(jetons[0].replace(",", "."))
                                for signe, v in zip(jetons[1::2], jetons[2::2]):
                                    v = float(v.replace(",", "."))
                                    total = total + v if signe == "+" else total - v
                                    self.assertGreaterEqual(total, -1e-9, f"{ident} : {correction}")

    def test_decimaux_vraiment_decimaux(self):
        """N1 à N3 des Décimaux : au moins un nombre décimal dans chaque calcul."""
        for niveau in (1, 2, 3):
            for ident, gabarit in b.GABARITS_CALCUL_DECIMAUX[niveau].items():
                for i in range(200):
                    random.seed(i)
                    expr, _, _ = gabarit(i % 4)
                    self.assertIn(",", expr, ident)

    def test_priorites_n1_jamais_quatre_nombres_identiques(self):
        for i in range(TIRAGES * 5):
            random.seed(i)
            expr, _, _ = b.n1_g3(i % 4)
            self.assertGreater(len(set(re.findall(r"\d+", expr))), 1, expr)


class TestExercices(unittest.TestCase):
    def test_quatre_questions(self):
        for code, (calculs, problemes, generer) in PARTIES.items():
            for niveau in range(1, 7):
                for i in range(300):
                    random.seed(i)
                    ex = generer(niveau)
                    champs = ex["champs_reponse"]
                    self.assertIsNone(ex["reponse_attendue"])
                    self.assertEqual([c["question"] for c in champs], [1, 2, 3, 4])
                    for c in champs:
                        self.assertEqual(c["type"], "nombre")
                        self.assertGreater(c["attendu"], 0)
                        if c["unite"]:
                            self.assertTrue(mu.unite_connue(c["unite"]), c["unite"])
                    texte = ex["enonce"] + "\n" + ex["correction"]
                    verifier_texte(self, texte)
                    verifier_montants(self, texte)
                    if niveau <= 5:
                        lignes = ex["enonce"].split("\n\n")
                        self.assertEqual(len(set(lignes[1:])), 4)
                        attendus = len(calculs[niveau]) if len(calculs[niveau]) <= 4 else 4
                        self.assertEqual(len({c["gabarit"] for c in champs}),
                                         min(attendus, 4))

    def test_problemes_n6_recalcules(self):
        for code, (_, problemes, generer) in PARTIES.items():
            vus = set()
            for i in range(TIRAGES * 3):
                random.seed(i)
                ex = generer(6)
                vus.add(ex["id"])
                blocs = ex["correction"].split("\n\n")
                self.assertEqual(len(blocs), 4)
                for bloc, champ in zip(blocs, ex["champs_reponse"]):
                    calcul = bloc.split("\n")[0].split(" : ", 1)[1].rstrip(".")
                    expr, resultat = calcul.rsplit(" = ", 1)
                    resultat = re.match(NOMBRE, resultat).group(0)
                    self.assertAlmostEqual(evaluer(expr), champ["attendu"], delta=1e-6)
                    self.assertAlmostEqual(evaluer(resultat), champ["attendu"], delta=1e-6)
            self.assertEqual(vus, set(problemes), code)

    def test_saisie_commune(self):
        for code, (_, _, generer) in PARTIES.items():
            for niveau in range(1, 7):
                random.seed(niveau)
                ex = generer(niveau)
                champs = ex["champs_reponse"]
                justes = {c["id"]: nombre_fr(c["attendu"]) for c in champs}
                self.assertTrue(all(s is True for _, s in ms.statuts_champs(champs, justes)))
                self.assertTrue(ms.saisies_invalides(champs, dict(justes, **{champs[0]["id"]: "d"})))

    def test_variete(self):
        for code, (_, _, generer) in PARTIES.items():
            for niveau in range(1, 7):
                enonces = set()
                for i in range(200):
                    random.seed(20_000 + i)
                    enonces.add(generer(niveau)["enonce"])
                self.assertGreaterEqual(len(enonces), 190, f"{code} N{niveau}")

    def test_unite_bracelet(self):
        self.assertTrue(mu.unite_conforme("bracelet", "bracelets"))
        self.assertTrue(mu.unite_conforme("Bracelets", "bracelets"))
        self.assertFalse(mu.unite_conforme("bracelé", "bracelets"))


class TestRaccordementApp(unittest.TestCase):
    def test_parties_routees(self):
        espace = fonctions_app("generer_exercice", "_mathicap_correction_division_euclidienne")
        gen = espace["generer_exercice"]
        for partie, code in ((b.PARTIE_DECIMAUX, "DEC"), (b.PARTIE_DIVISION_DECIMAL, "DIV")):
            for type_ex, debut in (("Mes automatismes", 0), ("Je m'entraîne", 3)):
                for difficulte in (1, 2, 3):
                    if debut == 0 and difficulte in (1, 2):
                        # N1 et N2 par compétence (7/12 et 16/12/2026) :
                        # test_n1_competences_20261207.py, test_n2_competences_20261216.py
                        continue
                    random.seed(difficulte)
                    ex = gen("1. Opérations", partie, difficulte, type_ex)
                    self.assertTrue(ex["id"].startswith(f"N{debut + difficulte}-{code}"), ex["id"])
                    self.assertEqual(len(ex["champs_reponse"]), 4)

    def test_anciens_generateurs_retires(self):
        self.assertNotIn('if partie == "Addition, soustraction et multiplication', APP)
        # Lot 3 : division euclidienne et distributivité retirées aussi.
        self.assertNotIn('if partie == "Division euclidienne, multiples et diviseurs":', APP)
        self.assertNotIn('if partie == "Distributivité simple":', APP)
        self.assertNotIn('elif partie == "Division par un nombre décimal":', APP)


if __name__ == "__main__":
    unittest.main()
