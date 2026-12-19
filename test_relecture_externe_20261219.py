"""Lot de corrections issu de la relecture externe N1-N6 (ChatGPT et Gemini,
19/12/2026), validé par Amor :
1. N6 : deux questions d'un même problème n'ont jamais la même réponse ;
2. N6 vélo : les questions de temps précisent « en heures » ;
3. N4 frise : « le 1er du motif » (et non « 1e ») ;
4. N4-N5 « erreur à corriger » : la correction montre le calcul de l'élève.
"""
import random
import re
import unittest

import banque_n1_n6 as b
import banque_n1_n6_enrichissement as enr
import banque_n4
import banque_n5

PROBLEMES = {}
for _nom in ("GABARITS_PROBLEMES_PRIORITES", "GABARITS_PROBLEMES_DECIMAUX",
             "GABARITS_PROBLEMES_DIVISION_DECIMAL", "GABARITS_PROBLEMES_EUCLIDIENNE",
             "GABARITS_PROBLEMES_DISTRIBUTIVITE"):
    PROBLEMES.update(getattr(b, _nom))


class TestRelectureExterne(unittest.TestCase):
    def test_n6_reponses_distinctes(self):
        random.seed(1)
        self.assertEqual(len(PROBLEMES), 25)
        for ident, gabarit in PROBLEMES.items():
            for _ in range(300):
                e = b._exercice_probleme({ident: gabarit})
                self.assertTrue(b._reponses_distinctes(e["champs_reponse"]), ident)

    def test_n6_toutes_parties(self):
        random.seed(2)
        for partie in b.GENERATEURS_PAR_PARTIE:
            for _ in range(200):
                e = b.generer(partie, 6)
                self.assertTrue(b._reponses_distinctes(e["champs_reponse"]), partie)

    def test_reponses_distinctes_jumelles(self):
        champs = [{"question": 1, "attendu": 6}, {"question": 1, "attendu": 16},
                  {"question": 2, "attendu": 7}, {"question": 3, "attendu": 16}]
        self.assertTrue(b._reponses_distinctes(champs))
        champs.append({"question": 4, "attendu": 7.0})
        self.assertFalse(b._reponses_distinctes(champs))

    def test_velo_en_heures(self):
        random.seed(3)
        velo = [g for g in PROBLEMES.values() if "Léa parcourt" in g()[0]]
        self.assertEqual(len(velo), 1)
        enonce = velo[0]()[0]
        self.assertIn("Combien de temps, en heures, lui faut-il", enonce)
        self.assertIn("Combien d'heures roule-t-elle en tout ?", enonce)

    def test_frise_premier(self):
        random.seed(4)
        vus = set()
        for _ in range(3000):
            _, r, correction = banque_n4.euc_frise(0)
            self.assertNotIn(" 1e ", correction)
            if r == 1:
                self.assertIn("est le 1er du motif suivant", correction)
                vus.add(1)
            else:
                self.assertIn(f"est le {r}e du motif suivant", correction)
        self.assertIn(1, vus)

    def test_erreur_montre_le_calcul_faux(self):
        random.seed(5)
        fonctions = [getattr(banque_n4, f) for f in ("erreur_dec", "erreur_div", "erreur_pri", "erreur_dis")]
        fonctions += [getattr(banque_n5, f) for f in ("erreur5_dec", "erreur5_pri", "erreur5_div", "erreur5_dis")]
        for f in fonctions:
            for _ in range(500):
                question, bon, correction = f(0)
                faux = re.search(r"a trouvé (.+?)\. Quel", question).group(1)
                son = re.search(r"Son calcul : (.+?)\. Le bon calcul", correction)
                self.assertIsNotNone(son, (f.__name__, correction))
                self.assertTrue(son.group(1).endswith("= " + faux), (f.__name__, correction))
                fin = re.search(r"Réponse : ([0-9\u00a0 ]+(?:,[0-9]+)?)\.$", correction).group(1)
                attendu = float(fin.replace("\u00a0", "").replace(" ", "").replace(",", "."))
                self.assertAlmostEqual(attendu, float(bon), places=6)


if __name__ == "__main__":
    unittest.main()
