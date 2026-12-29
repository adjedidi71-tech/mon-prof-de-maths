"""Lot N3 (plan validé par Amor le 17/12/2026).

- Division euclidienne N3 : division par 11 à 40 (dividende à 3 chiffres),
  chiffre manquant pour deux critères à la fois (une seule réponse, jamais 0),
  multiples de 26 à 50 par la division euclidienne ; règle du cours rappelée.
- Tirage à tour de rôle de N3 à N5 (sac de l'élève).
"""
import random
import re
import unittest

import banque_n1_n6 as b
import banque_n3_euclidienne as n3
from test_lot1_n1_n6_priorites_20261202 import fonctions_app, verifier_texte

TIRAGES = 1000


class TestEuclidienneN3(unittest.TestCase):
    def test_registre(self):
        self.assertEqual(b.GABARITS_CALCUL_EUCLIDIENNE[3], n3.GABARITS_N3)

    def test_1000_tirages(self):
        for ident, gab in n3.GABARITS_N3.items():
            with self.subTest(gabarit=ident):
                for i in range(TIRAGES):
                    random.seed(i)
                    expr, valeur, correction = gab(i % 4)
                    verifier_texte(self, expr + "\n" + correction)
                    m = re.fullmatch(r"Division euclidienne de (\d+) par (\d+)", expr)
                    if m:
                        n, d = int(m[1]), int(m[2])
                        self.assertTrue(100 <= n <= 999 and 11 <= d <= 40, expr)
                        self.assertEqual(valeur, divmod(n, d))
                        self.assertGreater(valeur[1], 0)
                        continue
                    m = re.fullmatch(r"Le chiffre à écrire à la place de ■ pour que (\d*■\d*) "
                                     r"soit divisible par (\d) et par (\d)", expr)
                    if m:
                        a, c = int(m[2]), int(m[3])
                        ok = [x for x in range(10)
                              if not (m[1].startswith("■") and x == 0)
                              and int(m[1].replace("■", str(x))) % a == 0
                              and int(m[1].replace("■", str(x))) % c == 0]
                        self.assertEqual(ok, [valeur], expr)
                        self.assertGreater(valeur, 0)
                        self.assertLess(a, c)
                        self.assertIn(f"Pour être divisible par {a}, ", correction)
                        self.assertIn(f"Pour être divisible par {c}, ", correction)
                        self.assertTrue(correction.endswith(f"Réponse : {valeur}."))
                        continue
                    m = re.fullmatch(r"Le plus (grand|petit) multiple de (\d+) plus (?:petit|grand) "
                                     r"que (\d+)", expr)
                    self.assertTrue(m, expr)
                    k, n = int(m[2]), int(m[3])
                    self.assertTrue(26 <= k <= 50)
                    attendu = (n - 1) // k * k if m[1] == "grand" else (n // k + 1) * k
                    self.assertEqual(valeur, attendu)
                    q, r = divmod(n, k)
                    self.assertIn(f"{n} = {k} × {q} + {r}", correction)

    def test_exercice(self):
        for i in range(300):
            random.seed(i)
            ex = b.generer(b.PARTIE_DIVISION_EUCLIDIENNE, 3)
            self.assertEqual(len({c["question"] for c in ex["champs_reponse"]}), 4)
            verifier_texte(self, ex["enonce"] + "\n" + ex["correction"])


class TestRotationN3N5(unittest.TestCase):
    def test_modeles_a_tour_de_role(self):
        parties = (b.PARTIE_PRIORITES, b.PARTIE_DECIMAUX, b.PARTIE_DIVISION_DECIMAL,
                   b.PARTIE_DIVISION_EUCLIDIENNE, b.PARTIE_DISTRIBUTIVITE)
        dicos = (b.GABARITS_CALCUL_PRIORITES, b.GABARITS_CALCUL_DECIMAUX,
                 b.GABARITS_CALCUL_DIVISION_DECIMAL, b.GABARITS_CALCUL_EUCLIDIENNE,
                 b.GABARITS_CALCUL_DISTRIBUTIVITE)
        # N4 et N5 : banque_n4.py et banque_n5.py (2 calculs + trou + style),
        # testés dans test_n4_lot_20261217.py et test_n5_lot_20261218.py.
        for niveau in (3,):
            for partie, dico in zip(parties, dicos):
                with self.subTest(niveau=niveau, partie=partie):
                    random.seed(niveau)
                    sac = {}
                    n = len(dico[niveau])
                    vus = []
                    for _ in range(n):
                        vus += b.generer(partie, niveau, sac)["mathicap_gabarits"]
                    # N3 : une question à trou dans les parties de calcul (Amor, 17/12/2026).
                    avec_trou = niveau == 3 and partie != b.PARTIE_DIVISION_EUCLIDIENNE
                    self.assertEqual({vus.count(g) for g in dico[niveau]}, {3 if avec_trou else 4})

    def test_app_passe_le_sac(self):
        with open("app.py", encoding="utf-8") as f:
            app = f.read()
        self.assertIn("_mc_chapitres.CHAPITRES[chapitre].generer(\n            partie, niveau_referentiel, _mc_sac_tirage())", app)
        gen = fonctions_app("generer_exercice")["generer_exercice"]
        ex = gen("1. Opérations", b.PARTIE_PRIORITES, 3, "Mes automatismes")
        self.assertTrue(ex["id"].startswith("N3-PRI"))


if __name__ == "__main__":
    unittest.main()


class TestReponsesVariees(unittest.TestCase):
    def test_chiffre_manquant_pas_toujours_le_meme(self):
        for gab in (n3.chiffre_pair_et_9, n3.chiffre_deux_criteres):
            reponses = set()
            for i in range(300):
                random.seed(i)
                reponses.add(gab(0)[1])
            self.assertGreaterEqual(len(reponses), 5, gab.__name__)
