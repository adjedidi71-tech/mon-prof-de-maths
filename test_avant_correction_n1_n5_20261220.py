"""Lot du 20/12/2026 (décisions d'Amor) :
- N1-N5 : ce qui était écrit en ouvrant la correction compte (choix a :
  case vide = fausse ; case illisible = non comptée) ;
- N1-N5 : une première vérification incomplète compte, case vide = fausse ;
- règle intermédiaire de la notion faible en N1-N5 ; N6-N9 inchangés.
"""
import unittest

import banque_n1_competences as b1
import banque_n1_n6 as b
from mathicap_adaptatif import analyser_bilan, conseil_argumente
from mathicap_tableau_bilan import (CLE_AVANT_CORRECTION, calculer_bilan,
                                    repartition_avant_correction)

CH = "1. Opérations"


def exercice_n1(code="N1-ADD"):
    ex = b1.generer_competence(code, {})
    ex.update(mathicap_chapitre=CH, mathicap_niveau=1)
    return ex


def exercice_niveau(partie, niveau):
    ex = b.generer(partie, niveau, {})
    ex.update(mathicap_chapitre=CH, mathicap_niveau=niveau,
              mathicap_partie=partie)
    return ex


def justes(ex):
    return {c["id"]: str(c["attendu"]).replace(".", ",")
            for c in ex["champs_reponse"] if c.get("type") != "texte_libre"}


def ev(numero, evenement, complet=False, reponses=None, date="2026-12-20T10:00"):
    return {"code_reprise": "ABC", "numero_exercice": numero,
            "evenement": evenement, "complet": complet,
            "bonnes": None, "total": None,
            "reponses_evaluables": reponses or {}, "enregistre_le": date}


def bilan(exercices, reponses, evenements):
    serie = {"id": 1, "code_reprise": "ABC", "exercices": exercices,
             "reponses": reponses}
    return calculer_bilan([{"serie": serie, "numero": 1}], evenements)


class TestRepartition(unittest.TestCase):
    def test_vide_fausse_illisible_non_comptee(self):
        ex = exercice_n1()
        saisies = justes(ex)
        ids = list(saisies)
        saisies[ids[0]] = ""
        saisies[ids[1]] = "d"
        self.assertEqual(repartition_avant_correction(ex, saisies),
                         [False, None, True, True])

    def test_cases_jumelles_moitie_juste_compte_fausse(self):
        ex = exercice_n1("N1-EUC")
        saisies = justes(ex)
        reste = next(c["id"] for c in ex["champs_reponse"] if c.get("jumelle")
                     and c["id"] != ex["champs_reponse"][0]["id"])
        saisies[reste] = "999"
        r = repartition_avant_correction(ex, saisies)
        self.assertEqual(r.count(False), 1)

    def test_affichage_case_coupee(self):
        from mathicap_tableau_bilan import cases_affichage, _html_tableau
        ex = exercice_n1("N1-EUC")
        saisies = justes(ex)
        jumelles = [c["id"] for c in ex["champs_reponse"] if c.get("jumelle")]
        saisies[jumelles[1]] = "999"
        self.assertIn("moitie_faux", cases_affichage(ex, saisies))
        saisies[jumelles[1]] = ""
        self.assertIn("moitie_vide", cases_affichage(ex, saisies))
        res = bilan([ex], {CLE_AVANT_CORRECTION: {"1": saisies}}, [ev(1, "correction")])
        html = _html_tableau(res["points"])
        self.assertIn("mc-heat-half-vide", html)
        # Réponses inchangées après la correction : pas de 📖.
        self.assertNotIn("📖", html)
        self.assertIn(">Q1<", html)

    def test_n6_non_admis(self):
        ex = exercice_niveau("Priorités opératoires", 6)
        self.assertIsNone(repartition_avant_correction(ex, justes(ex)))


class TestCalculerBilan(unittest.TestCase):
    def test_correction_ouverte_compte_les_cases_figees(self):
        ex = exercice_n1()
        figees = justes(ex)
        figees[list(figees)[0]] = ""
        # Les réponses actuelles (recopiées après lecture) sont ignorées.
        reponses = {"1": {"type": "banque", "champs": justes(ex)},
                    CLE_AVANT_CORRECTION: {"1": figees}}
        res = bilan([ex], reponses, [ev(1, "correction")])
        self.assertEqual((res["bonnes"], res["total"]), (3, 4))
        self.assertTrue(res["points"][0]["avant_correction"])

    def test_correction_sans_cases_figees_exclue(self):
        ex = exercice_n1()
        res = bilan([ex], {}, [ev(1, "correction")])
        self.assertEqual(res["points"], [])
        self.assertEqual(res["exclus"], 1)

    def test_correction_ouverte_sans_rien_ecrire_tout_faux(self):
        ex = exercice_n1()
        res = bilan([ex], {CLE_AVANT_CORRECTION: {"1": {}}}, [ev(1, "correction")])
        self.assertEqual((res["bonnes"], res["total"]), (0, 4))

    def test_premiere_verification_incomplete_n2_comptee(self):
        ex = exercice_niveau("Priorités opératoires", 3)
        saisies = justes(ex)
        saisies[list(saisies)[-1]] = ""
        res = bilan([ex], {}, [ev(1, "verification", False, saisies)])
        self.assertEqual((res["bonnes"], res["total"]), (3, 4))

    def test_n6_inchange(self):
        ex = exercice_niveau("Priorités opératoires", 6)
        res = bilan([ex], {CLE_AVANT_CORRECTION: {"1": justes(ex)}},
                    [ev(1, "correction")])
        self.assertEqual(res["points"], [])
        saisies = justes(ex)
        saisies[list(saisies)[-1]] = ""
        res = bilan([ex], {}, [ev(1, "verification", False, saisies)])
        self.assertEqual(res["points"], [])


def point(niveau, notion, resultats, date):
    qs = [{"numero": i, "bonne": r, "explicite": True, "competences": []}
          for i, r in enumerate(resultats, 1)]
    return {"chapitre": CH, "niveau": niveau, "date": date,
            "questions_pedagogiques": qs, "total": len(qs),
            "bonnes": sum(resultats), "notion": notion,
            "numero_question_fiable": True, "avec_texte_libre": False,
            "code_reprise": "X", "numero": 1}


class TestRegleIntermediaire(unittest.TestCase):
    def groupe(self, niveau, faibles):
        pts = [point(niveau, "Priorités opératoires", [True] * 4, f"2026-12-20T0{i}")
               for i in range(6)]
        pts += [point(niveau, "Division par un nombre décimal", r, f"2026-12-20T1{i}")
                for i, r in enumerate(faibles)]
        return analyser_bilan(pts)[0]

    def test_deux_sur_quatre_signale_seulement(self):
        g = self.groupe(3, [[True, True, False, False]])
        # Non bloquant ; depuis le 21/12, le niveau doit encore être couvert.
        self.assertEqual(g["statut"], "a_completer")
        _, _, p = conseil_argumente(g)
        self.assertNotIn("Reste au niveau", p)
        self.assertIn("À surveiller : « Division par un nombre décimal » (2 réussies sur 4)", p)

    def test_un_sur_quatre_bloque(self):
        g = self.groupe(3, [[True, False, False, False]])
        self.assertEqual(g["statut"], "a_consolider")

    def test_deux_sur_quatre_confirme_sur_8_questions_bloque(self):
        g = self.groupe(4, [[True, True, False, False], [True, True, False, False]])
        self.assertEqual(g["statut"], "a_consolider")
        _, _, p = conseil_argumente(g)
        self.assertIn("Reste au niveau 4", p)

    def test_n6_deux_sur_quatre_est_signale(self):
        # Règle d'Amor du 24/12/2026 (remplace la règle stricte du 20/12).
        g = self.groupe(6, [[True, True, False, False]])
        self.assertEqual([d["bloquante"] for d in g["difficultes"]], [False])


if __name__ == "__main__":
    unittest.main()


class TestPremieresReponses(unittest.TestCase):
    """Règle du 20/12 après-midi : première réponse de chaque case, vérifiée
    avant l'ouverture de la correction (remplace le point 4)."""

    def setUp(self):
        from mathicap_tableau_bilan import (CLE_PREMIERES_REPONSES,
                                            noter_premieres_reponses)
        self.cle, self.noter = CLE_PREMIERES_REPONSES, noter_premieres_reponses
        self.ex = exercice_n1()
        self.ids = [c["id"] for c in self.ex["champs_reponse"]]
        self.bonnes = justes(self.ex)

    def score(self, toutes, evenement="verification"):
        res = bilan([self.ex], {self.cle: toutes},
                    [ev(1, evenement, False, {})])
        return res["bonnes"], res["total"], res["points"]

    def test_case_vide_remplie_puis_verifiee_compte_juste(self):
        s1 = dict(self.bonnes, **{self.ids[2]: "", self.ids[3]: ""})
        toutes = self.noter(None, 1, self.ex, s1)
        toutes = self.noter(toutes, 1, self.ex, self.bonnes)
        self.assertEqual(self.score(toutes)[:2], (4, 4))

    def test_reponse_fausse_corrigee_reste_fausse(self):
        s1 = dict(self.bonnes, **{self.ids[0]: "123456"})
        toutes = self.noter(None, 1, self.ex, s1)
        self.assertIsNone(self.noter(toutes, 1, self.ex, self.bonnes))
        self.assertEqual(self.score(toutes)[:2], (3, 4))

    def test_case_vide_a_l_ouverture_de_la_correction_fausse(self):
        s1 = dict(self.bonnes, **{self.ids[3]: ""})
        toutes = self.noter(None, 1, self.ex, s1)
        toutes = self.noter(toutes, 1, self.ex, s1, correction=True)
        # Remplie après la correction : ignorée.
        self.assertIsNone(self.noter(toutes, 1, self.ex, self.bonnes))
        b, t, pts = self.score(toutes)
        self.assertEqual((b, t), (3, 4))
        self.assertEqual(pts[0]["cases"][3], "vide")

    def test_correction_avant_toute_verification(self):
        s1 = dict(self.bonnes, **{self.ids[1]: "d", self.ids[2]: ""})
        toutes = self.noter(None, 1, self.ex, s1, correction=True)
        b, t, pts = self.score(toutes, "correction")
        self.assertEqual((b, t), (2, 3))  # « d » non comptée, vide fausse
        self.assertTrue(pts[0]["avant_correction"])

    def test_detail_reponses(self):
        from mathicap_tableau_bilan import lignes_detail
        s1 = dict(self.bonnes, **{self.ids[0]: "7"})
        toutes = self.noter(None, 1, self.ex, s1)
        res = bilan([self.ex], {self.cle: toutes,
                                "1": {"type": "banque", "champs": self.bonnes}},
                    [ev(1, "verification", True, s1)])
        lignes = lignes_detail(res["points"][0]["detail"])
        self.assertEqual(lignes[0]["Réponse comptée"], "7")
        self.assertEqual(lignes[0]["Ta réponse actuelle"], lignes[0]["Réponse attendue"])
        self.assertEqual(lignes[0]["Résultat"], "× fausse")

    def test_n6_ignore(self):
        ex6 = exercice_niveau("Priorités opératoires", 6)
        self.assertIsNone(self.noter(None, 1, ex6, justes(ex6)))


class TestLivreOuvert(unittest.TestCase):
    def test_livre_seulement_si_reponse_modifiee_apres_correction(self):
        from mathicap_tableau_bilan import (CLE_PREMIERES_REPONSES, _html_tableau,
                                            noter_premieres_reponses)
        ex = exercice_n1()
        ids = [c["id"] for c in ex["champs_reponse"]]
        avant = dict(justes(ex), **{ids[3]: ""})
        toutes = noter_premieres_reponses(None, 1, ex, avant, correction=True)
        pareil = bilan([ex], {CLE_PREMIERES_REPONSES: toutes,
                              "1": {"type": "banque", "champs": avant}},
                       [ev(1, "correction")])
        self.assertNotIn("📖", _html_tableau(pareil["points"]))
        modifie = bilan([ex], {CLE_PREMIERES_REPONSES: toutes,
                               "1": {"type": "banque", "champs": justes(ex)}},
                        [ev(1, "correction")])
        self.assertIn("Ex1 📖", _html_tableau(modifie["points"]))
