"""Fiche de révision du chapitre 1 (validée par Amor le 27/12/2026)."""
import ast
import pathlib
import re
import unittest
from fractions import Fraction

RACINE = pathlib.Path(__file__).resolve().parent


def constante(fichier, nom):
    for n in ast.parse((RACINE / fichier).read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and n.targets[0].id == nom:
            return ast.literal_eval(n.value)
    raise KeyError(nom)


NOTIONS = constante("mathicap_fiches.py", "NOTIONS_FICHE")
# Manuel Nathan 5e, p. 20 (demande d'Amor, 28/12/2026).
PROPRIETE = ["k × (a + b) = k × a + k × b", "k × (a − b) = k × a − k × b"]
CALCUL = re.compile(r"[\d(\[][\d,\s()\[\]×÷+−=]*")


def valeur(texte):
    texte = re.sub(r"\d+(?:,\d+)?", lambda m: f"F('{m[0].replace(',', '.')}')", texte)
    for a, b in (("×", "*"), ("÷", "/"), ("−", "-"), ("[", "("), ("]", ")")):
        texte = texte.replace(a, b)
    return eval(texte, {"F": Fraction})


def egalites(texte):
    """Égalités numériques contenues dans une phrase."""
    for m in CALCUL.finditer(texte):
        membres = [x.strip(" ,") for x in m[0].split("=")]
        if len(membres) > 1 and all(membres):
            yield m[0], [valeur(x) for x in membres]


class TestFiche(unittest.TestCase):
    def test_memes_notions_que_le_cours(self):
        cours = constante("mathicap_cours_qcm.py", "LESSONS")
        self.assertEqual([n["id"] for n in NOTIONS], [l["id"] for l in cours])

    def test_egalites_exactes(self):
        nombre = 0
        for n in NOTIONS:
            textes = [x for l in n["lignes"] for x in l] + [x for c in n["cartes"] for x in c]
            for texte in textes:
                for source, valeurs in egalites(texte):
                    nombre += 1
                    self.assertEqual(len(set(valeurs)), 1, source)
                    self.assertGreaterEqual(min(valeurs), 0, source)
        self.assertGreaterEqual(nombre, 25)

    def test_reponse_des_cartes_a_calculer(self):
        verifiees = 0
        for n in NOTIONS:
            for _, question, reponse, _ in n["cartes"]:
                if re.search("[×÷]", question) and "=" not in question and reponse[0].isdigit():
                    verifiees += 1
                    for membre in reponse.split("="):
                        self.assertEqual(valeur(question), valeur(membre), question)
        self.assertEqual(verifiees, 8)

    def test_courte_et_lettres_seulement_pour_la_distributivite(self):
        self.assertEqual(sum(len(n["cartes"]) for n in NOTIONS), 17)
        for n in NOTIONS:
            self.assertLessEqual(len(n["lignes"]), 7)
            lettres = [l[2] for l in n["lignes"] if re.search(r"\b[abkqr] ?[×=+−]", l[2])]
            self.assertEqual(lettres, PROPRIETE if n["id"] == "distributivite" else [])
            self.assertNotRegex(str([l[:2] for l in n["lignes"]]), r"\b[abkqr] ?[×=+]")

    def test_page_branchee(self):
        accueil = (RACINE / "mathicap_accueil.py").read_text(encoding="utf-8")
        self.assertIn('"Fiches de révision": "fiches"', accueil)
        self.assertIn('"fiches": "Fiches de révision"', (RACINE / "app.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
