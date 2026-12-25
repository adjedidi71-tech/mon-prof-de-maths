"""Lot C (2 décembre 2026) : familles de raisonnement dans le tirage.

Règle validée : au plus 2 exercices d'une même famille dans une série de 5,
donc au moins 3 familles, sans compromettre l'historique des tirages
(aucun modèle des trois dernières séries n'est repris pour respecter le
plafond). Ajustement validé : « lots entiers puis comparaison A/B » = F3.
"""
import collections
import random
import unittest

import banque_priorites as banque
from mathicap_familles import FAMILLES, FAMILLE_PAR_MODELE, MODELES_RETIRES, choisir_varie, famille

CAPACITE = {1: 26, 2: 24, 3: 33}


def ids_du_niveau(d):
    etat = random.getstate()
    try:
        random.seed(5)
        return [ex["id"] for ex in banque.generer_exercices_priorites(d, CAPACITE[d])]
    finally:
        random.setstate(etat)


class TestClassement(unittest.TestCase):
    def test_chaque_modele_a_une_famille(self):
        tous = set()
        for d in CAPACITE:
            ids = ids_du_niveau(d)
            tous |= set(ids)
            self.assertEqual({i for i in ids if famille(i) is None}, set())
            # Au moins 5 familles par niveau : la règle reste réalisable.
            self.assertGreaterEqual(len({famille(i) for i in ids}), 5)
        self.assertEqual(len(tous), 83)
        # Les doublons retirés du tirage restent classés (anciennes séries).
        self.assertFalse(tous & MODELES_RETIRES)
        self.assertEqual(set(FAMILLE_PAR_MODELE), tous | MODELES_RETIRES)
        self.assertEqual(set(FAMILLE_PAR_MODELE.values()), set(FAMILLES))

    def test_lots_entiers_puis_comparaison_dans_une_seule_famille(self):
        for modele in ("P7-M19", "P8-M04", "P8-M12", "P8-M14", "P8-M19", "P8-M20",
                       "P8-M23", "P8-M25", "P9-M10"):
            self.assertEqual(famille(modele), "F3", modele)

    def test_effectifs(self):
        effectifs = collections.Counter(FAMILLE_PAR_MODELE.values())
        self.assertEqual(effectifs, {"F1": 11, "F2": 7, "F3": 18, "F4": 14,
                                     "F5": 13, "F6": 7, "F7": 12, "F8": 3, "F9": 4})


class TestSelection(unittest.TestCase):
    def series_eleves(self, d, eleves, series, graine):
        etat = random.getstate()
        try:
            random.seed(graine)
            for _ in range(eleves):
                historique, suite = [], []
                for _ in range(series):
                    ids = [ex["id"] for ex in banque.generer_exercices_priorites(
                        d, 5, historique_modeles=historique)]
                    suite.append(ids)
                    historique = ids + historique
                yield suite
        finally:
            random.setstate(etat)

    def test_sans_historique_plafond_strict(self):
        for d in CAPACITE:
            etat = random.getstate()
            try:
                random.seed(600 + d)
                for _ in range(150):
                    ids = [ex["id"] for ex in banque.generer_exercices_priorites(d, 5)]
                    c = collections.Counter(map(famille, ids))
                    with self.subTest(niveau=d + 6, ids=ids):
                        self.assertLessEqual(max(c.values()), 2)
                        self.assertGreaterEqual(len(c), 3)
                        self.assertEqual(len(set(ids)), 5)
            finally:
                random.setstate(etat)

    def test_avec_historique(self):
        for d in CAPACITE:
            total = depassements = 0
            for suite in self.series_eleves(d, eleves=12, series=12, graine=700 + d):
                for n, ids in enumerate(suite):
                    total += 1
                    c = collections.Counter(map(famille, ids))
                    depassements += max(c.values()) > 2
                    recents = {i for s in suite[max(0, n - 3):n] for i in s}
                    with self.subTest(niveau=d + 6, serie=n + 1):
                        self.assertEqual(len(set(ids)), 5)
                        # L'historique prime : jamais un modèle des 3 dernières séries.
                        self.assertFalse(set(ids) & recents)
            # Le plafond tient presque toujours (≤ 1 % des séries).
            self.assertLessEqual(depassements, total // 100, f"N{d + 6}")

    def test_reproductible_et_grandes_series(self):
        for d, cap in CAPACITE.items():
            etat = random.getstate()
            try:
                random.seed(800 + d)
                a = [ex["id"] for ex in banque.generer_exercices_priorites(d, 5, ["P7-M01"])]
                random.seed(800 + d)
                b = [ex["id"] for ex in banque.generer_exercices_priorites(d, 5, ["P7-M01"])]
                random.seed(800 + d)
                tous = [ex["id"] for ex in banque.generer_exercices_priorites(d, cap)]
            finally:
                random.setstate(etat)
            self.assertEqual(a, b)
            self.assertEqual(len(set(tous)), cap)

    def test_choisir_varie(self):
        ordre = ["P9-M11", "P9-M15", "P9-M16", "P9-M02", "P9-M06", "P9-M12", "P9-M03"]
        self.assertEqual(choisir_varie(ordre, 5, cle=lambda m: m),
                         ["P9-M11", "P9-M15", "P9-M02", "P9-M06", "P9-M03"])
        # Historique prioritaire : un ancien écarté passe avant un modèle récent.
        self.assertEqual(choisir_varie(["P9-M11", "P9-M15", "P9-M16", "P9-M03"], 3,
                                       cle=lambda m: m, recents={"P9-M03"}),
                         ["P9-M11", "P9-M15", "P9-M16"])


if __name__ == "__main__":
    unittest.main()
