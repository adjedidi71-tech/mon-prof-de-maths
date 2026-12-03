"""Lot 4 : la mention « réponses rédigées » n'apparaît que si l'exercice en contient."""
import pathlib
import random
import unittest

import banque_n1_n6 as b
import mathicap_saisie as ms

SOURCE = (pathlib.Path(__file__).parent / "app.py").read_text(encoding="utf-8")


class TestMessageSimilaire(unittest.TestCase):
    def test_mention_conditionnee_au_texte_libre(self):
        phrase = "Les réponses rédigées ne sont pas obligatoires pour le moment."
        self.assertEqual(SOURCE.count(phrase), 1)
        avant = SOURCE[:SOURCE.index(phrase)]
        bloc = avant[avant.rindex("message = ("):]
        self.assertIn('c.get("type") == "texte_libre"', bloc)
        self.assertIn("message +=", bloc)



class TestProblemesJumeaux(unittest.TestCase):
    """Problèmes N6 de division : quotient et reste = UNE question (Amor, 3/12)."""

    def test_question_1_jumelle_et_score(self):
        for gabarit in (b.euc_n6_p1, b.euc_n6_p2, b.euc_n6_p3, b.euc_n6_p4):
            for graine in range(50):
                random.seed(graine)
                _, _, champs = gabarit()
                groupes = ms.groupes_questions(champs)
                self.assertEqual(len(groupes), 4)
                self.assertEqual([c["id"] for c in groupes[0]],
                                 ["question_1_quotient", "question_1_reste"])
                justes = {c["id"]: str(c["attendu"]) for c in champs}
                self.assertEqual(ms.bilan_champs(champs, justes)["bonnes"], 4)
                faux_reste = dict(justes, question_1_reste=str(champs[1]["attendu"] + 1))
                bilan = ms.bilan_champs(champs, faux_reste)
                self.assertEqual((bilan["bonnes"], bilan["total"]), (3, 4))



class TestMelons(unittest.TestCase):
    def test_vente_et_melons_differents(self):
        for graine in range(3000):
            random.seed(graine)
            _, _, champs = b.euc_n6_p1()
            par_id = {c["id"]: c["attendu"] for c in champs}
            self.assertNotEqual(par_id["question_2"], par_id["question_3"], graine)


class TestDecimalesN6(unittest.TestCase):
    """Amor (3/12) : toute réponse N6 non entière a au plus 2 décimales,
    et aucun nombre écrit n'en a plus de 2, dans tous les tirages."""

    def test_au_plus_deux_decimales(self):
        import re
        for nom in dir(b):
            if not nom.startswith("GABARITS_PROBLEMES"):
                continue
            for ident, gabarit in getattr(b, nom).items():
                for graine in range(3000):
                    random.seed(graine)
                    enonce, correction, champs = gabarit()
                    for c in champs:
                        centiemes = c["attendu"] * 100
                        self.assertAlmostEqual(centiemes, round(centiemes), delta=1e-6,
                                               msg=(ident, graine, c["attendu"]))
                    self.assertIsNone(re.search(r",\d{3,}", enonce + correction), (ident, graine))


def _fonction_app(nom):
    import ast
    arbre = ast.parse(SOURCE)
    code = next(ast.get_source_segment(SOURCE, n) for n in arbre.body
                if isinstance(n, ast.FunctionDef) and n.name == nom)
    espace = {n: getattr(ms, n) for n in dir(ms) if not n.startswith("__")}
    espace["_mc_groupes_questions"] = ms.groupes_questions
    exec(code, espace)
    return espace[nom]


class TestRetourParQuestion(unittest.TestCase):
    """« Vérifier mes réponses » : une ligne par question, la case fausse nommée."""

    def test_une_ligne_pour_les_cases_jumelles(self):
        retours = _fonction_app("_mc_retours_par_question")
        random.seed(3)
        _, _, champs = b.euc_n6_p1()
        justes = {c["id"]: str(c["attendu"]) for c in champs}
        lignes = retours(champs, dict(justes, question_1_reste="999"))
        self.assertEqual(len(lignes), 4)
        self.assertEqual(lignes[0], ("Question 1 (caisses complètes et melons restants)", False,
                                     "La case « Melons restants » est fausse."))
        self.assertTrue(all(s is True for _, s, _ in lignes[1:]))
        self.assertEqual(retours(champs, justes)[0][1:], (True, ""))
        # Calcul N1-N5 : « Calcul n (quotient et reste) ».
        random.seed(1)
        ex = b.generer_division_euclidienne(1)
        jumeaux = [c for c in ex["champs_reponse"] if c.get("jumelle")]
        n = jumeaux[0]["question"]
        saisies = {c["id"]: str(c["attendu"]) for c in ex["champs_reponse"]}
        saisies[jumeaux[0]["id"]] = "999"
        ligne = [l for l in retours(ex["champs_reponse"], saisies) if l[0].startswith("Calcul")][0]
        self.assertEqual(ligne, (f"Calcul {n} (quotient et reste)", False,
                                 "La case « Quotient » est fausse."))

    def test_reste_jamais_nul(self):
        for niveau in range(1, 7):
            for graine in range(2000):
                random.seed(graine)
                ex = b.generer_division_euclidienne(niveau)
                for c in ex["champs_reponse"]:
                    if c.get("jumelle") and c["id"].endswith("_reste"):
                        self.assertGreater(c["attendu"], 0, (niveau, graine))


if __name__ == "__main__":
    unittest.main()
