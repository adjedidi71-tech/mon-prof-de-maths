"""Lot « couverture » (Amor, 21/12/2026), allégé le 22/12/2026, N1-N5 :
le conseil « niveau suivant » demande 80 % et chaque notion vue sur au moins
un exercice (4 questions) ; plus de condition de jours."""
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

    def test_partie_jamais_vue(self):
        pts = [p for p in niveau_couvert(4) if p["notion"] != "Distributivité simple"]
        groupe = g(pts)
        self.assertEqual(groupe["statut"], "a_completer")
        _, _, p = conseil_argumente(groupe)
        self.assertIn("bravo", p)
        self.assertIn("Avant de passer au niveau 5, travaille encore : "
                      "« Distributivité simple » (pas encore travaillée)", p)
        self.assertNotIn("jour", p)
        self.assertNotIn("Tu peux envisager", p)

    def test_un_seul_jour_suffit(self):
        groupe = g(niveau_couvert(5, jours=("2026-12-20T15:00:00+00:00",
                                            "2026-12-20T16:00:00+00:00")))
        self.assertEqual(groupe["statut"], "encourageant")

    def test_jour_a_l_heure_francaise(self):
        groupe = g(niveau_couvert(3, jours=("2026-12-20T22:30:00+00:00",
                                            "2026-12-20T23:30:00+00:00")))
        self.assertEqual(groupe["statut"], "encourageant")

    def test_n1_operations_et_liste_limitee(self):
        libelles = [f["libelle"] for f in COMPETENCES_N1.values()]
        jour = "2026-12-20T17:00:00+00:00"
        pts = [point(1, "x", [True] * 4, jour, competence=lib) for lib in libelles[:5]]
        groupe = g(pts)
        self.assertEqual(groupe["statut"], "a_completer")
        _, _, p = conseil_argumente(groupe)
        self.assertIn(f"« {libelles[5]} » (pas encore travaillée)", p)
        self.assertIn("et 1 autre opération", p)
        self.assertIn("Chaque opération du niveau doit être travaillée sur au moins 2 questions", p)
        pts = [point(1, "x", [True] * 4, jour, competence=lib) for lib in libelles]
        self.assertEqual(g(pts)["statut"], "encourageant")  # 10 exercices, 1 jour

    def test_taux_insuffisant_reste_a_consolider(self):
        pts = [point(3, partie, [True, True, True, False] if k else [True, False, True, False], jour)
               for partie in PARTIES_CHAPITRE_1
               for k, jour in enumerate(("2026-12-19T17:00", "2026-12-20T17:00"))]
        self.assertEqual(g(pts)["statut"], "a_consolider")  # 62 %

    def test_n6_et_autres_chapitres_inchanges(self):
        pts = [point(6, "Priorités opératoires", [True] * 4, f"2026-12-20T0{i}")
               for i in range(4)]
        # N6 depuis le 25/12/2026 : 5 problèmes au minimum.
        self.assertEqual(g(pts)["statut"], "echantillon_insuffisant")
        pts = [point(3, "Relatifs", [True] * 4, f"2026-12-20T0{i}", chapitre="2. Nombres relatifs")
               for i in range(5)]
        self.assertEqual(g(pts)["statut"], "encourageant")


if __name__ == "__main__":
    unittest.main()
