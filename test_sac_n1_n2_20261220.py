"""Bug du 20/12/2026 (test d'Amor) : N1 et N2 partageaient le sac « competences ».

Créer une série N2 puis une série N1 (ou l'inverse) dans la même session
provoquait un KeyError. Chaque niveau a désormais son propre sac, et piocher
ignore tout élément étranger resté dans un sac.
"""
import random
import unittest

import banque_n1_competences as b1
import banque_n2_competences as b2
import banque_n1_n6 as b


class TestSacN1N2(unittest.TestCase):
    def test_enchainement_n1_n2_meme_session(self):
        for graine in range(50):
            random.seed(graine)
            sac = {}
            for niveau in (1, 2, 1, 2, 2, 1, 1, 2):
                module = b1 if niveau == 1 else b2
                serie = module.generer_serie(3, sac)
                self.assertEqual(len(serie), 3)
                codes = {e["mathicap_competence"] for e in serie}
                self.assertEqual(len(codes), 3)
                self.assertTrue(all(c.startswith(f"N{niveau}-") for c in codes))

    def test_enchainement_par_partie_meme_session(self):
        sac = {}
        for partie in ("Division euclidienne, multiples et diviseurs",
                       "Addition, soustraction et multiplication de nombres décimaux"):
            for niveau in (1, 2, 1, 2):
                ex = b.generer(partie, niveau, sac)
                self.assertIsNotNone(ex)
                self.assertEqual(ex["mathicap_niveau"] if "mathicap_niveau" in ex else niveau, niveau)

    def test_rotation_n1_conservee(self):
        sac = {}
        codes = []
        for _ in range(10):
            codes += [e["mathicap_competence"] for e in b1.generer_serie(1, sac)]
        self.assertEqual(sorted(codes), sorted(b1.COMPETENCES_N1))

    def test_piocher_ignore_element_etranger(self):
        sac = {"cle": ["X", "a"]}
        self.assertEqual(b.piocher(sac, "cle", ["a", "b"], 1), ["a"])
        tirage = b.piocher(sac, "cle", ["a", "b"], 2)
        self.assertNotIn("X", tirage)


if __name__ == "__main__":
    unittest.main()
