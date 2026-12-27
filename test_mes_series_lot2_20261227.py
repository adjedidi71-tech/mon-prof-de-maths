"""Lot 2 « Mes séries et Ma progression » (validé par Amor le 27/12/2026)."""
import pathlib
import re
import unittest

import mathicap_tableau_bilan as tb
from mathicap_adaptatif import _conseil_n1_n5
from mathicap_format import pourcentage

RACINE = pathlib.Path(__file__).resolve().parent


def point(serie, reponses, **plus):
    return {"serie_id": serie, "questions_pedagogiques": [{"bonne": r} for r in reponses], **plus}


class TestTableaux(unittest.TestCase):
    def test_toutes_les_colonnes_et_texte_protege(self):
        html = tb.html_lignes([
            {"Notion": "Addition <b>", "Réussite": "3/4", "Erreurs": 1},
            {"Notion": "Division", "Réussite": "0/0", "Erreurs": 0}])
        self.assertEqual(re.findall(r"scope='col'>([^<]+)<", html),
                         ["Notion", "Réussite", "Erreurs"])
        self.assertEqual(html.count("<tr>"), 3)
        self.assertIn("Addition &lt;b&gt;", html)
        self.assertIn("<td class='mc-court'>3/4</td><td class='mc-court'>1</td>", html)

    def test_tableau_vide(self):
        self.assertEqual(tb.html_lignes([]), "")

    def test_plus_de_tableau_qui_deborde(self):
        source = (RACINE / "mathicap_tableau_bilan.py").read_text(encoding="utf-8")
        self.assertNotIn("st.dataframe(", source)


class TestResultats(unittest.TestCase):
    def test_somme_par_serie(self):
        points = [point(1, [True, False]), point(1, [True, True]), point(2, [False])]
        self.assertEqual(tb.resultats_par_serie(points), {1: (3, 4), 2: (0, 1)})

    def test_serie_sans_question_comptee(self):
        self.assertEqual(tb.resultats_par_serie([point(1, [])]), {})

    def test_sans_lecture_ou_autre_eleve(self):
        class St:
            session_state = {"_mc_heat_cache": {"compte": "a", "lignes": []}}
        self.assertEqual(tb.resultats_series_affichees(St, "b", []), {})
        St.session_state = {}
        self.assertEqual(tb.resultats_series_affichees(St, "a", []), {})


class TestPourcentages(unittest.TestCase):
    def test_arrondi_du_college(self):
        # 29/40 = 72,5 % : 73 (round() de Python donnait 72).
        self.assertEqual([pourcentage(*x) for x in ((29, 40), (1, 8), (45, 56), (1, 3), (0, 5), (5, 5), (0, 0))],
                         [73, 13, 80, 33, 0, 100, 0])

    def test_plus_aucun_round_affiche(self):
        for nom in ("app", "mathicap_accueil", "mathicap_adaptatif",
                    "mathicap_problemes", "mathicap_tableau_bilan"):
            self.assertNotIn("round(100 *", (RACINE / f"{nom}.py").read_text(encoding="utf-8"), nom)

    def test_juste_sous_le_seuil_sans_contradiction(self):
        def texte(bonnes, nb):
            return _conseil_n1_n5({
                "niveau": 1, "points": [1], "difficultes": [], "statut": "a_consolider",
                "stats": {"questions": nb, "questions_bonnes": bonnes}})[2]
        self.assertIn("juste en dessous de 80 %. Il faut 80 %", texte(43, 54))
        self.assertIn("est de 73 %. Il faut 80 %", texte(29, 40))


class TestPage(unittest.TestCase):
    def test_date_lue_et_affichee(self):
        app = (RACINE / "app.py").read_text(encoding="utf-8")
        lecture = app[app.index("def recuperer_exercices_eleve"):][:400]
        self.assertIn("created_at", lecture.split(".eq(")[0])
        self.assertIn("{titre_chapitre}{_mc_date}", app)

    def test_conseil_et_bouton_avant_le_detail_replie(self):
        source = (RACINE / "mathicap_tableau_bilan.py").read_text(encoding="utf-8")
        corps = source[source.index("def afficher_tableau_series("):source.index("def _afficher_detail(")]
        self.assertLess(corps.index("Mon conseil pour progresser"),
                        corps.index("_action_conseillee(st"))
        self.assertLess(corps.index("_action_conseillee(st"),
                        corps.index("Voir le détail de mon bilan"))
        self.assertIn("return demande", corps)


if __name__ == "__main__":
    unittest.main()
