"""Demande d'Amor (21/12/2026) : dans « Réussite par opération » (N1-N2) et
« Réussite selon la notion travaillée » (N3-N5), les notions pas encore
travaillées apparaissent avec 0/0, dans l'ordre du cours."""
import unittest

from mathicap_tableau_bilan import lignes_par_notion
from mathicap_adaptatif import PARTIES_CHAPITRE_1

CH = "1. Opérations"


class TestNotions00(unittest.TestCase):
    def test_n2_toutes_les_operations(self):
        lignes = lignes_par_notion({"Multiples": {"bonnes": 4, "total": 4}}, CH, 2)
        self.assertEqual(len(lignes), 11)
        self.assertEqual(lignes[0], ("Addition de décimaux", {"bonnes": 0, "total": 0}))
        self.assertIn(("Multiples", {"bonnes": 4, "total": 4}), lignes)

    def test_n3_toutes_les_parties(self):
        lignes = lignes_par_notion({}, CH, 3)
        self.assertEqual([n for n, _ in lignes], list(PARTIES_CHAPITRE_1))

    def test_n6_et_autres_chapitres_inchanges(self):
        vues = {"B": {"bonnes": 1, "total": 2}, "A": {"bonnes": 2, "total": 2}}
        # N6 depuis le 24/12/2026 : les 5 notions apparaissent, même à 0/0.
        self.assertEqual(len(lignes_par_notion(vues, CH, 6)), 7)
        self.assertEqual(len(lignes_par_notion(vues, "2. Nombres relatifs", 1)), 2)


if __name__ == "__main__":
    unittest.main()
