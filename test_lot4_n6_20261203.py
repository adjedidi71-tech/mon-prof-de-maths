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


if __name__ == "__main__":
    unittest.main()
