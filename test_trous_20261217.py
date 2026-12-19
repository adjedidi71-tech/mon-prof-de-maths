"""Questions à trou de N1 à N4 (décision d'Amor du 17/12/2026).

- N1 : 1 opération ; N2 : 2 opérations ; N3 : programme de calcul de 3 étapes ;
  N4 : programme de calcul de 4 étapes (Distributivité : 3 puis 4 opérations).
- Une question à trou par exercice de calcul ; aucune en Division euclidienne
  ni en Priorités N1.
- 1 000 tirages par modèle, réponse recalculée depuis la phrase affichée.
"""
import random
import re
import unittest
from fractions import Fraction

import banque_n1_competences as n1
import banque_n1_n6 as b
import banque_n2_competences as n2
import banque_trous as t
from test_lot1_n1_n6_priorites_20261202 import evaluer, verifier_texte

TIRAGES = 1000
NOMBRE = r"\d+(?:[\u00a0\u202f ]\d{3})*(?:,\d+)?"
_OPS = {"ajouter": "+", "soustraire": "-", "multiplier par": "*", "diviser par": "/"}


def lire(texte):
    return Fraction(re.sub(r"[\u00a0\u202f ]", "", texte).replace(",", "."))


def operations(texte):
    return len(re.findall(r"[+−×÷]", texte))


_OPS_PENSE = {"ajoute": "+", "soustrait": "-", "multiplie par": "*", "divise par": "/"}


def programme(question):
    """(étapes, résultat) lus dans la phrase du programme de calcul
    ou de « X pense à un nombre »."""
    m = re.fullmatch(r"\w+ pense à un nombre\. Si on (?:lui|le) (.*), on obtient (" + NOMBRE
                     + r")\. Quel est ce nombre \?", question)
    if m:
        etapes = []
        for morceau in re.split(r", (?:puis )?qu'on ", m[1]):
            verbe, nombre = re.fullmatch(r"(ajoute|soustrait|multiplie par|divise par) (" + NOMBRE + ")",
                                         morceau).groups()
            etapes.append((_OPS_PENSE[verbe], lire(nombre)))
        return etapes, lire(m[2])
    m = re.fullmatch(r"Programme de calcul : choisir un nombre, (.*)\. Le résultat est (" + NOMBRE
                     + r")\. Quel est le nombre choisi \?", question)
    assert m, question
    etapes = []
    for morceau in re.split(r", (?:puis )?", m[1]):
        verbe, nombre = re.fullmatch(r"(ajouter|soustraire|multiplier par|diviser par) (" + NOMBRE + ")",
                                     morceau).groups()
        etapes.append((_OPS[verbe], lire(nombre)))
    return etapes, lire(m[2])


def appliquer(x, etapes):
    for op, n in etapes:
        x = {"+": x + n, "-": x - n, "*": x * n, "/": x / n}[op]
        assert x > 0, "valeur intermédiaire positive"
        assert (x * 100).denominator == 1, "au plus 2 décimales"
    return x


def tous_les_trous():
    """(niveau, identifiant, gabarit) de toutes les questions à trou."""
    for ident, gab in t.TROUS_N1.values():
        yield 1, ident, gab
    for ident, gab in t.TROUS_N2.values():
        yield 2, ident, gab
    for niveau in (3, 4, 5):
        for partie, fabrique in ((b.PARTIE_DECIMAUX, t.programme_dec),
                                 (b.PARTIE_DIVISION_DECIMAL, t.programme_div),
                                 (b.PARTIE_PRIORITES, t.programme_pri)):
            for suffixe, forme in t.FORMES.items():
                yield niveau, f"N{niveau}-{partie[:3]}-{suffixe}", fabrique(niveau, forme)
        yield niveau, f"N{niveau}-DIS-T", {3: t.dis_n3, 4: t.dis_n4, 5: t.dis_n5}[niveau]


class TestModeles(unittest.TestCase):
    def test_1000_tirages(self):
        for niveau, ident, gab in tous_les_trous():
            with self.subTest(gabarit=ident):
                for i in range(TIRAGES):
                    random.seed(i)
                    question, valeur, correction = gab(i % 4)
                    verifier_texte(self, question + "\n" + correction)
                    x = Fraction(str(valeur))
                    self.assertGreater(x, 0)
                    self.assertEqual((x * 100).denominator, 1)
                    self.assertIn(b._fr(valeur), correction)
                    if ident != "N2-DIS-T":  # la décomposition se lit directement
                        self.assertIn("Vérification", correction)
                    if question.startswith("Programme de calcul") or "pense à un nombre" in question:
                        etapes, resultat = programme(question)
                        self.assertEqual(len(etapes), niveau, question)
                        self.assertEqual(appliquer(x, etapes), resultat, question)
                        if "-PRI-" in ident:
                            self.assertTrue(all(n.denominator == 1 for _, n in etapes))
                        continue
                    gauche, droite = question.split(" = ")
                    v = b._fr(valeur)
                    self.assertAlmostEqual(evaluer(gauche.replace("…", v)),
                                           evaluer(droite.replace("…", v)), delta=1e-9, msg=question)
                    self.assertEqual(question.count("…"), 1)
                    total = operations(question)
                    if niveau == 1:
                        self.assertEqual(total, 1, question)
                        # Nombres du N1 : au plus 1 chiffre après la virgule
                        for nombre in re.findall(r"\d+,(\d+)", question):
                            self.assertEqual(len(nombre), 1, question)
                    elif niveau == 2:
                        # « 45 × 98 = 45 × 100 − … » : décomposition, 3 signes écrits
                        self.assertEqual(total, 3 if ident == "N2-DIS-T" else 2, question)
                    else:  # égalité à trou ou Distributivité, N3 à N5
                        self.assertEqual(operations(gauche), niveau, question)

    def test_programmes_tous_differents_du_depart(self):
        for niveau, ident, gab in tous_les_trous():
            if niveau in (3, 4, 5):
                for i in range(200):
                    random.seed(i)
                    question, valeur, _ = gab(0)
                    if question.startswith("Programme"):
                        etapes, resultat = programme(question)
                        self.assertNotEqual(resultat, Fraction(str(valeur)))
                        ops = [op for op, _ in etapes]
                        self.assertTrue(all(a != c for a, c in zip(ops, ops[1:])), question)
                        self.assertGreaterEqual(sum(op in "*/" for op in ops), niveau // 2, question)


class TestExercices(unittest.TestCase):
    def test_un_trou_par_exercice_n1_n2(self):
        for mod, trous in ((n1, t.TROUS_N1), (n2, t.TROUS_N2)):
            registre = getattr(mod, "COMPETENCES_N1", None) or mod.COMPETENCES_N2
            for code in registre:
                for i in range(50):
                    random.seed(i)
                    ex = mod.generer_competence(code, {})
                    nombre = sum(bool(re.search(r"-T\d?$", g)) for g in ex["mathicap_gabarits"])
                    self.assertEqual(nombre, 1 if code in trous else 0, code)
                    if code in trous:
                        self.assertIn("complète", ex["enonce"].split("\n")[0])
        self.assertNotIn("N1-PRI", t.TROUS_N1)
        self.assertNotIn("N1-EUC", t.TROUS_N1)

    def test_un_trou_par_exercice_n3_n5(self):
        for niveau in (3, 4, 5):
            for partie in b.GENERATEURS_PAR_PARTIE:
                sac = {}
                for i in range(50):
                    random.seed(i)
                    ex = b.generer(partie, niveau, sac)
                    nombre = sum(bool(re.search(r"-T\d?$", g)) for g in ex["mathicap_gabarits"])
                    attendu = 0 if partie == b.PARTIE_DIVISION_EUCLIDIENNE else 1
                    self.assertEqual(nombre, attendu, (niveau, partie))
                    self.assertEqual(len({c["question"] for c in ex["champs_reponse"]}), 4)

    def test_n5_programme_de_5_etapes(self):
        """Plan N5 validé par Amor le 18/12/2026 : trou à 5 opérations."""
        for partie in (b.PARTIE_DECIMAUX, b.PARTIE_DIVISION_DECIMAL, b.PARTIE_PRIORITES):
            random.seed(0)
            ex = b.generer(partie, 5, {})
            self.assertEqual(sum(bool(re.search(r"-T\d$", g)) for g in ex["mathicap_gabarits"]), 1)


class TestFormes(unittest.TestCase):
    def test_formes_a_tour_de_role(self):
        """Choix d'Amor du 18/12/2026 : le programme de calcul ne revient pas
        à chaque exercice ; les 3 formes sortent à tour de rôle."""
        for niveau in (3, 4, 5):
            sac = {}
            vues = []
            for i in range(30):
                random.seed(i)
                vues += [g[-2:] for g in b.generer(b.PARTIE_DECIMAUX, niveau, sac)["mathicap_gabarits"]
                         if re.search(r"-T\d$", g)]
            self.assertEqual({vues.count(f) for f in t.FORMES}, {10})


if __name__ == "__main__":
    unittest.main()
