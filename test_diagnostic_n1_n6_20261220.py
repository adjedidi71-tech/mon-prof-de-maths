"""Lot « diagnostic N1-N6 » validé par Amor le 20/12/2026.

C1 b : notions/opérations sur tout l'historique du niveau ;
C2 b : faible = au moins 4 questions et au moins 50 % d'erreurs ;
C3 a : une notion faible empêche le conseil « niveau suivant » ;
C5 c : opérations N1-N2 dans le conseil (faibles) et dans le bilan ;
seuil de 20 questions autonomes avant un conseil (règle du 3/12).
"""
import unittest

from mathicap_adaptatif import (analyser_bilan, conseil_argumente,
                                questions_pedagogiques)

DEC = "Addition, soustraction et multiplication de nombres décimaux"
DIV = "Division par un nombre décimal"


def point(niveau, notion, resultats, date, competence=None):
    qs = [{"numero": i, "bonne": r, "explicite": True,
           "competences": [competence] if competence else []}
          for i, r in enumerate(resultats, 1)]
    return {"chapitre": "1. Opérations", "niveau": niveau, "date": date,
            "questions_pedagogiques": qs, "total": len(qs),
            "bonnes": sum(resultats), "notion": notion,
            "numero_question_fiable": True, "avec_texte_libre": False,
            "code_reprise": "X", "numero": 1}


def groupe(points):
    g = analyser_bilan(points)
    assert len(g) == 1
    return g[0]


class TestDiagnosticN1N6(unittest.TestCase):
    def test_seuil_20_questions(self):
        pts = [point(3, DEC, [True] * 4, f"2026-12-20T0{i}") for i in range(4)]
        self.assertEqual(groupe(pts)["statut"], "echantillon_insuffisant")
        _, _, p = conseil_argumente(groupe(pts))
        self.assertIn("16/20", p)
        pts.append(point(3, DEC, [True] * 4, "2026-12-20T05"))
        # Lot du 21/12 : 20 questions suffisent pour un conseil, mais une
        # seule partie vue sur un seul jour → « a_completer ».
        self.assertEqual(groupe(pts)["statut"], "a_completer")

    def test_notion_faible_sur_un_exercice_bloque_le_niveau_suivant(self):
        pts = [point(3, DEC, [True] * 4, f"2026-12-20T0{i}") for i in range(5)]
        pts.append(point(3, DIV, [True, False, False, False], "2026-12-20T07"))
        g = groupe(pts)  # 21/24 = 88 %
        self.assertEqual(g["statut"], "a_consolider")
        _, i, p = conseil_argumente(g)
        self.assertIn("Reste au niveau 3", p)
        self.assertIn(f"« {DIV} »", p)
        self.assertIn("88 %", p)
        self.assertNotIn("Notion :", p + i)

    def test_deux_sur_quatre_est_faible_un_sur_quatre_non(self):
        base = [point(4, DEC, [True] * 4, f"2026-12-20T0{i}") for i in range(5)]
        g = groupe(base + [point(4, DIV, [True, True, False, False], "2026-12-20T08")])
        self.assertTrue(g["difficultes"])
        g = groupe(base + [point(4, DIV, [True, True, True, False], "2026-12-20T08")])
        self.assertFalse(g["difficultes"])
        self.assertEqual(g["statut"], "a_completer")  # couverture (21/12)

    def test_tout_l_historique_et_pas_seulement_12_exercices(self):
        ancien = point(5, DIV, [False] * 4, "2026-12-01T00")
        recents = [point(5, DEC, [True] * 4, f"2026-12-20T{h:02d}") for h in range(12)]
        g = groupe([ancien] + recents)
        self.assertEqual(g["difficultes"][0]["label"], f"Notion : {DIV}")

    def test_message_sans_contradiction(self):
        pts = [point(2, DEC, [True, True, True, False], f"2026-12-20T0{i}")
               for i in range(5)]
        pts += [point(2, DEC, [True, True, False, False], "2026-12-20T09",
                      "Addition de décimaux")]
        pts = [dict(p) for p in pts]
        g = groupe(pts)
        _, i, p = conseil_argumente(g)
        self.assertNotIn("problèmes", p)
        self.assertNotIn("difficultés observées", p)

    def test_taux_insuffisant_sans_notion_faible(self):
        pts = [point(1, DEC, [True, True, True, False], f"2026-12-20T0{i}",
                     "Addition de décimaux") for i in range(5)]
        g = groupe(pts)  # 15/20 = 75 %
        self.assertEqual(g["statut"], "a_consolider")
        _, i, p = conseil_argumente(g)
        self.assertIn("75 %", p)
        self.assertIn("Il faut 80 %", p)
        self.assertIn("Aucune notion faible", i)

    def test_operations_n1_n2_repérées(self):
        import banque_n1_competences as b1
        import banque_n2_competences as b2
        for module, code, libelle in ((b1, "N1-DVS", "Diviseurs"),
                                      (b2, "N2-ADD", "Addition de décimaux")):
            ex = module.generer_competence(code, {})
            qs, _, _ = questions_pedagogiques(ex, [True, False, True, True])
            self.assertTrue(all(q["competences"] == [libelle] for q in qs))

    def test_operation_faible_n1_nommee(self):
        pts = [point(1, DEC, [True] * 4, f"2026-12-20T0{i}", "Addition de décimaux")
               for i in range(5)]
        pts.append(point(1, DIV, [False, False, True, True], "2026-12-20T09",
                         "Division avec des décimaux"))
        g = groupe(pts)
        self.assertEqual([d["label"] for d in g["difficultes"]],
                         ["Division avec des décimaux"])
        _, _, p = conseil_argumente(g)
        self.assertIn("« Division avec des décimaux »", p)

    def test_n7_quatre_problemes_minimum(self):  # règle du 25/12/2026
        pts = [point(7, "Priorités opératoires", [True] * 4, f"2026-12-20T0{i}")
               for i in range(4)]
        self.assertEqual(groupe(pts[:3])["statut"], "echantillon_insuffisant")
        self.assertEqual(groupe(pts)["statut"], "progression_envisageable")


if __name__ == "__main__":
    unittest.main()
