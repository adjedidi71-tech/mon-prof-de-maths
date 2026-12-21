"""Lot « couverture » validé par Amor le 21/12/2026 (1a, 2a, 3a), N1-N5 :
le conseil « niveau suivant » demande 80 %, chaque notion vue sur au moins
8 questions et des exercices faits sur au moins 2 jours différents."""
import unittest

from banque_n1_competences import COMPETENCES_N1
from mathicap_adaptatif import (PARTIES_CHAPITRE_1, analyser_bilan,
                                conseil_argumente, notions_attendues)

CH = "1. Opérations"


def point(niveau, notion, resultats, date, competence=None, chapitre=CH):
    qs = [{"numero": i, "bonne": r, "explicite": True,
           "competences": [competence] if competence else []}
          for i, r in enumerate(resultats, 1)]
    return {"chapitre": chapitre, "niveau": niveau, "date": date,
            "questions_pedagogiques": qs, "total": len(qs),
            "bonnes": sum(resultats), "notion": notion,
            "numero_question_fiable": True, "avec_texte_libre": False,
            "code_reprise": "X", "numero": 1}


def niveau_couvert(niveau, jours=("2026-12-19T17:00:00+00:00",
                                  "2026-12-20T17:00:00+00:00")):
    """Chaque partie vue 2 fois (8 questions), un exercice par jour."""
    return [point(niveau, partie, [True] * 4, jour)
            for partie in PARTIES_CHAPITRE_1 for jour in jours]


def g(points):
    groupes = analyser_bilan(points)
    assert len(groupes) == 1
    return groupes[0]


class TestCouverture(unittest.TestCase):
    def test_notions_attendues(self):
        self.assertEqual(len(notions_attendues(CH, 1)), 10)
        self.assertEqual(len(notions_attendues(CH, 2)), 11)
        self.assertEqual(notions_attendues(CH, 4), list(PARTIES_CHAPITRE_1))
        self.assertIsNone(notions_attendues(CH, 6))
        self.assertIsNone(notions_attendues("2. Nombres relatifs", 1))

    def test_niveau_couvert_sur_deux_jours(self):
        groupe = g(niveau_couvert(3))
        self.assertEqual(groupe["statut"], "encourageant")
        _, _, p = conseil_argumente(groupe)
        self.assertIn("Tu peux envisager le niveau 4", p)

    def test_partie_vue_une_seule_fois(self):
        pts = niveau_couvert(4)
        pts.remove(pts[-1])  # Distributivité : 4 questions seulement
        groupe = g(pts)
        self.assertEqual(groupe["statut"], "a_completer")
        _, _, p = conseil_argumente(groupe)
        self.assertIn("bravo", p)
        self.assertIn("Avant de passer au niveau 5, travaille encore : "
                      "« Distributivité simple » (4 questions sur 8)", p)
        self.assertNotIn("Reviens un autre jour", p)
        self.assertNotIn("Tu peux envisager", p)

    def test_un_seul_jour(self):
        groupe = g(niveau_couvert(5, jours=("2026-12-20T15:00:00+00:00",
                                            "2026-12-20T16:00:00+00:00")))
        self.assertEqual(groupe["statut"], "a_completer")
        _, _, p = conseil_argumente(groupe)
        self.assertIn("Reviens un autre jour faire une série du niveau 5", p)
        self.assertNotIn("travaille encore", p)

    def test_jour_a_l_heure_francaise(self):
        # 22 h 30 et 23 h 30 UTC le 20/12 = 23 h 30 le 20 et 0 h 30 le 21 à Paris.
        groupe = g(niveau_couvert(3, jours=("2026-12-20T22:30:00+00:00",
                                            "2026-12-20T23:30:00+00:00")))
        self.assertEqual(groupe["statut"], "encourageant")

    def test_n1_operations_et_liste_limitee(self):
        libelles = [f["libelle"] for f in COMPETENCES_N1.values()]
        jours = ("2026-12-19T17:00:00+00:00", "2026-12-20T17:00:00+00:00")
        pts = [point(1, "x", [True] * 4, jours[i % 2], competence=lib)
               for i, lib in enumerate(libelles[:5])]
        groupe = g(pts)
        self.assertEqual(groupe["statut"], "a_completer")
        _, _, p = conseil_argumente(groupe)
        self.assertIn(f"« {libelles[5]} » (0 question sur 8)", p)
        self.assertIn("et 6 autres opérations", p)
        self.assertIn("Chaque opération du niveau", p)
        self.assertNotIn("un autre jour", p)  # déjà 2 jours
        _, _, p = conseil_argumente(g(pts[:1] * 5))
        self.assertIn("Fais-en une partie un autre jour", p)
        self.assertNotIn("si tu réussis encore", p)
        pts = [point(1, "x", [True] * 4, jour, competence=lib)
               for lib in libelles for jour in jours]
        self.assertEqual(g(pts)["statut"], "encourageant")

    def test_taux_insuffisant_reste_a_consolider(self):
        pts = [point(3, partie, [True, True, True, False] if k else [True, False, True, False], jour)
               for partie in PARTIES_CHAPITRE_1
               for k, jour in enumerate(("2026-12-19T17:00", "2026-12-20T17:00"))]
        self.assertEqual(g(pts)["statut"], "a_consolider")  # 62 %

    def test_n6_et_autres_chapitres_inchanges(self):
        pts = [point(6, "Priorités opératoires", [True] * 4, f"2026-12-20T0{i}")
               for i in range(5)]
        self.assertEqual(g(pts)["statut"], "encourageant")
        pts = [point(3, "Relatifs", [True] * 4, f"2026-12-20T0{i}", chapitre="2. Nombres relatifs")
               for i in range(5)]
        self.assertEqual(g(pts)["statut"], "encourageant")


if __name__ == "__main__":
    unittest.main()
