"""Lot 4 : la mention « réponses rédigées » n'apparaît que si l'exercice en contient."""
import pathlib
import unittest

SOURCE = (pathlib.Path(__file__).parent / "app.py").read_text(encoding="utf-8")


class TestMessageSimilaire(unittest.TestCase):
    def test_mention_conditionnee_au_texte_libre(self):
        phrase = "Les réponses rédigées ne sont pas obligatoires pour le moment."
        self.assertEqual(SOURCE.count(phrase), 1)
        avant = SOURCE[:SOURCE.index(phrase)]
        bloc = avant[avant.rindex("message = ("):]
        self.assertIn('c.get("type") == "texte_libre"', bloc)
        self.assertIn("message +=", bloc)


if __name__ == "__main__":
    unittest.main()
