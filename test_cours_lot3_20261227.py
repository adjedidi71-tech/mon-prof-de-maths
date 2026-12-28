"""Lot 3 « Cours » (validé par Amor le 27/12/2026)."""
import pathlib
import re
import unittest

from test_qcm_lot1_20261227 import AvecQCM

RACINE = pathlib.Path(__file__).resolve().parent


class TestCours(AvecQCM):
    @classmethod
    def setUpClass(cls):
        cls.source = (RACINE / "mathicap_cours_qcm.py").read_text(encoding="utf-8")
        cls.app = (RACINE / "app.py").read_text(encoding="utf-8")

    def test_notion_suivante(self):
        ids = self.qcm.COURSE_IDS
        self.assertEqual([self.qcm._notion_suivante(i) for i in ids], ids[1:] + [None])

    def test_ouvrir_une_notion_remonte_en_haut(self):
        self.qcm._ouvrir_notion("priorites")
        etat = self.st.session_state
        self.assertEqual(etat["mathicap_cours_notion"], "priorites")

    def test_critere_de_4_et_crochets_dans_le_cours(self):
        self.assertIn("Le nombre formé par ses deux derniers chiffres est divisible par 4.", self.source)
        self.assertIn("50 − [20 − (3 + 5)] × 2", self.source)
        self.assertEqual(50 - (20 - (3 + 5)) * 2, 26)
        titres = {l["id"]: [e[0] for e in l["exemples"]] for l in self.qcm.LESSONS}
        self.assertIn("Critère de 4", titres["euclidienne"])
        self.assertIn("Avec des crochets", titres["priorites"])

    def test_case_par_case_replie_sans_rien_supprimer(self):
        repli = self.source.index("Voir les calculs expliqués case par case")
        for nom in ("Addition", "Soustraction", "Multiplication"):
            self.assertGreater(self.source.index(f"**{nom}, case par case :**"), repli)

    def test_a_retenir_exemples_justes_et_lettres_pour_la_distributivite(self):
        # Amor, 28/12 : exemples chiffrés, puis k, a et b pour la seule
        # distributivité, comme dans le manuel Nathan (p. 20).
        propriete = ["k × (a + b) = k × a + k × b", "k × (a − b) = k × a − k × b"]
        def valeur(texte):
            texte = texte.translate(str.maketrans({"×": "*", "÷": "/", "−": "-", ",": "."}))
            return eval(texte, {"__builtins__": {}})
        nombre = r"\(?\d+(?:,\d+)?\)?"
        suite = rf"{nombre}(?: [+−×÷] \(?{nombre})*"
        verifiees = 0
        for notion, note in self.qcm.NOTES_SIMPLES.items():
            lettres = [l for l in note.split("\n") if re.search(r"\b[a-z] ?[=×+÷−]|\bk\(", l)]
            self.assertEqual(lettres, propriete if notion == "distributivite" else [])
            self.assertIn("xemple", note, notion)
            for chaine in re.findall(rf"{suite}(?: = {suite})+", note):
                valeurs = [valeur(m) for m in chaine.split(" = ")]
                for v in valeurs[1:]:
                    self.assertAlmostEqual(v, valeurs[0], msg=chaine)
                verifiees += 1
        self.assertGreaterEqual(verifiees, 8)
        self.assertFalse([l["id"] for l in self.qcm.LESSONS if "retenir" in l])

    def test_questions_sur_le_critere_de_4(self):
        def par4(texte):
            return int(re.search(r"\d+", texte)[0]) % 4 == 0
        banque = {q["question"]: q for q in self.qcm.QUESTION_BANK["euclidienne"]}
        q = banque["Quel nombre est divisible par 4 ?"]
        self.assertEqual([o for o in q["options"] if par4(o)], [q["options"][q["answer"]]])
        q = banque["Quel nombre est divisible par 2, mais pas par 4 ?"]
        self.assertEqual([o for o in q["options"] if int(o) % 2 == 0 and not par4(o)],
                         [q["options"][q["answer"]]])
        for n, reponse in ((316, "Oui, car"), (518, "Non, car")):
            q = banque[f"{n} est-il divisible par 4 ?"]
            self.assertTrue(q["options"][q["answer"]].startswith(reponse))
            self.assertIn(f"deux derniers chiffres, {n % 100},", q["options"][q["answer"]])

    def test_questions_avec_crochets(self):
        # Valeurs vérifiées par test_calculs_justes_et_jamais_negatifs (lot 1).
        avec = [q for q in self.qcm.QUESTION_BANK["priorites"] if "[" in q["question"]]
        self.assertEqual(len(avec), 5)

    def test_vrais_boutons(self):
        for cle in ("mc_micro_activite", "mc_cours_vers_qcm", "mc_cours_suivante"):
            self.assertIn(f"st-key-{cle}", self.app)
            self.assertIn(f"key='{cle}'", self.source)


if __name__ == "__main__":
    unittest.main()
