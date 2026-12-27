"""Lot 4 « Accueil et menu » (validé par Amor le 27/12/2026)."""
import ast
import pathlib
import unittest

RACINE = pathlib.Path(__file__).resolve().parent
ACCUEIL = (RACINE / "mathicap_accueil.py").read_text(encoding="utf-8")
APP = (RACINE / "app.py").read_text(encoding="utf-8")


class FauxStreamlit:
    def __init__(self):
        self.query_params = {}


def charger():
    """Constantes et petites fonctions du menu, sans lancer Streamlit."""
    noms = {"PAGES", "PAGES_BIENTOT", "ICONES", "_libelle_menu", "_mathicap_url_pour_page"}
    corps = [n for n in ast.parse(ACCUEIL).body
             if getattr(n, "name", None) in noms
             or (isinstance(n, ast.Assign) and n.targets[0].id in noms)]
    espace = {"st": FauxStreamlit()}
    exec(compile(ast.Module(corps, []), "mathicap_accueil.py", "exec"), espace)
    return espace


class TestMenu(unittest.TestCase):
    def setUp(self):
        self.m = charger()

    def test_bientot_seulement_sur_les_rubriques_absentes(self):
        self.assertEqual(
            [p for p in map(self.m["_libelle_menu"], self.m["PAGES"]) if "Bientôt" in p],
            ["📄  Fiches de révision · Bientôt", "⏱️  Évaluations · Bientôt",
             "💡  Mon Prof IA · Bientôt"])

    def test_mon_profil_remplace_mon_espace(self):
        self.assertIn("Mon profil", self.m["PAGES"])
        self.assertNotIn("Mon espace", ACCUEIL + APP)
        self.m["_mathicap_url_pour_page"]("Mon profil")
        self.assertEqual(self.m["st"].query_params["vue"], "profil")

    def test_menu_present_sur_le_profil(self):
        bloc = APP[APP.index('st.session_state["mathicap_page"] = "Mon profil"'):][:120]
        self.assertIn("afficher_menu()", bloc)
        self.assertIn("st.stop()", bloc)

    def test_menu_en_liens_qui_replie_le_volet(self):
        # Retour d'Amor du 27/12 : des liens, et un volet replié à chaque clic.
        self.assertNotIn("st.radio(", ACCUEIL)
        rappel = ACCUEIL[ACCUEIL.index("def _ouvrir_depuis_menu"):][:250]
        self.assertIn("_aller_vers(page)", rappel)
        self.assertIn("demander_repli_volet()", rappel)
        defilement = (RACINE / "mathicap_defilement.py").read_text(encoding="utf-8")
        self.assertIn("st.session_state[_CLE_VOLET] = uuid4().hex", defilement)

    def test_retour_arriere_depuis_le_profil(self):
        self.assertIn('if _vue_mathicap != "profil" and '
                      'st.session_state.get("mathicap_page") == "Mon profil":', APP)


class TestAccueil(unittest.TestCase):
    def test_fiches_avant_evaluations(self):
        cartes = ACCUEIL[ACCUEIL.index("activites = ("):]
        self.assertLess(cartes.index('"Fiches de révision"'), cartes.index('"Évaluations"'))

    def test_parcours_conseille(self):
        etapes = next(ast.literal_eval(n.value) for n in ast.parse(ACCUEIL).body
                      if isinstance(n, ast.Assign) and n.targets[0].id == "ETAPES_PARCOURS")
        self.assertEqual([e[4] for e in etapes],
                         ["Cours", "QCM", "Exercices", "Fiches de révision", "Évaluations"])
        bientot = charger()["PAGES_BIENTOT"]
        self.assertTrue(all(bool(e[3]) != (e[4] in bientot) for e in etapes))

    def test_boutons_de_classe(self):
        self.assertIn('CLASSES_DISPONIBLES = ("5e",)', ACCUEIL)
        self.assertIn('"Disponible" if nom in CLASSES_DISPONIBLES else "Bientôt"', ACCUEIL)

    def test_vrais_boutons(self):
        for cle in ("mathicap_commencer", "mathicap_reprendre", "mathicap_voir_parcours"):
            self.assertIn(f'key="{cle}"', ACCUEIL)
            self.assertIn(f".st-key-{cle} button", APP)


if __name__ == "__main__":
    unittest.main()
